from flask import Flask
from dotenv import load_dotenv
import os
from models.db import db
from supabase import create_client
from flask_migrate import Migrate

def create_app():
    app = Flask(__name__)
    
    # Load environment variables
    load_dotenv()
    
    # Configure the app
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev')
    
    # Supabase configuration
    app.config['SUPABASE_URL'] = os.getenv('SUPABASE_URL')
    app.config['SUPABASE_KEY'] = os.getenv('SUPABASE_KEY')
    
    # SQLAlchemy configuration using Supabase PostgreSQL connection
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize database
    db.init_app(app)
    
    # Initialize Flask-Migrate
    migrate = Migrate(app, db)
    
    # Initialize Supabase client
    supabase = create_client(
        app.config['SUPABASE_URL'],
        app.config['SUPABASE_KEY']
    )
    app.supabase = supabase
    
    # Register blueprints
    from blueprints.stores import stores_bp
    from blueprints.groceries import groceries_bp
    # from blueprints.flyers import flyers_bp
    # from blueprints.comparisons import comparisons_bp
    
    app.register_blueprint(stores_bp)
    app.register_blueprint(groceries_bp, url_prefix='/groceries')
    # app.register_blueprint(flyers_bp)
    # app.register_blueprint(comparisons_bp)
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True) 