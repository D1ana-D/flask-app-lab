from flask import render_template, request, url_for, redirect, flash, make_response
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import select
from app import db
from . import user_bp
from .models import User
from .forms import RegistrationForm, LoginForm


@user_bp.route("/hi/<string:name>")
def greetings(name):
    name_upper = name.upper()
    age = request.args.get("age", None, type=int)
    return render_template("users/hi.html", name=name_upper, age=age)


@user_bp.route("/admin")
def admin():
    to_url = url_for("users.greetings", name="administrator", age=45, _external=True)
    return redirect(to_url)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            password=""
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f"Account created for {form.username.data}! Тепер ви можете увійти.", "success")
        return redirect(url_for("users.login"))

    return render_template("users/register.html", form=form, title="Register")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))

    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.execute(
            select(User).where(User.email == form.email.data)
        ).scalar_one_or_none()

        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash("Ви успішно увійшли в систему!", "success")
            next_page = request.args.get("next")
            return redirect(next_page) if next_page else redirect(url_for("users.account"))
        else:
            flash("Невірний email або пароль! Спробуйте ще раз.", "danger")

    return render_template("users/login.html", form=form, title="Login")


@user_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Ви успішно вийшли з системи.", "info")
    return redirect(url_for("users.login"))


@user_bp.route("/account")
@login_required
def account():
    return render_template("users/account.html", title="Account", user=current_user)


@user_bp.route("/")
@login_required
def users_list():
    users = db.session.execute(select(User).order_by(User.id)).scalars().all()
    return render_template("users/users_list.html", users=users, title="Users List")


@user_bp.route("/profile", methods=["GET"])
@login_required
def profile():
    username = current_user.username
    cookies = request.cookies
    theme = cookies.get("theme", "light")

    return render_template("users/profile.html", username=username, cookies=cookies, theme=theme)


@user_bp.route("/cookie/add", methods=["POST"])
@login_required
def add_cookie():
    key = request.form.get("key")
    value = request.form.get("value")
    max_age = request.form.get("max_age", type=int)

    response = make_response(redirect(url_for("users.profile")))
    if key and value:
        if max_age and max_age > 0:
            response.set_cookie(key, value, max_age=max_age)
        else:
            response.set_cookie(key, value)
        flash(f"Кукі '{key}' успішно додано!", "success")
    else:
        flash("Будь ласка, вкажіть ключ та значення кукі!", "error")

    return response


@user_bp.route("/cookie/delete", methods=["POST"])
@login_required
def delete_cookie():
    key = request.form.get("key")
    response = make_response(redirect(url_for("users.profile")))
    if key:
        if key in request.cookies:
            response.delete_cookie(key)
            flash(f"Кукі '{key}' успішно видалено!", "info")
        else:
            flash(f"Кукі з ключем '{key}' не знайдено!", "error")
    return response


@user_bp.route("/cookie/delete_all", methods=["POST"])
@login_required
def delete_all_cookies():
    response = make_response(redirect(url_for("users.profile")))
    for key in request.cookies:
        response.delete_cookie(key)
    flash("Усі кукі успішно видалено!", "info")
    return response


@user_bp.route("/change_theme/<string:theme_name>")
def change_theme(theme_name):
    response = make_response(redirect(url_for("users.profile")))
    response.set_cookie("theme", theme_name, max_age=30*24*60*60)
    flash(f"Кольорову схему змінено на {theme_name}!", "success")
    return response