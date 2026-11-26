"""SQLite 저장소 — 중복 제거, 처리 상태, 답장(텔레그램 매핑·발송 대기·발송 기록)."""
import hashlib
import hmac
import json
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterable

from .config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id            TEXT PRIMARY KEY,   -- "<source>:<native_id>"
    source        TEXT NOT NULL,      -- gmail | kakaomail | sms | kakao ...
    sender        TEXT,
    subject       TEXT,
    body          TEXT,
    received_at   TEXT,
    ingested_at   TEXT NOT NULL,
    category      TEXT,               -- schedule | action | news | ignore
    summary       TEXT,
    schedule_json TEXT,
    draft_json    TEXT,
    processed     INTEGER DEFAULT 0,
    notified      INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_unprocessed ON messages(processed, ingested_at);
CREATE INDEX IF NOT EXISTS idx_unnotified  ON messages(notified, category);

CREATE TABLE IF NOT EXISTS state (k TEXT PRIMARY KEY, v TEXT);

-- 텔레그램 메시지 <-> 메일 연결 (알림에 '답장'하면 어느 메일인지 알기 위해)
CREATE TABLE IF NOT EXISTS tg_map (
    tg_msg_id INTEGER PRIMARY KEY,
    mail_id   TEXT NOT NULL,
    token     TEXT
);

-- 발송 대기 초안 (반드시 사용자가 '발송'을 눌러야 나감)
CREATE TABLE IF NOT EXISTS pending (
    token      TEXT PRIMARY KEY,
    mail_id    TEXT NOT NULL,
    body       TEXT NOT NULL,
    plan_json  TEXT,
    created_at TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'pending'   -- pending|sending|sent|failed|cancelled
);

CREATE TABLE IF NOT EXISTS sent_log (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    mail_id  TEXT, account TEXT, to_addr TEXT, subject TEXT, sent_at TEXT
);
"""


@contextmanager
def conn():
    c = sqlite3.connect(DB_PATH, timeout=30)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init() -> None:
    with conn() as c:
        c.executescript(SCHEMA)
        for ddl in ("ALTER TABLE messages ADD COLUMN detail_json TEXT",   # 마이그레이션
                    "ALTER TABLE pending ADD COLUMN code_hash TEXT",
                    "ALTER TABLE pending ADD COLUMN tries INTEGER DEFAULT 0"):
            try:
                c.execute(ddl)
            except sqlite3.OperationalError:
                pass


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# ── 메시지 ────────────────────────────────────────────────────────────────────
def insert_message(*, msg_id: str, source: str, sender: str, subject: str,
                   body: str, received_at: str | None) -> bool:
    with conn() as c:
        cur = c.execute(
            "INSERT OR IGNORE INTO messages "
            "(id, source, sender, subject, body, received_at, ingested_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (msg_id, source, sender, subject, body, received_at, now_iso()),
        )
        return cur.rowcount > 0


def unprocessed(limit: int = 20) -> list[sqlite3.Row]:
    with conn() as c:
        return c.execute("SELECT rowid AS num, * FROM messages WHERE processed = 0 "
                         "ORDER BY ingested_at LIMIT ?", (limit,)).fetchall()


def save_analysis(msg_id: str, result: dict[str, Any]) -> None:
    detail = {"key_points": result.get("key_points") or [],
              "urgency": result.get("urgency", "normal")}
    with conn() as c:
        c.execute(
            "UPDATE messages SET processed=1, category=?, summary=?, "
            "schedule_json=?, draft_json=?, detail_json=? WHERE id=?",
            (result.get("category", "news"), result.get("summary", ""),
             json.dumps(result["schedule"], ensure_ascii=False) if result.get("schedule") else None,
             json.dumps(result["drafts"], ensure_ascii=False) if result.get("drafts") else None,
             json.dumps(detail, ensure_ascii=False), msg_id),
        )


def mark_failed(msg_id: str) -> None:
    with conn() as c:
        c.execute("UPDATE messages SET processed=1, category='ignore', "
                  "summary='분석 실패' WHERE id=?", (msg_id,))


def pending_notify(categories: Iterable[str]) -> list[sqlite3.Row]:
    cats = tuple(categories)
    marks = ",".join("?" * len(cats))
    with conn() as c:
        return c.execute(
            f"SELECT rowid AS num, * FROM messages WHERE processed=1 AND notified=0 "
            f"AND category IN ({marks}) ORDER BY received_at", cats).fetchall()


def mark_notified(ids: list[str]) -> None:
    if ids:
        with conn() as c:
            c.executemany("UPDATE messages SET notified=1 WHERE id=?", [(i,) for i in ids])


def get_by_num(num: int) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT rowid AS num, * FROM messages WHERE rowid=?",
                         (num,)).fetchone()


def get_by_id(mail_id: str) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT rowid AS num, * FROM messages WHERE id=?",
                         (mail_id,)).fetchone()


def recent(limit: int = 10) -> list[sqlite3.Row]:
    with conn() as c:
        return c.execute(
            "SELECT rowid AS num, * FROM messages WHERE processed=1 "
            "AND category IN ('schedule','action','news') "
            "ORDER BY ingested_at DESC LIMIT ?", (limit,)).fetchall()


# ── 상태 ──────────────────────────────────────────────────────────────────────
def get_state(k: str, default: str = "") -> str:
    with conn() as c:
        row = c.execute("SELECT v FROM state WHERE k=?", (k,)).fetchone()
        return row["v"] if row else default


def set_state(k: str, v: str) -> None:
    with conn() as c:
        c.execute("INSERT INTO state(k,v) VALUES(?,?) "
                  "ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, v))


# ── 답장 ──────────────────────────────────────────────────────────────────────
def map_tg(tg_msg_id: int, mail_id: str, token: str | None = None) -> None:
    with conn() as c:
        c.execute("INSERT OR REPLACE INTO tg_map(tg_msg_id, mail_id, token) VALUES(?,?,?)",
                  (tg_msg_id, mail_id, token))


def lookup_tg(tg_msg_id: int) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT * FROM tg_map WHERE tg_msg_id=?", (tg_msg_id,)).fetchone()


CODE_CHARS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"   # 헷갈리는 0/O, 1/I/L 제외


def _code_hash(token: str, code: str) -> str:
    return hashlib.sha256(f"{token}:{code.strip().upper()}".encode()).hexdigest()


def save_pending(mail_id: str, body: str, plan: dict | None) -> tuple[str, str]:
    """발송 대기 생성 → (token, code). 코드는 해시로만 저장한다."""
    token = secrets.token_hex(8)
    code = "".join(secrets.choice(CODE_CHARS) for _ in range(4))
    with conn() as c:
        # 같은 메일의 이전 대기 초안은 폐기 (가장 최근 초안만 유효)
        c.execute("UPDATE pending SET status='replaced' WHERE mail_id=? AND status='pending'", (mail_id,))
        c.execute("INSERT INTO pending(token, mail_id, body, plan_json, created_at, code_hash, tries) "
                  "VALUES(?,?,?,?,?,?,0)",
                  (token, mail_id, body, json.dumps(plan, ensure_ascii=False) if plan else None,
                   now_iso(), _code_hash(token, code)))
    return token, code


def latest_pending(mail_id: str) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT * FROM pending WHERE mail_id=? ORDER BY created_at DESC LIMIT 1",
                         (mail_id,)).fetchone()


def code_matches(p: sqlite3.Row, code: str) -> bool:
    return hmac.compare_digest(p["code_hash"] or "", _code_hash(p["token"], code or ""))


def bump_tries(token: str) -> int:
    with conn() as c:
        c.execute("UPDATE pending SET tries = COALESCE(tries,0) + 1 WHERE token=?", (token,))
        return c.execute("SELECT tries FROM pending WHERE token=?", (token,)).fetchone()["tries"]


def get_pending(token: str) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT * FROM pending WHERE token=?", (token,)).fetchone()


def claim_pending(token: str) -> sqlite3.Row | None:
    """'발송'을 두 번 눌러도 한 번만 나가도록 원자적으로 선점."""
    with conn() as c:
        cur = c.execute("UPDATE pending SET status='sending' "
                        "WHERE token=? AND status='pending'", (token,))
        if cur.rowcount != 1:
            return None
        return c.execute("SELECT * FROM pending WHERE token=?", (token,)).fetchone()


def set_pending(token: str, status: str) -> None:
    with conn() as c:
        c.execute("UPDATE pending SET status=? WHERE token=?", (status, token))


def log_sent(mail_id: str, account: str, to_addr: str, subject: str) -> None:
    with conn() as c:
        c.execute("INSERT INTO sent_log(mail_id, account, to_addr, subject, sent_at) "
                  "VALUES(?,?,?,?,?)", (mail_id, account, to_addr, subject, now_iso()))
