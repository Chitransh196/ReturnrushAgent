"""
run_agent_now.py — Manually trigger agent run (skip waiting for 9am cron).
Usage: python run_agent_now.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models.cafe import Cafe
from app.agent.decision_engine import run_agent_for_cafe


def main():
    db = SessionLocal()
    try:
        cafes = db.query(Cafe).all()
        for cafe in cafes:
            print(f"\n🤖 Running agent for: {cafe.name}")
            actions = run_agent_for_cafe(db, cafe.id)
            if actions:
                for a in actions:
                    print(f"   Stage {a['stage']} queued for customer #{a['customer_id']} "
                          f"(churn: {a['churn_score']['churn_risk']}, "
                          f"days: {a['churn_score']['days_since_visit']})")
            else:
                print("   No actions needed.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
