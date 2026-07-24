"""
Supplier & Contact Seeder
"""
from sqlalchemy.orm import Session
from app.modules.supplier.models import Supplier, SupplierContact


class SupplierSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Suppliers & Contacts...")

        suppliers_data = [
            {
                "code": "SUP-001",
                "name": "Tech World Distribution",
                "email": "contact@techworld.com",
                "phone": "+1-800-555-0199",
                "address": "100 Tech Blvd, San Jose, CA",
                "tax_id": "TAX-998877",
                "contacts": [
                    {"name": "Alice Smith", "email": "alice@techworld.com", "phone": "+1-555-0101", "position": "Account Manager", "is_primary": True},
                    {"name": "Bob Jones", "email": "bob@techworld.com", "phone": "+1-555-0102", "position": "Sales Rep", "is_primary": False},
                ]
            },
            {
                "code": "SUP-002",
                "name": "Global Apparel Ltd",
                "email": "sales@globalapparel.com",
                "phone": "+1-800-555-0288",
                "address": "250 Fashion Ave, New York, NY",
                "tax_id": "TAX-445566",
                "contacts": [
                    {"name": "Carla Diaz", "email": "carla@globalapparel.com", "phone": "+1-555-0201", "position": "Lead Coordinator", "is_primary": True},
                ]
            }
        ]

        for s_data in suppliers_data:
            contacts_data = s_data.pop("contacts")
            supplier = db.query(Supplier).filter(Supplier.code == s_data["code"]).first()
            if not supplier:
                supplier = Supplier(**s_data)
                db.add(supplier)
                db.commit()
                db.refresh(supplier)

                for c_data in contacts_data:
                    contact = SupplierContact(supplier_id=supplier.id, **c_data)
                    db.add(contact)

        db.commit()
        print("    ✓ Suppliers & Contacts seeded successfully")
