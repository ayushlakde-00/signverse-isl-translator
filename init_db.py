from backend.app import create_app
from backend.app.extensions import db

# Import all models so SQLAlchemy knows about them
import backend.app.models

app = create_app()

with app.app_context():
    db.create_all()
    print("✅ Database tables created successfully!")