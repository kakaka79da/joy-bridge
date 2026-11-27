"""오케스트레이터 — 수집 → 분석 → 알림 루프.  (python -m assistant.main)"""
import logging
import os
import signal
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from . import brain, db, phone_reply, notifier
from .config import ENABLE_OUTLOOK, NEWS_DIGEST_HOURS, POLL_INTERVAL_SEC, TIMEZONE

logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="%(asctime)s [%(name)s] %(levelname)s %(message)s")
log = logging.getLogger("main")
_running = True


def _stop(signum, frame):  # noqa: ARG001
    global _running
    log.info("종료 신호 수신")
    _running = False


def collect() -> int:
    total = 0
    if ENABLE_OUTLOOK:
        try:
            from .sources import outlook
            total += outlook.poll()
        except Exception as e:
            log.error("Outlook 수집 실패: %s", e)
    if os.getenv("IMAP_ACCOUNTS", "").strip():
        try:
            from .sources import imap_mail
            total += imap_mail.poll()
        except Exception as e:
            log.error("IMAP 수집 실패: %s", e)
    return total


def analyze() -> int:
    today = datetime.now(ZoneInfo(TIMEZONE)).strftime("%Y-%m-%d (%a)")
    done = 0
    for row in db.unprocessed(limit=20):
        try:
            result = brain.analyze(source=row["source"], sender=row["sender"] or "",
                                   subject=row["subject"] or "", body=row["body"] or "",
                                   today=today)
            result = phone_reply.triage(row, result)   # 짧은 메신저 잡담은 초안·즉시 알림 없이
            db.save_analysis(row["id"], result)
            done += 1
            log.info("분석 #%s → %s", row["num"], result.get("category"))
        except Exception as e:
            log.error("분석 실패 #%s: %s", row["num"], e)
            db.mark_failed(row["id"])
    return done


def push() -> None:
    quiet = notifier.is_quiet_now()

    sent_ids: list[str] = []
    for row in db.pending_notify(["schedule", "action"]):
        text = (notifier.format_schedule(row) if row["category"] == "schedule"
                else notifier.format_action(row))
        mid = notifier.send(text, silent=quiet, buttons=notifier.buttons_for(row))
        if mid:
            db.map_tg(mid, row["id"])        # 이 알림에 '답장'하면 해당 메일로 연결
            sent_ids.append(row["id"])
    db.mark_notified(sent_ids)

    now = datetime.now(ZoneInfo(TIMEZONE))
    stamp = now.strftime("%Y-%m-%d-%H")
    if now.hour in NEWS_DIGEST_HOURS and db.get_state("last_digest") != stamp:
        news = db.pending_notify(["news"])
        if news and notifier.send(notifier.format_digest(news), silent=quiet):
            db.mark_notified([r["id"] for r in news])
        db.set_state("last_digest", stamp)

    db.mark_notified([r["id"] for r in db.pending_notify(["ignore"])])


def main() -> None:
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    db.init()
    log.info("비서 시작 — 수집 주기 %d초", POLL_INTERVAL_SEC)

    while _running:
        try:
            collect()
            analyze()
            phone_reply.expire()
            push()
        except Exception as e:
            log.exception("루프 오류: %s", e)
        for _ in range(POLL_INTERVAL_SEC):
            if not _running:
                break
            time.sleep(1)
    log.info("종료")


if __name__ == "__main__":
    main()
