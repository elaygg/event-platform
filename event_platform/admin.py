from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from .decorators import admin_required
from .models import Category, Event, Registration

bp = Blueprint("admin", __name__)


@bp.route("/admin")
@admin_required
def admin_dashboard():
    events = Event.select().order_by(Event.date_time.desc())
    categories = Category.select()
    return render_template(
        "admin/admin_dashboard.html", events=events, categories=categories
    )


@bp.route("/admin/event/new", methods=["GET", "POST"])
@bp.route("/admin/event/<int:id>/edit", methods=["GET", "POST"])
@admin_required
def edit_event(id=None):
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
            flash("Event updated successfully!", "success")
        else:
            Event.create(
                title=title,
                description=description,
                date_time=date_time_obj,
                location=location,
                category=category_id,
                organizer=session["user_id"],
            )
            flash("New event created!", "success")
        return redirect(url_for("admin.admin_dashboard"))

    return render_template("admin/edit_event.html", event=event, categories=categories)


@bp.route("/admin/event/<int:id>/delete", methods=["POST"])
@admin_required
def delete_event(id):
    event = Event.get_or_none(Event.id == id)
    if event:
        Registration.delete().where(Registration.event == event).execute()
        event.delete_instance()
        flash("Event deleted!", "success")
    return redirect(url_for("admin.admin_dashboard"))


@bp.route("/admin/category/new", methods=["POST"])
@admin_required
def add_category():
    name = request.form["name"]
    if name:
        Category.get_or_create(name=name)
        flash("Category added!", "success")
    return redirect(url_for("admin.admin_dashboard"))
