from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional

from database import init_db, get_db, Registration

app = FastAPI(title="Рануралан — беговой клуб")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

init_db()

# ---------- статичный контент клуба (потом можно вынести в БД) ----------

TRAININGS = [
    {"day": "Вторник", "time": "19:00", "title": "Темповая тренировка", "place": "Парк у пруда, старт от главного входа", "level": "Средний / продвинутый"},
    {"day": "Четверг", "time": "19:00", "title": "Интервалы на стадионе", "place": "Стадион «Динамо»", "level": "Любой уровень"},
    {"day": "Суббота", "time": "08:00", "title": "Длительная трейловая пробежка", "place": "Подножье хребта, сбор на парковке лесопарка", "level": "Средний / продвинутый"},
    {"day": "Воскресенье", "time": "09:00", "title": "Лёгкий восстановительный бег", "place": "Набережная", "level": "Новички приветствуются"},
]

NEWS = [
    {
        "date": "3 августа 2026",
        "title": "Открыт набор в группу для новичков",
        "text": "Стартует новый поток для тех, кто никогда не бегал регулярно. Первая встреча — обзор техники бега и разбор частых ошибок.",
    },
    {
        "date": "20 июля 2026",
        "title": "Клубный трейл-забег «Хребтовка»",
        "text": "В следующем месяце проводим собственный забег на 12 и 21 км по хребту. Регистрация участников клуба — через форму на сайте.",
    },
    {
        "date": "5 июля 2026",
        "title": "Итоги полумарафона",
        "text": "12 участников клуба финишировали на городском полумарафоне, трое показали личные рекорды. Поздравляем!",
    },
]


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"active": "home", "next_trainings": TRAININGS[:2], "latest_news": NEWS[:2]},
    )


@app.get("/schedule", response_class=HTMLResponse)
def schedule(request: Request):
    return templates.TemplateResponse(
        request, "schedule.html", {"active": "schedule", "trainings": TRAININGS}
    )


@app.get("/news", response_class=HTMLResponse)
def news(request: Request):
    return templates.TemplateResponse(request, "news.html", {"active": "news", "news": NEWS})


@app.get("/register", response_class=HTMLResponse)
def register_form(request: Request, ok: Optional[bool] = None):
    return templates.TemplateResponse(
        request, "register.html", {"active": "register", "ok": ok}
    )


@app.post("/register")
def register_submit(
    request: Request,
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(""),
    level: str = Form(...),
    comment: str = Form(""),
    db: Session = Depends(get_db),
):
    entry = Registration(name=name.strip(), phone=phone.strip(), email=email.strip() or None, level=level, comment=comment.strip() or None)
    db.add(entry)
    db.commit()
    return RedirectResponse(url="/register?ok=1", status_code=303)


@app.get("/contacts", response_class=HTMLResponse)
def contacts(request: Request):
    return templates.TemplateResponse(request, "contacts.html", {"active": "contacts"})


# ---------- служебная страница для организаторов: список заявок ----------

@app.get("/admin/registrations", response_class=HTMLResponse)
def admin_registrations(request: Request, db: Session = Depends(get_db)):
    entries = db.query(Registration).order_by(Registration.created_at.desc()).all()
    return templates.TemplateResponse(
        request, "admin_registrations.html", {"active": "", "entries": entries}
    )
