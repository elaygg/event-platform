from flask import Flask

from .config import Config
from .models import db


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

    from .routes import bp

    app.register_blueprint(bp)

    return app
