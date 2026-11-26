"""웹 대시보드 — /dashboard?key=<DASHBOARD_KEY>

상태, 최근 메시지, 휴대폰 앱 설정 코드(QR)를 한 장에 보여준다.
디자인: 과학 잡지 지면 — 종이색 바탕, 잉크 검정, 빨강 강조 하나, 세리프 제목.
"""
import html
import json
import os
import sqlite3

from .config import DB_PATH

ICON = {"gmail": "📧", "outlook": "📨", "sms": "💬", "kakao": "💛", "kakaomail": "📮",
        "naver": "🟢", "daum": "🔵", "app": "🔔"}
CAT = {"schedule": "일정", "action": "회신 필요", "news": "소식", "ignore": "무시", None: "대기"}

CSS = """
:root{--paper:#F7F3EA;--ink:#161616;--red:#B5121B;--muted:#6B6459;--rule:#D8D0C2;--card:#FFFDF8}
@media (prefers-color-scheme:dark){:root{--paper:#16140F;--ink:#EDE7DA;--muted:#A39C90;--rule:#3A352C;--card:#1E1B15;--red:#E0434D}}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);
font:15px/1.55 -apple-system,"Pretendard","Apple SD Gothic Neo","Noto Sans KR",sans-serif}
main{max-width:920px;margin:0 auto;padding:28px 18px 60px}
.kicker{color:var(--red);font:600 11px/1 -apple-system,sans-serif;letter-spacing:.16em;text-transform:uppercase;margin:30px 0 6px}
h1,h2{font-family:"Iowan Old Style","Georgia","Noto Serif KR",serif;margin:0}
h1{font-size:40px;line-height:1.05}h2{font-size:24px;margin-bottom:8px}
.deck{font-family:Georgia,"Noto Serif KR",serif;font-style:italic;color:var(--muted);font-size:17px;margin:10px 0 4px}
hr{border:0;border-top:2px solid var(--ink);margin:16px 0 4px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));border-top:1px solid var(--rule)}
.stat{padding:14px 10px 12px 0;border-bottom:1px solid var(--rule)}
.stat b{display:block;font:700 30px/1 Georgia,serif}.stat span{color:var(--muted);font-size:12px}
table{width:100%;border-collapse:collapse;font-size:14px}
td{padding:9px 6px;border-bottom:1px solid var(--rule);vertical-align:top}
td.n{color:var(--muted);white-space:nowrap;font-variant-numeric:tabular-nums}
.tag{font-size:11px;padding:1px 6px;border:1px solid var(--rule);border-radius:2px;color:var(--muted);white-space:nowrap}
.tag.schedule,.tag.action{border-color:var(--red);color:var(--red)}
.box a{color:var(--red)}.box{background:var(--card);border:1px solid var(--rule);padding:16px;border-radius:2px}
code{font:12px/1.4 ui-monospace,Menlo,monospace;word-break:break-all;display:block;margin:8px 0}
.qr{display:flex;gap:18px;align-items:center;flex-wrap:wrap}.qr>div{flex:1 1 220px;min-width:0}main,p,td,.box,footer,.deck{overflow-wrap:anywhere;word-break:keep-all}code{word-break:break-all}@media (max-width:520px){h1{font-size:30px}.deck{font-size:15px}main{padding:20px 14px 48px}table{font-size:13px}}.qr svg{width:180px;height:180px;background:#F7F3EA;padding:6px}@media (max-width:520px){.qr svg{width:150px;height:150px}}
footer{margin-top:40px;color:var(--muted);font-size:12px;border-top:1px solid var(--rule);padding-top:12px}
footer a{color:var(--muted)}
"""


def _rows(sql, args=()):
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    try:
        return c.execute(sql, args).fetchall()
    except sqlite3.OperationalError:
        return []
    finally:
        c.close()


def render() -> str:
    e = lambda s: html.escape(str(s or ""))
    cats = {r[0]: r[1] for r in _rows("SELECT category, COUNT(*) FROM messages GROUP BY 1")}
    total = sum(cats.values())
    sent = (_rows("SELECT COUNT(*) FROM sent_log") or [[0]])[0][0]
    recent = _rows("SELECT rowid AS num, * FROM messages WHERE category IS NULL OR category!='ignore' "
                   "ORDER BY ingested_at DESC LIMIT 30")

    stats = "".join(f'<div class="stat"><b>{v}</b><span>{k}</span></div>' for k, v in [
        ("전체", total), ("일정", cats.get("schedule", 0)), ("회신 필요", cats.get("action", 0)),
        ("소식", cats.get("news", 0)), ("보낸 답장", sent)])

    rows = "".join(
        f'<tr><td class="n">#{r["num"]}</td><td>{ICON.get(r["source"], "•")}</td>'
        f'<td><b>{e(r["sender"])[:40]}</b><br>{e(r["summary"] or r["subject"])}</td>'
        f'<td><span class="tag {e(r["category"])}">{CAT.get(r["category"], r["category"])}</span></td>'
        f'<td class="n">{e((r["received_at"] or "")[5:16].replace("T", " "))}</td></tr>' for r in recent)

    setup = ""
    try:
        import sys, pathlib
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
        from app_setup_code import build
        import segno
        code, urls, _ = build()
        svg = segno.make(code, error="m").svg_inline(scale=4, dark="#161616", light="#F7F3EA", border=2)
        setup = (f'<div class="box qr">{svg}<div><b>휴대폰 앱 연결</b><br>'
                 f'<span style="color:var(--muted)">다른 기기 카메라로 찍어 복사하거나, 아래 코드를 복사해 앱의 '
                 f'‘설정 코드 붙여넣기’에 넣으세요.</span><code>{e(code)}</code>'
                 f'<span style="color:var(--muted);font-size:12px">연결 주소: {e(", ".join(urls))}</span></div></div>')
    except Exception as ex:
        setup = f'<div class="box">설정 코드를 만들지 못했습니다: {e(ex)}</div>'

    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Joy Bridge · 대시보드</title><style>{CSS}</style></head><body><main>
<div class="kicker">Joy Bridge · Dashboard</div>
<h1>오늘의 알림,<br>한 장으로.</h1>
<p class="deck">메일·문자·메신저에서 모은 소식을 AI가 분류한 기록입니다.</p><hr>
<div class="stats">{stats}</div>
<div class="kicker">01 · 최근</div><h2>최근 메시지</h2>
<table>{rows or '<tr><td>아직 메시지가 없습니다.</td></tr>'}</table>
<div class="kicker">02 · 연결</div><h2>휴대폰 앱</h2>{setup}
<div class="kicker">03 · 후원</div><h2>만든 사람</h2>
<div class="box">제작 <b>mkang</b> · MIT License · 문의 <a href="mailto:kakakaminho@gmail.com">kakakaminho@gmail.com</a><br>
<span style="color:var(--muted)">이 프로젝트가 도움이 되셨다면 커피 한잔으로 응원해 주세요.
후원금은 앱·서버 유지, 하드웨어 개선, 매뉴얼 제작, 프로젝트 유지에 사용됩니다.</span><br>
<a href="https://qr.kakaopay.com/Ej8qYaJqu">카카오페이</a> ·
<a href="https://ko-fi.com/aurum428">Ko-fi</a> ·
<a href="https://paypal.me/aurum428">PayPal.Me</a><br>
<span style="color:var(--muted);font-size:12px">후원은 자발적인 응원이며, 상품 구매·서비스 계약·유료 구독이 아닙니다.</span></div>
<footer>Joy Bridge · <a href="https://github.com/kakaka79da/joy-bridge">소스 코드</a> ·
이 페이지 주소에는 열쇠가 들어 있으니 다른 사람과 공유하지 마세요.</footer>
</main></body></html>"""
