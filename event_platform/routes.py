from datetime import datetime

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from .models import Category, Event, Registration, User, db

bp = Blueprint("main", __name__)


@bp.before_app_request
def before_request():
    db.connect(reuse_if_open=True)


@bp.teardown_app_request
def teardown_request(exception):
    if not db.is_closed():
        db.close()


@bp.app_context_processor
def inject_user():
    user = None
    if "user_id" in session:
        user = User.get_or_none(User.id == session["user_id"])
    return dict(current_user=user)


@bp.route("/")
def index():
    featured_events = Event.select().order_by(Event.date_time).limit(3)
    return render_template("index.html", events=featured_events)


@bp.route("/events")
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


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        if User.get_or_none((User.username == username) | (User.email == email)):
            flash("A user with that name or email already exists!")
            return redirect(url_for("main.register"))

        hashed_pw = generate_password_hash(password)

        user = User.create(username=username, email=email, password_hash=hashed_pw)

        session["user_id"] = user.id
        return redirect(url_for("main.index"))

    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.get_or_none(User.username == username)

        if user and check_password_hash(user.password_hash, password):
            session["user_id"] = user.id
            return redirect(url_for("main.index"))
        else:
            flash("Invalid user name or password!")
            return redirect(url_for("main.login"))

    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("main.index"))


@bp.route("/event/<int:id>")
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


@bp.route("/event/<int:id>/join", methods=["POST"])
def join_event(id):
    if "user_id" not in session:
        return redirect(url_for("main.login"))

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

    return redirect(url_for("main.event_detail", id=id))


@bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("main.login"))

    user = User.get_by_id(session["user_id"])

    registrations = Registration.select().where(Registration.user == user)

    return render_template("dashboard.html", user=user, registrations=registrations)


@bp.route("/cancel_registration/<int:reg_id>", methods=["POST"])
def cancel_registration(reg_id):
    if "user_id" not in session:
        return redirect(url_for("main.login"))

    reg = Registration.get_or_none(Registration.id == reg_id)
    if reg and reg.user.id == session["user_id"]:
        reg.delete_instance()
        flash("Registration cancelled.")

    return redirect(url_for("main.dashboard"))


def check_admin():
    if "user_id" not in session:
        return False
    user = User.get_or_none(User.id == session["user_id"])
    return user and user.is_admin


@bp.route("/admin")
def admin_dashboard():
    if not check_admin():
        flash("Acess denied. Admins only.")
        return redirect(url_for("main.index"))

    events = Event.select().order_by(Event.date_time.desc())
    categories = Category.select()
    return render_template(
        "admin/admin_dashboard.html", events=events, categories=categories
    )


@bp.route("/admin/event/new", methods=["GET", "POST"])
@bp.route("/admin/event/<int:id>/edit", methods=["GET", "POST"])
def edit_event(id=None):
    if not check_admin():
        return redirect(url_for("main.index"))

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
        return redirect(url_for("main.admin_dashboard"))

    return render_template("admin/edit_event.html", event=event, categories=categories)


@bp.route("/admin/event/<int:id>/delete", methods=["POST"])
def delete_event(id):
    if not check_admin():
        return redirect(url_for("main.index"))

    event = Event.get_or_none(Event.id == id)
    if event:
        Registration.delete().where(Registration.event == event).execute()
        event.delete_instance()
        flash("Event deleted!")
    return redirect(url_for("main.admin_dashboard"))


@bp.route("/admin/category/new", methods=["POST"])
def add_category():
    if not check_admin():
        return redirect(url_for("main.index"))

    name = request.form["name"]
    if name:
        Category.get_or_create(name=name)
        flash("Category added!")
    return redirect(url_for("main.admin_dashboard"))
