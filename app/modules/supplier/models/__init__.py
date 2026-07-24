"""
Supplier models package exports
"""
from app.modules.supplier.models.supplier import Supplier
from app.modules.supplier.models.supplier_contact import SupplierContact

__all__ = ["Supplier", "SupplierContact"]
