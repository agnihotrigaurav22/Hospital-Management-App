"""
Database migration script to add age and gender columns to User table
Run this script to update your existing database
"""
from app import create_app, db
from sqlalchemy import text

def migrate():
    app = create_app()
    with app.app_context():
        try:
            # Add age column
            with db.engine.connect() as conn:
                conn.execute(text('ALTER TABLE user ADD COLUMN age INTEGER'))
                conn.commit()
            print("✓ Added 'age' column to user table")
        except Exception as e:
            print(f"Age column might already exist or error: {e}")
        
        try:
            # Add gender column
            with db.engine.connect() as conn:
                conn.execute(text('ALTER TABLE user ADD COLUMN gender VARCHAR(10)'))
                conn.commit()
            print("✓ Added 'gender' column to user table")
        except Exception as e:
            print(f"Gender column might already exist or error: {e}")
        
        print("\n✓ Migration completed successfully!")
        print("You can now use age and gender fields in patient profiles.")

if __name__ == '__main__':
    migrate()
