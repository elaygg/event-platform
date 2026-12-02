from flask import Flask, session

from .config import Config
from .models import User, db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    # Refuse to start without a secret key: failing fast with a clear message
    # is better than running with a key that is public on GitHub.
    if not app.config["SECRET_KEY"]:
        raise RuntimeError(
            "SECRET_KEY is not set. Copy .env.example to .env and fill it in."
        )

    db.init(app.config["DATABASE_PATH"])

    @app.before_request
    def open_db_connection():
        db.connect(reuse_if_open=True)

    @app.teardown_request
    def close_db_connection(exception):
        if not db.is_closed():
            db.close()

    @app.context_processor
    def inject_user():
        # Makes `current_user` available in every template
        user = None
        if "user_id" in session:
            user = User.get_or_none(User.id == session["user_id"])
        return dict(current_user=user)

    from . import admin, auth, cli, events

    app.register_blueprint(auth.bp)
    app.register_blueprint(events.bp)
    app.register_blueprint(admin.bp)

    app.cli.add_command(cli.init_db_command)

    return app
