"""
Database seeder entry point
"""
from app.seeders import DatabaseSeeder

if __name__ == "__main__":
    DatabaseSeeder.run_all()
