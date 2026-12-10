from flask import Flask, redirect, render_template, request, session, url_for
from connect_database import connect_database

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = "change-this-to-a-long-random-secret-key"


def get_user(username, password):
    """İstifadəçini bazada yoxlayır və ad/soyad məlumatını qaytarır."""
    cursor, conn = connect_database()
    try:
        cursor.execute(
            """
            SELECT name, surname
            FROM users
            WHERE username = %s AND password = %s
            """,
            (username, password),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def render_home(error=None):
    return render_template(
        "main.html",
        user_data=session.get("user_data"),
        login_error=error,
    )


@app.route("/", methods=["GET"])
def index():
    # Saytın əsas səhifəsi main.html daxilindəki SPA-dır.
    return redirect(url_for("home"))


@app.route("/home", methods=["GET", "POST"])
def home():
    # main.html-dəki login formunun action atributu boş olduğuna görə
    # POST sorğusu hazırda /home ünvanına göndərilir.
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        if not username or not password:
            return render_home("İstifadəçi adı və şifrəni daxil edin.")

        result = get_user(username, password)

        if result is None:
            return render_home("İstifadəçi adı və ya şifrə yanlışdır.")

        session["user_data"] = {
            "name": result[0],
            "surname": result[1],
            "username": username,
        }
        return redirect(url_for("home"))

    return render_home()


@app.route("/login", methods=["GET", "POST"])
def login():
    # Ayrı login.html səhifəsi istifadə edilərsə də, bu endpoint işləyir.
    if request.method == "GET":
        return render_template("login.html", error=None)

    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    if not username or not password:
        return render_template(
            "login.html",
            error="İstifadəçi adı və şifrəni daxil edin.",
        )

    result = get_user(username, password)

    if result is None:
        return render_template(
            "login.html",
            error="İstifadəçi adı və ya şifrə yanlışdır.",
        )

    session["user_data"] = {
        "name": result[0],
        "surname": result[1],
        "username": username,
    }
    return redirect(url_for("home"))


# Bu bölmələr main.html daxilində SPA view-ları kimi göstərilir.
# Ayrı men.html, women.html və about.html faylları tələb olunmur.
@app.route("/men", methods=["GET"])
@app.route("/women", methods=["GET"])
@app.route("/about", methods=["GET"])
def spa_sections():
    return redirect(url_for("home"))


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


# form.html qeydiyyat/test formunun backend-i.
@app.route("/addForm", methods=["GET", "POST"])
def add_form():
    if request.method == "GET":
        return render_template("form.html")

    name = (request.form.get("name") or "").strip()
    surname = (request.form.get("surname") or "").strip()
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""

    if not all([name, surname, username, password]):
        return render_template("form.html", error="Bütün xanaları doldurun.")

    cursor, conn = connect_database()
    try:
        cursor.execute(
            """
            INSERT INTO users (name, surname, username, password)
            VALUES (%s, %s, %s, %s)
            """,
            (name, surname, username, password),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
