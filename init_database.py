import os
import sys
from datetime import datetime

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User

def init_db():
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if admin user already exists
        admin = User.query.filter_by(email='admin@elidz.co.za').first()
        if not admin:
            admin = User(
                email='admin@elidz.co.za',
                name='Admin',
                surname='User',
                role='admin',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✓ Admin user created: admin@elidz.co.za / admin123")
        else:
            print("✓ Admin user already exists")
        
        print("✓ Database initialized successfully!")
        print(f"✓ Database file: {app.config['SQLALCHEMY_DATABASE_URI']}")

if __name__ == '__main__':
    print("Initializing ELIDZ Skills Portal Database...")
    init_db()