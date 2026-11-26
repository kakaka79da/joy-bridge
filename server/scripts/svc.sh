#!/usr/bin/env bash
# Joy Bridge — 서비스 관리 (리눅스: systemd 사용자 서비스 / macOS: launchd)
#   bash scripts/svc.sh install | start | stop | restart | status | logs [main|ingest|bot]
set -uo pipefail
APP="$(cd "$(dirname "$0")/.." && pwd)"
PY="$APP/.venv/bin/python"
OS="$(uname -s)"
NAMES="main ingest bot"
envget() { "$PY" "$APP/scripts/envtool.py" get "$1"; }

cmd_for() {
  case "$1" in
    main)   echo "$PY -m assistant.main" ;;
    ingest) h=$(envget INGEST_HOST); p=$(envget INGEST_PORT)
            echo "$APP/.venv/bin/uvicorn assistant.sources.ingest:app --host ${h:-0.0.0.0} --port ${p:-8077} --log-level warning" ;;
    bot)    echo "$PY -m assistant.bot" ;;
  esac
}

if [ "$OS" = "Darwin" ]; then
  LA="$HOME/Library/LaunchAgents"; mkdir -p "$LA" "$APP/logs"
  label() { echo "io.github.kakaka79da.joybridge.$1"; }
  plist() { echo "$LA/$(label "$1").plist"; }
  case "${1:-status}" in
    install)
      for n in $NAMES; do
        args=""; for a in $(cmd_for "$n"); do args="$args<string>$a</string>"; done
        cat > "$(plist "$n")" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$(label "$n")</string>
  <key>ProgramArguments</key><array>$args</array>
  <key>WorkingDirectory</key><string>$APP</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$APP/logs/$n.log</string>
  <key>StandardErrorPath</key><string>$APP/logs/$n.log</string>
</dict></plist>
EOF
        launchctl bootout "gui/$(id -u)/$(label "$n")" 2>/dev/null || true
        launchctl bootstrap "gui/$(id -u)" "$(plist "$n")"
      done
      echo "macOS 자동 실행 등록 완료 (로그인하면 자동 시작)" ;;
    start|restart)
      for n in $NAMES; do launchctl kickstart -k "gui/$(id -u)/$(label "$n")" 2>/dev/null || launchctl bootstrap "gui/$(id -u)" "$(plist "$n")"; done ;;
    stop)
      for n in $NAMES; do launchctl bootout "gui/$(id -u)/$(label "$n")" 2>/dev/null || true; done ;;
    status)
      for n in $NAMES; do
        pid=$(launchctl list | awk -v l="$(label "$n")" '$3==l{print $1}')
        printf "  %-8s %s\n" "$n" "$([ -n "$pid" ] && [ "$pid" != "-" ] && echo "active (pid $pid)" || echo "inactive")"
      done ;;
    logs) tail -n 60 "$APP/logs/${2:-main}.log" 2>/dev/null || echo "로그 없음" ;;
  esac
else
  UD="$HOME/.config/systemd/user"; mkdir -p "$UD"
  unit() { echo "joybridge-$1"; }
  case "${1:-status}" in
    install)
      for n in $NAMES; do
        cat > "$UD/$(unit "$n").service" <<EOF
[Unit]
Description=Joy Bridge — $n
After=network-online.target

[Service]
Type=simple
WorkingDirectory=$APP
ExecStart=$(cmd_for "$n")
Restart=always
RestartSec=15

[Install]
WantedBy=default.target
EOF
      done
      systemctl --user daemon-reload
      for n in $NAMES; do systemctl --user enable --now "$(unit "$n")" >/dev/null 2>&1; done
      if [ "$(loginctl show-user "$USER" --property=Linger 2>/dev/null | cut -d= -f2)" != "yes" ]; then
        loginctl enable-linger "$USER" 2>/dev/null || sudo loginctl enable-linger "$USER" \
          || echo "  ! 부팅 시 자동 시작: 'sudo loginctl enable-linger $USER' 를 직접 실행하세요"
      fi
      echo "리눅스 자동 실행 등록 완료 (부팅하면 자동 시작)" ;;
    start)   for n in $NAMES; do systemctl --user start "$(unit "$n")"; done ;;
    restart) for n in $NAMES; do systemctl --user restart "$(unit "$n")"; done ;;
    stop)    for n in $NAMES; do systemctl --user stop "$(unit "$n")"; done ;;
    status)  for n in $NAMES; do printf "  %-8s %s\n" "$n" "$(systemctl --user is-active "$(unit "$n")")"; done ;;
    logs)    journalctl --user -u "$(unit "${2:-main}")" -n 60 --no-pager -o cat ;;
  esac
fi
