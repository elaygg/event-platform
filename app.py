from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import config
from models import Category, Event, Registration, User, db

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


@app.before_request
def before_request():
    db.connect()


@app.after_request
def after_request(response):
    db.close()
    return response


@app.context_processor
def inject_user():
    user = None
    if "user_id" in session:
        user = User.get_or_none(User.id == session["user_id"])
    return dict(current_user=user)


@app.route("/")
def index():
    featured_events = Event.select().order_by(Event.date_time).limit(3)
    return render_template("index.html", events=featured_events)


@app.route("/events")
def events_list():
    query = Event.select()

    search_query = request.args.get("search")
    if search_query:
        query = query.where(
            (Event.title.contains(search_query))
            | (Event.location.contains(search_query))
        )

    all_events = query.order_by(Event.date_time)
    return render_template("events.html", events=all_events)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        if User.get_or_none((User.username == username) | (User.email == email)):
            flash("A user with that name or email already exists!")
            return redirect(url_for("register"))

        hashed_pw = generate_password_hash(password)

        user = User.create(username=username, email=email, password_hash=hashed_pw)

        session["user_id"] = user.id
        return redirect(url_for("index"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.get_or_none(User.username == username)

        if user and check_password_hash(user.password_hash, password):
            session["user_id"] = user.id
            return redirect(url_for("index"))
        else:
            flash("Invalid user name or password!")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("index"))


@app.route("/event/<int:id>")
def event_detail(id):
    event = Event.get_or_none(Event.id == id)
    if not event:
        return "Event was not found", 404

    is_registered = False
    if "user_id" in session:
        is_registered = (
            Registration.select()
            .where(
                (Registration.user == session["user_id"])
                & (Registration.event == event)
            )
            .exists()
        )

    return render_template(
        "event_detail.html", event=event, is_registered=is_registered
    )


@app.route("/event/<int:id>/join", methods=["POST"])
def join_event(id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    event = Event.get_or_none(Event.id == id)
    user_id = session["user_id"]

    if (
        not Registration.select()
        .where((Registration.user == user_id) & (Registration.event == event))
        .exists()
    ):
        Registration.create(user=user_id, event=event)
        flash("You have successfully registered for the event!")
    else:
        flash("You are alreay registered for this event.")

    return redirect(url_for("event_detail", id=id))


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.get_by_id(session["user_id"])

    registrations = Registration.select().where(Registration.user == user)

    return render_template("dashboard.html", user=user, registrations=registrations)


@app.route("/cancel_registration/<int:reg_id>", methods=["POST"])
def cancel_registration(reg_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    reg = Registration.get_or_none(Registration.id == reg_id)
    if reg and reg.user.id == session["user_id"]:
        reg.delete_instance()
        flash("Registration cancelled.")

    return redirect(url_for("dashboard"))


def check_admin():
    if "user_id" not in session:
        return False
    user = User.get_or_none(User.id == session["user_id"])
    return user and user.is_admin


@app.route("/admin")
def admin_dashboard():
    if not check_admin():
        flash("Acess denied. Admins only.")
        return redirect(url_for("index"))

    events = Event.select().order_by(Event.date_time.desc())
    categories = Category.select()
    return render_template(
        "admin/admin_dashboard.html", events=events, categories=categories
    )


@app.route("/admin/event/new", methods=["GET", "POST"])
@app.route("/admin/event/<int:id>/edit", methods=["GET", "POST"])
def edit_event(id=None):
    if not check_admin():
        return redirect(url_for("index"))

    event = Event.get_or_none(Event.id == id) if id else None
    categories = Category.select()

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        date_time_str = request.form["date_time"]
        date_time_obj = datetime.strptime(date_time_str, "%Y-%m-%dT%H:%M")
        location = request.form["location"]
        category_id = request.form["category"]

        if event:
            event.title = title
            event.description = description
            event.date_time = date_time_obj
            event.location = location
            event.category = category_id
            event.save()
            flash("Event updated successfully!")
        else:
            Event.create(
                title=title,
                description=description,
                date_time=date_time_obj,
                location=location,
                category=category_id,
                organizer=session["user_id"],
            )
            flash("New event created!")
        return redirect(url_for("admin_dashboard"))

    return render_template("admin/edit_event.html", event=event, categories=categories)


@app.route("/admin/event/<int:id>/delete", methods=["POST"])
def delete_event(id):
    if not check_admin():
        return redirect(url_for("index"))

    event = Event.get_or_none(Event.id == id)
    if event:
        Registration.delete().where(Registration.event == event).execute()
        event.delete_instance()
        flash("Event deleted!")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/category/new", methods=["POST"])
def add_category():
    if not check_admin():
        return redirect(url_for("index"))

    name = request.form["name"]
    if name:
        Category.get_or_create(name=name)
        flash("Category added!")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=config.DEBUG)
