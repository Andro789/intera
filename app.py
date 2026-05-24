import os
import sqlite3
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "intera-secret-key-2024")

DATABASE = os.path.join(os.path.dirname(__file__), "intera.db")

TOURS = [
    {
        "id": 1,
        "title": "Золотые пески Египта",
        "destination": "Египет, Шарм-эль-Шейх",
        "duration": "7 ночей / 8 дней",
        "price": 45000,
        "image": "egypt",
        "category": "beach",
        "description": "Незабываемый отдых на берегу Красного моря. Кристально чистая вода, коралловые рифы и роскошные отели.",
        "includes": ["Перелёт", "Трансфер", "Проживание 5★", "Питание All Inclusive", "Страховка"],
    },
    {
        "id": 2,
        "title": "Романтическая Турция",
        "destination": "Турция, Анталья",
        "duration": "10 ночей / 11 дней",
        "price": 52000,
        "image": "turkey",
        "category": "beach",
        "description": "Исторические достопримечательности, тёплое море и великолепная турецкая кухня.",
        "includes": ["Перелёт", "Трансфер", "Проживание 5★", "Питание Ultra All Inclusive", "Страховка"],
    },
    {
        "id": 3,
        "title": "Таинственные Мальдивы",
        "destination": "Мальдивы",
        "duration": "8 ночей / 9 дней",
        "price": 185000,
        "image": "maldives",
        "category": "beach",
        "description": "Бунгало над водой, белоснежные пляжи и лазурный океан — рай на земле.",
        "includes": ["Перелёт бизнес-класс", "Яхта-трансфер", "Бунгало над водой", "Завтрак + ужин", "Дайвинг"],
    },
    {
        "id": 4,
        "title": "Европейская классика",
        "destination": "Италия — Франция — Испания",
        "duration": "12 ночей / 13 дней",
        "price": 98000,
        "image": "europe",
        "category": "excursion",
        "description": "Рим, Париж, Барселона — три великих города за одно путешествие.",
        "includes": ["Перелёт", "Отели 4★ в центре", "Завтраки", "Гид на русском языке", "Страховка"],
    },
    {
        "id": 5,
        "title": "Таиланд: острова и джунгли",
        "destination": "Таиланд, Пхукет — Самуй",
        "duration": "14 ночей / 15 дней",
        "price": 79000,
        "image": "thailand",
        "category": "beach",
        "description": "Экзотика Юго-Восточной Азии: слоны, храмы, тропические пляжи и уличная еда.",
        "includes": ["Перелёт", "Трансфер", "Отели 4★", "Завтраки", "Экскурсия в джунгли", "Страховка"],
    },
    {
        "id": 6,
        "title": "Горная Швейцария",
        "destination": "Швейцария",
        "duration": "7 ночей / 8 дней",
        "price": 120000,
        "image": "switzerland",
        "category": "mountain",
        "description": "Альпийские вершины, кристальные озёра, шоколад и часовые мастерские.",
        "includes": ["Перелёт", "Отель 4★ в горах", "Завтрак + ужин", "Swiss Travel Pass", "Страховка"],
    },
    {
        "id": 7,
        "title": "ОАЭ: блеск Дубая",
        "destination": "ОАЭ, Дубай — Абу-Даби",
        "duration": "7 ночей / 8 дней",
        "price": 88000,
        "image": "dubai",
        "category": "city",
        "description": "Небоскрёбы, пустыня, золотые сувениры и самый высокий фонтан в мире.",
        "includes": ["Перелёт", "Отель 5★", "Завтрак + ужин", "Сафари в пустыне", "Страховка"],
    },
    {
        "id": 8,
        "title": "Сочи и Красная Поляна",
        "destination": "Россия, Сочи",
        "duration": "5 ночей / 6 дней",
        "price": 35000,
        "image": "sochi",
        "category": "mountain",
        "description": "Горнолыжные трассы, термальные источники и чёрноморское побережье.",
        "includes": ["Ж/д или перелёт", "Отель 4★", "Завтрак + ужин", "Ски-пасс", "Страховка"],
    },
]

REVIEWS = [
    {
        "name": "Елена Сидорова",
        "city": "Ростов-на-Дону",
        "text": "Отдыхали в Египте всей семьёй — просто сказка! Агентство «Интера» подобрало идеальный отель и всё чётко организовало. Никаких проблем с перелётом.",
        "tour": "Золотые пески Египта",
        "rating": 5,
    },
    {
        "name": "Андрей Петров",
        "city": "Новочеркасск",
        "text": "Тур по Европе превзошёл все ожидания. Гид профессиональный, отели в самом центре. Уже планируем следующее путешествие через «Интеру».",
        "tour": "Европейская классика",
        "rating": 5,
    },
    {
        "name": "Наталья Козлова",
        "city": "Ростов-на-Дону",
        "text": "Дубай — это что-то нереальное. Всё было организовано на высшем уровне. Сафари в пустыне запомнится на всю жизнь.",
        "tour": "ОАЭ: блеск Дубая",
        "rating": 5,
    },
]


# ---- DATABASE ----

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_db(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        db = get_db()
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS inquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                direction TEXT,
                message TEXT,
                status TEXT DEFAULT 'new',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
        """)
        db.commit()


init_db()


# ---- AUTH HELPERS ----

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Войдите в аккаунт, чтобы открыть эту страницу.", "error")
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return decorated


def current_user():
    if "user_id" not in session:
        return None
    db = get_db()
    return db.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()


@app.context_processor
def inject_user():
    return {"current_user": current_user()}


# ---- MAIN ROUTES ----

@app.route("/")
def index():
    featured = TOURS[:4]
    return render_template("index.html", tours=featured, reviews=REVIEWS)


@app.route("/tours")
def tours():
    category = request.args.get("category", "all")
    if category and category != "all":
        filtered = [t for t in TOURS if t["category"] == category]
    else:
        filtered = TOURS
    return render_template("tours.html", tours=filtered, current_category=category)


@app.route("/tour/<int:tour_id>")
def tour_detail(tour_id):
    tour = next((t for t in TOURS if t["id"] == tour_id), None)
    if not tour:
        return redirect(url_for("tours"))
    return render_template("tour_detail.html", tour=tour)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contacts", methods=["GET", "POST"])
def contacts():
    user = current_user()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        direction = request.form.get("direction", "").strip()
        message = request.form.get("message", "").strip()
        if name and phone:
            db = get_db()
            db.execute(
                "INSERT INTO inquiries (user_id, name, phone, email, direction, message, created_at) VALUES (?,?,?,?,?,?,?)",
                (
                    session.get("user_id"),
                    name, phone, email, direction, message,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
            db.commit()
            flash(f"Спасибо, {name}! Мы свяжемся с вами по номеру {phone} в ближайшее время.", "success")
        else:
            flash("Пожалуйста, укажите имя и телефон.", "error")
        return redirect(url_for("contacts"))
    return render_template("contacts.html", user=user)


# ---- AUTH ROUTES ----

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("profile"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")
        if not name or not email or not password:
            flash("Заполните все обязательные поля.", "error")
            return render_template("register.html")
        if password != password2:
            flash("Пароли не совпадают.", "error")
            return render_template("register.html")
        if len(password) < 6:
            flash("Пароль должен содержать минимум 6 символов.", "error")
            return render_template("register.html")
        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            flash("Пользователь с таким email уже зарегистрирован.", "error")
            return render_template("register.html")
        password_hash = generate_password_hash(password)
        db.execute(
            "INSERT INTO users (name, email, phone, password_hash, created_at) VALUES (?,?,?,?,?)",
            (name, email, phone, password_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        db.commit()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        flash(f"Добро пожаловать, {name}! Регистрация прошла успешно.", "success")
        return redirect(url_for("profile"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("profile"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Неверный email или пароль.", "error")
            return render_template("login.html")
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        flash(f"С возвращением, {user['name']}!", "success")
        next_page = request.form.get("next") or request.args.get("next") or url_for("profile")
        return redirect(next_page)
    return render_template("login.html", next=request.args.get("next", ""))


@app.route("/logout")
def logout():
    session.clear()
    flash("Вы вышли из аккаунта.", "success")
    return redirect(url_for("index"))


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()
    user = current_user()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        if name:
            db.execute("UPDATE users SET name = ?, phone = ? WHERE id = ?", (name, phone, user["id"]))
            db.commit()
            session["user_name"] = name
            flash("Профиль обновлён.", "success")
        return redirect(url_for("profile"))
    inquiries = db.execute(
        "SELECT * FROM inquiries WHERE user_id = ? ORDER BY created_at DESC",
        (user["id"],),
    ).fetchall()
    return render_template("profile.html", user=user, inquiries=inquiries)


@app.route("/profile/change-password", methods=["POST"])
@login_required
def change_password():
    db = get_db()
    user = current_user()
    old_password = request.form.get("old_password", "")
    new_password = request.form.get("new_password", "")
    new_password2 = request.form.get("new_password2", "")
    if not check_password_hash(user["password_hash"], old_password):
        flash("Текущий пароль введён неверно.", "error")
    elif len(new_password) < 6:
        flash("Новый пароль должен содержать минимум 6 символов.", "error")
    elif new_password != new_password2:
        flash("Новые пароли не совпадают.", "error")
    else:
        db.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (generate_password_hash(new_password), user["id"]),
        )
        db.commit()
        flash("Пароль успешно изменён.", "success")
    return redirect(url_for("profile"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=True)
