from flask import Flask
import config
from auth import auth_bp
from roster_engine import roster_bp
from routes_actions import actions_bp

def create_app():
    app = Flask(__name__)
    app.secret_key = config.SECRET_KEY
    
    # Blueprints Register करना
    app.register_blueprint(auth_bp)
    app.register_blueprint(roster_bp)
    app.register_blueprint(actions_bp)
    
    return app
