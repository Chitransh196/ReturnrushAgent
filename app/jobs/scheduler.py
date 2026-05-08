from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.database import SessionLocal
from app.models.cafe import Cafe
from app.agent.decision_engine import run_agent_for_cafe
import logging

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler()


def run_daily_agent():
    """Runs daily. For each café: run agent, queue messages."""
    db = SessionLocal()
    try:
        cafes = db.query(Cafe).all()
        total_actions = 0
        for cafe in cafes:
            actions = run_agent_for_cafe(db, cafe.id)
            total_actions += len(actions)
            if actions:
                logger.info(f"Café '{cafe.slug}': {len(actions)} messages queued.")
        logger.info(f"Daily agent run complete. Total actions: {total_actions}")
    except Exception as e:
        logger.error(f"Scheduler error: {e}")
    finally:
        db.close()


def start_scheduler():
    scheduler.add_job(
        run_daily_agent,
        trigger=CronTrigger(hour=9, minute=0),  # 9am daily
        id="daily_agent",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started. Agent runs daily at 09:00.")


def stop_scheduler():
    scheduler.shutdown()
