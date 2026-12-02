import datetime

import click
from flask import current_app
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash

from .models import Category, Event, Registration, User, db

DEFAULT_CATEGORIES = ["Education", "Workshop", "Meetup", "Sport"]


@click.command("init-db")
@click.option("--demo", is_flag=True, help="Also create a sample event.")
@with_appcontext
def init_db_command(demo):
    """Create the tables, the admin account and the default categories."""
    config = current_app.config
    if not config["ADMIN_PASSWORD"]:
        raise click.ClickException(
            "ADMIN_PASSWORD is not set. Add it to your .env file."
        )

    # connection_context() opens the connection and closes it when the block ends
    with db.connection_context():
        db.create_tables([User, Category, Event, Registration])

        for name in DEFAULT_CATEGORIES:
            Category.get_or_create(name=name)

        # get_or_create makes the command safe to run again: it never duplicates the admin
        admin, created = User.get_or_create(
            username=config["ADMIN_USERNAME"],
            defaults={
                "email": config["ADMIN_EMAIL"],
                "password_hash": generate_password_hash(config["ADMIN_PASSWORD"]),
                "is_admin": True,
            },
        )
        if created:
            click.echo(f"Admin account created: {admin.username}")
        else:
            click.echo(f"Admin account already exists: {admin.username}")

        if demo and not Event.select().exists():
            Event.create(
                title="Flask Bootcamp",
                description="Learn Flask in 3 days!",
                date_time=datetime.datetime.now() + datetime.timedelta(days=14),
                location="Online",
                category=Category.get(Category.name == "Education"),
                organizer=admin,
                max_participants=50,
            )
            click.echo("Sample event created.")

    click.echo("Database is ready.")
