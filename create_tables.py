import sys
sys.path.insert(0, '/app')

from app.main import create_app
from app.models import db

app = create_app()

with app.app_context():
    print("Création des tables..")
    db.create_all()
    print("Tables créées")
    
    #verify
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"Tables créées : {tables}")

