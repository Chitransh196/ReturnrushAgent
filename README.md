# ReturnRush 🚀
**Agentic Customer Retention System for Cafés**

---

## Quick Start

```bash
# 1. Clone & setup
cp .env.example .env
# Edit .env with your DB credentials

# 2. Install deps
pip install -r requirements.txt

# 3. Seed database
python seed.py

# 4. Trigger agent (optional, runs daily at 9am automatically)
python run_agent_now.py

# 5. Run
uvicorn app.main:app --reload --port 8000
```

---

## URLs

| URL | Purpose |
|-----|---------|
| `/c/{cafe_slug}` | QR landing page (customer check-in) |
| `/auth/login` | Staff login |
| `/dashboard` | Message queue (protected) |
| `/api/docs` | Swagger UI |

**Default credentials (after seed):**
- Email: `admin@sunrise.com`
- Password: `admin123`
- QR URL: `/c/sunrise-cafe`

---

## Architecture

```
QR Scan → /c/{slug}
  → generate 10-min session token
  → show phone form

Customer submits phone → /capture
  → validate token (not expired, not used)
  → mark token used
  → create/update customer
  → clear pending messages (revisit reset)

Daily agent (9am) → decision_engine.py
  → calculate_churn_score() per customer
  → decide_action() — strict stage logic
    day 3+ → stage 1 (if not sent)
    day 5+ → stage 2 (if not sent)
    day 7+ → stage 3 (if not sent)
  → insert message status=pending

Dashboard → /dashboard
  → staff sees pending messages
  → clicks Send → opens WhatsApp
  → JS marks message sent via POST /dashboard/mark-sent/{id}
```

---

## Stage Messaging

| Stage | Trigger | Tone |
|-------|---------|------|
| 1 | Day 3 | Friendly reminder |
| 2 | Day 5 | Incentive offer |
| 3 | Day 7 | Urgency / last chance |

**Rules:** Each stage sent ONCE. Max 3 messages. Never repeated. Resets on revisit.

---

## DB Tables

- `cafes` — Multi-café support
- `users` — Staff accounts (per café)
- `customers` — Phone + visit tracking
- `session_tokens` — Anti-link-sharing (10min, single-use)
- `messages` — Queue with stage + status
