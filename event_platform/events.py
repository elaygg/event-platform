from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from .models import Event, Registration, User

bp = Blueprint("events", __name__)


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
        return redirect(url_for("auth.login"))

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

    return redirect(url_for("events.event_detail", id=id))


@bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.get_by_id(session["user_id"])

    registrations = Registration.select().where(Registration.user == user)

    return render_template("dashboard.html", user=user, registrations=registrations)


@bp.route("/cancel_registration/<int:reg_id>", methods=["POST"])
def cancel_registration(reg_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    reg = Registration.get_or_none(Registration.id == reg_id)
    if reg and reg.user.id == session["user_id"]:
        reg.delete_instance()
        flash("Registration cancelled.")

    return redirect(url_for("events.dashboard"))
