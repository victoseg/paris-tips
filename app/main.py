from flask import Flask, jsonify, render_template
import sys
sys.path.append('/app')
from config import Config
from app.models import db
from app.routes.users import users_bp
from app.routes.places import places_bp
from app.routes.auth import auth_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # initialize database
    db.init_app(app)
    
    # create tables with logs
    with app.app_context():
        try:
            print("Creating tables...")
            db.create_all()
            
            # check that tables exist
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"Existing tables: {tables}")
            
            if not tables:
                print("WARNING: No tables created!")
        except Exception as e:
            print(f"Error creating tables: {e}")
    
    # register blueprints
    app.register_blueprint(users_bp)
    app.register_blueprint(places_bp)
    app.register_blueprint(auth_bp)
    
    # main route (page with map)
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/reset-password')
    def reset_password_page():
        return render_template('reset-password.html')
    
    # api root route
    @app.route('/api')
    def api_root():
        return jsonify({
            'message': 'Paris Tips API',
            'endpoints': {
                'auth': {
                    'register': 'POST /api/auth/register',
                    'login': 'POST /api/auth/login',
                    'profile': 'GET /api/auth/me',
                    'forgot_password': 'POST /api/auth/forgot-password',
                    'reset_password': 'POST /api/auth/reset-password'
                },
                'users': {
                    'list': 'GET /api/users',
                    'create': 'POST /api/users',
                    'get': 'GET /api/users/<id>'
                },
                'places': {
                    'list': 'GET /api/places',
                    'create': 'POST /api/places',
                    'get': 'GET /api/places/<id>',
                    'update': 'PUT /api/places/<id>',
                    'delete': 'DELETE /api/places/<id>',
                    'stats': 'GET /api/places/stats'
                }
            }
        })
    
    # serve uploaded files
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        from flask import send_from_directory
        import os
        upload_folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
        return send_from_directory(upload_folder, filename)
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("Paris Tips API started on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)