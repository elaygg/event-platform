from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .models import User

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        if User.get_or_none((User.username == username) | (User.email == email)):
            flash("A user with that name or email already exists!", "error")
            return redirect(url_for("auth.register"))

        hashed_pw = generate_password_hash(password)

        user = User.create(username=username, email=email, password_hash=hashed_pw)

        session["user_id"] = user.id
        return redirect(url_for("events.index"))

    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.get_or_none(User.username == username)

        if user and check_password_hash(user.password_hash, password):
            session["user_id"] = user.id
            return redirect(url_for("events.index"))
        else:
            flash("Invalid user name or password!", "error")
            return redirect(url_for("auth.login"))

    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("events.index"))
