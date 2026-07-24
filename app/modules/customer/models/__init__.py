"""
Customer models package exports
"""
from app.modules.customer.models.customer_group import CustomerGroup
from app.modules.customer.models.customer import Customer

__all__ = [
    "CustomerGroup",
    "Customer",
]
