#!/usr/bin/env python3
"""휴대폰 Joy Bridge 앱 연결용 '설정 코드' + QR 코드.

설정 코드 = "JOYBRIDGE1:" + base64url(JSON{"u": [주소…], "t": 토큰})
앱의 '설정 코드 붙여넣기' 한 번이면 서버 주소와 토큰이 모두 들어간다.
주소는 집 와이파이(LAN) → Tailscale 순서. 앱이 되는 쪽으로 보낸다.

  python scripts/app_setup_code.py              # 텔레그램으로 코드 + QR 전송
  python scripts/app_setup_code.py --print      # 화면 출력만
  python scripts/app_setup_code.py --dashboard  # 웹 대시보드 주소 출력
"""
import base64
import io
import json
import pathlib
import shutil
import socket
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))      # 패킷을 보내지 않음 — 라우팅만 확인
        return s.getsockname()[0]
    except OSError:
        return ""
    finally:
        s.close()


def tailscale_ip() -> str:
    exe = shutil.which("tailscale") or ("/Applications/Tailscale.app/Contents/MacOS/Tailscale"
                                         if pathlib.Path("/Applications/Tailscale.app").exists() else None)
    if not exe:
        return ""
    try:
        out = subprocess.run([exe, "ip", "-4"], capture_output=True, text=True, timeout=5)
        return out.stdout.strip().splitlines()[0] if out.returncode == 0 and out.stdout.strip() else ""
    except Exception:
        return ""


def build() -> tuple[str, list[str], dict]:
    from dotenv import dotenv_values
    env = dotenv_values(ROOT / ".env")
    token = (env.get("INGEST_TOKEN") or "").strip()
    port = (env.get("INGEST_PORT") or "8077").strip()
    public = [u.strip() for u in (env.get("PUBLIC_URLS") or "").split(",") if u.strip()]   # Docker·클라우드용
    if not token:
        raise SystemExit("오류: .env 에 INGEST_TOKEN 이 없습니다. 설정 마법사를 먼저 실행하세요.")
    urls = public or [f"http://{ip}:{port}/notify" for ip in (lan_ip(), tailscale_ip()) if ip]
    if not urls:
        raise SystemExit("오류: 이 기기의 IP 주소를 찾지 못했습니다. .env 의 PUBLIC_URLS 에 직접 적으세요.")
    raw = json.dumps({"u": urls, "t": token}, separators=(",", ":")).encode()
    return "JOYBRIDGE1:" + base64.urlsafe_b64encode(raw).decode().rstrip("="), urls, env


def main() -> int:
    code, urls, env = build()

    if "--dashboard" in sys.argv:
        base = urls[0].rsplit("/notify", 1)[0]
        print(f"대시보드 (같은 와이파이의 브라우저에서 열기 — 주소에 열쇠가 들어 있으니 공유 금지):\n"
              f"  {base}/dashboard?key={env.get('DASHBOARD_KEY', '')}")
        return 0
    if "--print" in sys.argv:
        print("앱 주소:", ", ".join(urls))
        print("\n설정 코드 (앱의 '설정 코드 붙여넣기'):\n" + code)
        return 0

    import requests
    from assistant import notifier
    ok = notifier.send(
        "🌉 <b>Joy Bridge 설정 코드</b>\n\n"
        "아래 코드를 길게 눌러 복사 → 앱 <b>01 · 설정 코드 붙여넣기</b>\n\n"
        f"<code>{code}</code>\n\n"
        f"연결 주소: {', '.join(urls)}\n"
        "⚠ 비밀번호와 같습니다. 다른 사람에게 보내지 마세요.")
    try:   # QR (다른 휴대폰 카메라로 찍어 복사할 때)
        import segno
        buf = io.BytesIO()
        segno.make(code, error="m").save(buf, kind="png", scale=8, border=3, dark="#161616", light="#F7F3EA")
        buf.seek(0)
        requests.post(f"https://api.telegram.org/bot{notifier.TELEGRAM_BOT_TOKEN}/sendPhoto",
                      data={"chat_id": notifier.TELEGRAM_CHAT_ID, "caption": "같은 설정 코드의 QR"},
                      files={"photo": ("joybridge-setup.png", buf, "image/png")}, timeout=30)
    except Exception:
        pass
    print("텔레그램으로 보냈습니다." if ok else "텔레그램 전송 실패 — --print 로 화면에서 복사하세요.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
