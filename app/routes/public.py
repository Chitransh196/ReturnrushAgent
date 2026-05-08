from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.cafe import Cafe
from app.services.token_service import create_session_token, validate_token_only
from app.utils.security import sign_gate_cookie, verify_gate_cookie
from app.config import get_settings

router = APIRouter(tags=["public"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")
settings = get_settings()

GATE_COOKIE = "rr_gate"
GATE_MAX_AGE = 60


def _blocked(request: Request, cafe=None):
    return templates.TemplateResponse(
        "blocked.html",
        {"request": request, "cafe": cafe},
        status_code=403,
    )


@router.get("/entry/{entry_secret}/{cafe_slug}")
def qr_entry(entry_secret: str, cafe_slug: str, request: Request, db: Session = Depends(get_db)):
    cafe = db.query(Cafe).filter(Cafe.slug == cafe_slug).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Café not found")

    if entry_secret != cafe.entry_secret:
        return _blocked(request, cafe)

    cookie_val = sign_gate_cookie(cafe.id, settings.SECRET_KEY)
    response = RedirectResponse(url=f"/c/{cafe_slug}", status_code=302)
    response.set_cookie(
        key=GATE_COOKIE,
        value=cookie_val,
        max_age=GATE_MAX_AGE,
        httponly=True,
        samesite="lax",
        secure=True,
    )
    return response


@router.get("/c/{cafe_slug}", response_class=HTMLResponse)
def qr_landing(cafe_slug: str, request: Request, t: str = None, db: Session = Depends(get_db)):
    cafe = db.query(Cafe).filter(Cafe.slug == cafe_slug).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Café not found")

    if not t:
        gate = request.cookies.get(GATE_COOKIE, "")
        if not verify_gate_cookie(gate, cafe.id, settings.SECRET_KEY, GATE_MAX_AGE):
            return _blocked(request, cafe)

        token = create_session_token(db, cafe.id)
        response = RedirectResponse(url=f"/c/{cafe_slug}?t={token.token}", status_code=302)
        response.delete_cookie(GATE_COOKIE)
        return response

    valid, error_msg = validate_token_only(db, t)
    if not valid:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "cafe": cafe, "token": None, "error": error_msg},
        )

    return templates.TemplateResponse(
        "index.html",
        {"request": request, "cafe": cafe, "token": t, "error": None},
    )


@router.get("/display/{cafe_slug}", response_class=HTMLResponse)
def display_screen(cafe_slug: str, request: Request, db: Session = Depends(get_db)):
    cafe = db.query(Cafe).filter(Cafe.slug == cafe_slug).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Café not found")
    return templates.TemplateResponse("display.html", {"request": request, "cafe": cafe})


@router.get("/api/fresh-token/{cafe_slug}")
def get_fresh_token(cafe_slug: str, db: Session = Depends(get_db)):
    cafe = db.query(Cafe).filter(Cafe.slug == cafe_slug).first()
    if not cafe:
        raise HTTPException(status_code=404, detail="Café not found")
    token = create_session_token(db, cafe.id)
    return {
        "token": token.token,
        "expires_at": token.expires_at.isoformat(),
        "url": f"/entry/{cafe.entry_secret}/{cafe.slug}",
    }