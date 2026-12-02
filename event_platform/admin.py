from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from .models import Category, Event, Registration, User

bp = Blueprint("admin", __name__)


def check_admin():
    if "user_id" not in session:
        return False
    user = User.get_or_none(User.id == session["user_id"])
    return user and user.is_admin


@bp.route("/admin")
def admin_dashboard():
    if not check_admin():
        flash("Acess denied. Admins only.")
        return redirect(url_for("events.index"))

    events = Event.select().order_by(Event.date_time.desc())
    categories = Category.select()
    return render_template(
        "admin/admin_dashboard.html", events=events, categories=categories
    )


@bp.route("/admin/event/new", methods=["GET", "POST"])
@bp.route("/admin/event/<int:id>/edit", methods=["GET", "POST"])
def edit_event(id=None):
    if not check_admin():
        return redirect(url_for("events.index"))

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
        return redirect(url_for("admin.admin_dashboard"))

    return render_template("admin/edit_event.html", event=event, categories=categories)


@bp.route("/admin/event/<int:id>/delete", methods=["POST"])
def delete_event(id):
    if not check_admin():
        return redirect(url_for("events.index"))

    event = Event.get_or_none(Event.id == id)
    if event:
        Registration.delete().where(Registration.event == event).execute()
        event.delete_instance()
        flash("Event deleted!")
    return redirect(url_for("admin.admin_dashboard"))


@bp.route("/admin/category/new", methods=["POST"])
def add_category():
    if not check_admin():
        return redirect(url_for("events.index"))

    name = request.form["name"]
    if name:
        Category.get_or_create(name=name)
        flash("Category added!")
    return redirect(url_for("admin.admin_dashboard"))
