"""
Customer Groups & Customers Seeder
"""
from decimal import Decimal
from sqlalchemy.orm import Session
from app.modules.customer.models import CustomerGroup, Customer


class CustomerSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Customer Groups & Customers...")

        # 1. Customer Groups
        groups_data = [
            {"code": "RETAIL", "name": "Retail Customer", "discount_percentage": Decimal("0.00"), "description": "Standard retail customers"},
            {"code": "WHOLESALE", "name": "Wholesale Customer", "discount_percentage": Decimal("10.00"), "description": "Bulk buyers / Distributors"},
            {"code": "VIP", "name": "VIP Customer", "discount_percentage": Decimal("15.00"), "description": "Loyalty program VIP members"},
        ]

        created_groups = {}
        for g_data in groups_data:
            cg = db.query(CustomerGroup).filter(CustomerGroup.code == g_data["code"]).first()
            if not cg:
                cg = CustomerGroup(**g_data)
                db.add(cg)
                db.commit()
                db.refresh(cg)
            created_groups[cg.code] = cg

        # 2. Customers
        vip_group = created_groups.get("VIP")

        customers_data = [
            {
                "code": "CUST-0001",
                "customer_group_id": vip_group.id if vip_group else None,
                "first_name": "Sok",
                "last_name": "Dara",
                "email": "sokdara@gmail.com",
                "phone": "+85512345678",
                "address": "Phnom Penh, Cambodia",
                "loyalty_points": 150
            },
            {
                "code": "CUST-0002",
                "customer_group_id": created_groups.get("WHOLESALE").id if created_groups.get("WHOLESALE") else None,
                "first_name": "Chan",
                "last_name": "Bopha",
                "email": "chanbopha@gmail.com",
                "phone": "+85598765432",
                "address": "Siem Reap, Cambodia",
                "loyalty_points": 50
            }
        ]

        for c_data in customers_data:
            customer = db.query(Customer).filter(Customer.code == c_data["code"]).first()
            if not customer:
                customer = Customer(**c_data)
                db.add(customer)

        db.commit()
        print("    ✓ Customer Groups & Customers seeded successfully")
