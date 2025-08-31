from flask import Flask
from config import config
from app.extensions import db, migrate

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Inicializar extensões
    from app.extensions import init_extensions
    init_extensions(app)

    # Registrar blueprints
    from app.blueprints.main import main_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    # Importar modelos (Importante para migrations)
    from app import models

    @app.context_processor
    def utility_processor():
        def format_datetime(value, format='%d/%m/%Y %H:%M'):
            if value is None:
                return ""
            return value.strftime(format)
        return dict(format_datetime=format_datetime)

    @app.template_filter('timeago')
    def timeago_filter(datetime_obj):
        from datetime import datetime, timedelta
        now = datetime.now()
        diff = now - datetime_obj

        if diff.days > 0:
            return f"há {diff.days} dias"
        elif diff.seconds > 3600:
            return f"há {diff.seconds // 3600} horas"
        else:
            return f"há {diff.seconds // 60} minutos"

    return app

