"""Joy Bridge MCP 서버 — MCP 를 지원하는 AI 에이전트(Claude Desktop, OpenClaw 등)에서 쓰는 도구.

실행:  <설치경로>/.venv/bin/python -m assistant.mcp_server     (표준입출력, 외부 라이브러리 없음)

도구
  joy_list   최근 메시지 목록
  joy_show   메시지 자세히
  joy_draft  답장 초안 + 발송 대기 (발송 안 함, 확인 코드는 사용자 텔레그램으로만 감)
  joy_send   사용자가 알려준 확인 코드로 발송
"""
import contextlib
import io
import json
import sys

from . import __version__, actions, cli, db

PROTOCOL = "2024-11-05"

TOOLS = [
    {"name": "joy_list",
     "description": "사용자의 최근 메일·메시지 목록 (번호, 분류, 보낸사람, 요약).",
     "inputSchema": {"type": "object", "properties": {
         "count": {"type": "integer", "description": "개수 (기본 15)", "default": 15}}}},
    {"name": "joy_show",
     "description": "번호로 메시지 자세히 보기: 요약, 핵심, 예상 답변, 원문 앞부분.",
     "inputSchema": {"type": "object", "required": ["number"], "properties": {
         "number": {"type": "integer", "description": "메시지 번호 (예: 25)"}}}},
    {"name": "joy_draft",
     "description": ("답장 초안을 만들고 발송 대기 상태로 둔다. 절대 발송하지 않는다. "
                     "4자리 확인 코드는 사용자 텔레그램으로만 전송되며 이 결과에는 없다. "
                     "결과의 받는 사람·제목·본문·주의를 빠짐없이 사용자에게 보여줄 것."),
     "inputSchema": {"type": "object", "required": ["number"], "properties": {
         "number": {"type": "integer"},
         "instruction": {"type": "string", "description": "답장 지시 (예: 정성스럽게 참석한다고)"},
         "option": {"type": "integer", "description": "예상 답변 1안 또는 2안을 바탕으로 할 때 1 또는 2"}}}},
    {"name": "joy_send",
     "description": ("사용자가 직접 '<번호>번에 <코드> 발송' 이라고 말했을 때만 호출. "
                     "코드를 추측하거나 지어내지 말 것. 3번 틀리면 초안이 폐기된다."),
     "inputSchema": {"type": "object", "required": ["number", "code"], "properties": {
         "number": {"type": "integer"},
         "code": {"type": "string", "description": "사용자가 알려준 4자리 확인 코드"}}}},
]


def _capture(fn, *a) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(*a)
    return buf.getvalue().strip()


def call_tool(name: str, args: dict) -> tuple[str, bool]:
    try:
        if name == "joy_list":
            return _capture(cli.cmd_list, int(args.get("count") or 15)) or "메시지가 없습니다.", False
        if name == "joy_show":
            return _capture(cli.cmd_show, str(args["number"])), False
        if name == "joy_draft":
            out, _ = cli.make_draft(str(args["number"]), args.get("option"), args.get("instruction") or "")
            return out, False
        if name == "joy_send":
            plan = actions.confirm_and_send(str(args["number"]), str(args["code"]))
            return plan.get('note') or f"발송 완료: {plan['to']} / {plan['subject']}", False
        return f"알 수 없는 도구: {name}", True
    except Exception as e:
        return f"오류: {e}", True


def handle(msg: dict) -> dict | None:
    mid, method = msg.get("id"), msg.get("method", "")
    if mid is None:                     # 알림(notification)은 응답하지 않음
        return None
    if method == "initialize":
        ver = (msg.get("params") or {}).get("protocolVersion") or PROTOCOL
        result = {"protocolVersion": ver, "capabilities": {"tools": {}},
                  "serverInfo": {"name": "joy-bridge", "version": __version__}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        p = msg.get("params") or {}
        text, err = call_tool(p.get("name", ""), p.get("arguments") or {})
        result = {"content": [{"type": "text", "text": text}], "isError": err}
    elif method == "ping":
        result = {}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def main() -> None:
    db.init()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        resp = handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
