from app import create_app, db
from app.models import User

app = create_app()

def init_db():
    with app.app_context():
        db.create_all()
        
        # Check if admin exists
        if not User.query.filter_by(role='admin').first():
            admin = User(username='admin', email='admin@hospital.com', role='admin', name='Super Admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Database initialized and Admin user created.")
        else:
            print("Database already initialized.")

if __name__ == '__main__':
    init_db()
