from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

Base = declarative_base()

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all database tables"""
    # Import all models so SQLAlchemy registers them before create_all
    from app.modules.auth.models import User, Permission, RolePermission  # noqa: F401
    from app.modules.category.model import Category  # noqa: F401
    from app.modules.product.models import Brand, Product, ProductVariant, ProductImage  # noqa: F401
    from app.modules.inventory.models import (  # noqa: F401
        Warehouse, Stock, StockMovement, StockAdjustment, StockAdjustmentItem, InventoryTransfer, InventoryTransferItem
    )
    from app.modules.supplier.models import Supplier, SupplierContact  # noqa: F401
    from app.modules.customer.models import CustomerGroup, Customer  # noqa: F401
    from app.modules.employee.models import Employee, EmployeeShift, Attendance  # noqa: F401
    from app.modules.purchase.models import (  # noqa: F401
        PurchaseOrder, PurchaseOrderItem, GoodsReceipt, GoodsReceiptItem
    )
    from app.modules.sale.models import (  # noqa: F401
        PaymentMethod, Sale, SaleItem, Payment, Receipt
    )
    from app.modules.returns.models import (  # noqa: F401
        SaleReturn, SaleReturnItem, PurchaseReturn, PurchaseReturnItem
    )
    Base.metadata.create_all(bind=engine)
