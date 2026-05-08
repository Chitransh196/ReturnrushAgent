from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.core.dependencies import get_current_user
from app.services.message_service import get_pending_messages_for_cafe, mark_message_sent
from app.utils.whatsapp import build_wa_link

router = APIRouter(tags=["dashboard"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = get_pending_messages_for_cafe(db, current_user.cafe_id)

    for row in rows:
        row["wa_link"] = build_wa_link(row["customer_phone"], row["message_text"])

    # Compute stats in Python — avoid broken Jinja2 selectattr filters
    total = len(rows)
    pending_count = sum(1 for r in rows if r["status"] == "pending")
    sent_count    = sum(1 for r in rows if r["status"] == "sent")
    stage3_count  = sum(1 for r in rows if r["stage"] == 3)

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "rows": rows,
            "user": current_user,
            "total": total,
            "pending_count": pending_count,
            "sent_count": sent_count,
            "stage3_count": stage3_count,
        },
    )


@router.post("/dashboard/mark-sent/{message_id}")
def mark_sent(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    msg = mark_message_sent(db, message_id)
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"success": True, "message_id": message_id, "status": msg.status}
