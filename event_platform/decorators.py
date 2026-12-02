from functools import wraps

from flask import flash, redirect, session, url_for

from .models import User


def login_required(view):
    """Redirect anonymous visitors to the login page."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    """Allow only logged-in users with is_admin=True."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user = User.get_or_none(User.id == session.get("user_id"))
        if user is None or not user.is_admin:
            flash("Access denied. Admins only.", "error")
            return redirect(url_for("events.index"))
        return view(*args, **kwargs)

    return wrapped_view
