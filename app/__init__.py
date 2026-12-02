import os
from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev-change-this-before-production',
        DATABASE=os.path.join(app.instance_path, 'sellpilot.db'),
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    from . import database
    database.init_app(app)
    with app.app_context():
        database.initialize()

    from .routes import bp
    app.register_blueprint(bp)
    return app
