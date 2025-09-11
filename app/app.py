import os
from flask import Flask
from .db import init_db
from .routes.ui import ui_bp
from .routes.api import api_bp
from flask_wtf.csrf import CSRFProtect, generate_csrf

csrf = CSRFProtect()

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or "dev-change-me"
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.environ.get('SQLITE', os.path.join(os.getcwd(), 'data', 'ansiaudit.db'))}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    csrf.init_app(app)
    init_db(app)

    # Jinja filter used by ports table
    import json as _json
    app.jinja_env.filters['fromjson'] = lambda s: _json.loads(s or '[]')

    @app.context_processor
    def inject_csrf_token():
        return dict(csrf_token=generate_csrf)

    app.register_blueprint(ui_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    # Start server
    bind = os.environ.get("BIND", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    app.run(host=bind, port=port)
    return app
