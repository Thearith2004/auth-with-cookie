"""
Database seeder to create initial data
"""
from sqlalchemy.orm import Session
from app.database import SessionLocal, create_tables
from app.models.user import User
from app.core.security import get_password_hash


def seed_admin_user():
    """Create admin user with default credentials"""
    db: Session = SessionLocal()
    
    try:
        # Create tables first
        create_tables()
        
        # Check if admin already exists
        admin = db.query(User).filter(User.email == "admin@gmail.com").first()
        
        if admin:
            print("✓ Admin user already exists")
            return
        
        # Create admin user
        hashed_password = get_password_hash("Password123!")
        admin_user = User(
            email="admin@gmail.com",
            hashed_password=hashed_password,
            full_name="Administrator",
            is_active=True,
            is_admin=True
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print(f"✓ Admin user created successfully!")
        print(f"  Email: {admin_user.email}")
        print(f"  ID: {admin_user.id}")
        print(f"  Role: Admin")
        
    except Exception as e:
        print(f"✗ Error creating admin user: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("🌱 Starting database seeding...\n")
    seed_admin_user()
    print("\n✓ Seeding completed!")
