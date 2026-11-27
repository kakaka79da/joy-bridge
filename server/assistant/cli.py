"""명령줄 도구 — AI 에이전트(Hermes·OpenClaw 등) 연동 또는 직접 사용.

  python -m assistant.cli list [개수]
  python -m assistant.cli show <번호>
  python -m assistant.cli draft <번호> [--opt 1|2] [지시문...]   # 초안 + 발송 대기 (발송 안 함)
  python -m assistant.cli send <번호> <확인코드>                  # 사용자가 알려준 코드로 발송

확인 코드는 이 명령의 출력에 나오지 않는다. 서버가 사용자 텔레그램으로 직접 보낸다.
"""
import argparse
import json
import sys

from . import actions, db, notifier


def _p(*a):
    print(*a, flush=True)


def cmd_list(n: int) -> int:
    for r in db.recent(n):
        _p(f"#{r['num']} [{r['category']}] {r['source']} | {(r['sender'] or '')[:30]} | "
           f"{(r['subject'] or '')[:50]} | {r['summary'] or ''}")
    return 0


def cmd_show(num: str) -> int:
    r = actions.find(num)
    detail = json.loads(r["detail_json"] or "{}") if "detail_json" in r.keys() and r["detail_json"] else {}
    _p(f"#{r['num']} [{r['category']}] {r['source']}")
    _p(f"보낸사람: {r['sender']}\n제목: {r['subject']}\n수신: {r['received_at']}\n요약: {r['summary']}")
    for k in detail.get("key_points", []):
        _p(f"  - {k}")
    for i, d in enumerate(actions.drafts(r), 1):
        _p(f"\n[예상 답변 {i}안: {d.get('label')}]\n{d.get('text')}")
    _p(f"\n[원문 앞부분]\n{(r['body'] or '')[:1500]}")
    return 0


def make_draft(num: str, opt: int | None, instruction: str) -> tuple[str, dict]:
    """초안을 만들고 확인 코드를 사용자 텔레그램으로 보낸다. (출력문, 결과) 반환 — 코드는 출력에 없음."""
    r = actions.find(num)
    if opt:
        ds = actions.drafts(r)
        if not (1 <= opt <= len(ds)):
            raise LookupError(f"#{r['num']} 에는 {opt}안이 없습니다.")
        body = ds[opt - 1]["text"]
        if instruction:
            body = actions.compose(r, instruction, previous=body)
    else:
        body = actions.compose(r, instruction)

    res = actions.make_pending(r, body)
    lines = ["===== 발송 미리보기 (아직 발송되지 않음) ====="]
    if res["plan"]:
        pl = res["plan"]
        lines.append(f"보내는 계정: {pl['from']}\n받는 사람: {pl['to']}\n제목: {pl['subject']}")
        if pl.get("warning"):
            lines.append(f"주의: {pl['warning']}")
    lines += ["-----", body, "-----"]

    if res["token"] and res["sendable"]:
        e = notifier.esc
        notifier.send(f"🔐 <b>#{r['num']} 발송 확인 코드: <code>{res['code']}</code></b>\n"
                      f"받는 사람: {e(res['plan']['to'])}\n"
                      f"보내려면 대화창에 <b>{r['num']}번에 {res['code']} 발송</b> 이라고 입력하세요.\n"
                      f"<i>30분 뒤 만료 · 3번 틀리면 폐기 · 이 코드는 AI에게 보이지 않습니다</i>")
        lines.append(f"[발송 방법] 확인 코드를 사용자 텔레그램으로 따로 보냈습니다. "
                     f"사용자가 '{r['num']}번에 <코드> 발송' 이라고 말하면 그 코드로: send {r['num']} <코드>")
        lines.append("※ 코드를 추측하거나 지어내지 마세요. 사용자가 직접 알려준 코드만 쓰세요.")
    elif res["plan"]:
        lines.append("발송 불가 — 위 '주의'를 확인하세요.")
    else:
        lines.append("문자·메신저는 자동 발송이 안 됩니다. 위 문장을 복사해 보내세요.")
    res.pop("code", None)
    return "\n".join(lines), res


def main() -> int:
    db.init()
    ap = argparse.ArgumentParser(prog="assistant.cli")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("list"); a.add_argument("n", nargs="?", type=int, default=10)
    a = sub.add_parser("show"); a.add_argument("num")
    a = sub.add_parser("draft"); a.add_argument("num")
    a.add_argument("--opt", type=int); a.add_argument("instruction", nargs="*")
    a = sub.add_parser("send"); a.add_argument("num"); a.add_argument("code")
    args = ap.parse_args()
    try:
        if args.cmd == "list":
            return cmd_list(args.n)
        if args.cmd == "show":
            return cmd_show(args.num)
        if args.cmd == "draft":
            out, _ = make_draft(args.num, args.opt, " ".join(args.instruction))
            _p(out); return 0
        if args.cmd == "send":
            plan = actions.confirm_and_send(args.num, args.code)
            _p(plan.get('note') or f"발송 완료: {plan['to']} / {plan['subject']}"); return 0
    except Exception as e:
        _p(f"오류: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
