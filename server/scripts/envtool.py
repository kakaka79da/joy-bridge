#!/usr/bin/env python3
""".env 값 쓰기/읽기 — 비밀값이 명령줄(ps)이나 셸 기록에 남지 않도록 값은 표준입력으로 받는다.
  echo -n 값 | envtool.py set KEY      /   envtool.py get KEY
"""
import os, re, sys, pathlib

ENV = pathlib.Path(__file__).resolve().parent.parent / ".env"

def main() -> int:
    if len(sys.argv) < 3 or sys.argv[1] not in ("set", "get"):
        print(__doc__); return 2
    key = sys.argv[2]
    t = ENV.read_text(encoding="utf-8") if ENV.exists() else ""
    if sys.argv[1] == "get":
        m = re.search(rf"^{re.escape(key)}=(.*)$", t, re.M)
        print(m.group(1) if m else ""); return 0
    val = sys.stdin.read().strip().replace("\n", " ")
    line = f"{key}={val}"
    if re.search(rf"^{re.escape(key)}=", t, re.M):
        t = re.sub(rf"^{re.escape(key)}=.*$", lambda _: line, t, flags=re.M)
    else:
        t = t.rstrip("\n") + "\n" + line + "\n"
    ENV.write_text(t, encoding="utf-8"); os.chmod(ENV, 0o600)
    return 0

if __name__ == "__main__":
    sys.exit(main())
