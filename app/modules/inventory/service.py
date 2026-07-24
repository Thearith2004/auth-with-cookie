"""
Inventory service — business logic for warehouses, stock, movements, adjustments, and transfers
"""
from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.inventory.models import (
    Warehouse, Stock, StockMovement,
    StockAdjustment, StockAdjustmentItem,
    InventoryTransfer, InventoryTransferItem
)
from app.modules.inventory.enums import MovementType, TransferStatus
from app.modules.inventory.schema import (
    WarehouseCreate, WarehouseUpdate,
    StockAdjustmentCreate,
    InventoryTransferCreate, InventoryTransferStatusUpdate
)
from app.modules.product.models import ProductVariant


# ── WarehouseService ───────────────────────────────────────────────────────────

class WarehouseService:

    @staticmethod
    def create(data: WarehouseCreate, db: Session) -> Warehouse:
        if db.query(Warehouse).filter(Warehouse.code == data.code).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Warehouse code already exists")
        warehouse = Warehouse(**data.model_dump())
        db.add(warehouse)
        db.commit()
        db.refresh(warehouse)
        return warehouse

    @staticmethod
    def get_all(db: Session) -> list[Warehouse]:
        return db.query(Warehouse).all()

    @staticmethod
    def get_by_id(warehouse_id: UUID, db: Session) -> Warehouse:
        warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
        if not warehouse:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Warehouse not found")
        return warehouse

    @staticmethod
    def update(warehouse_id: UUID, data: WarehouseUpdate, db: Session) -> Warehouse:
        warehouse = WarehouseService.get_by_id(warehouse_id, db)
        if data.code is not None and data.code != warehouse.code:
            if db.query(Warehouse).filter(Warehouse.code == data.code, Warehouse.id != warehouse_id).first():
                raise HTTPException(status.HTTP_400_BAD_REQUEST, "Warehouse code already exists")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(warehouse, field, value)
        db.commit()
        db.refresh(warehouse)
        return warehouse

    @staticmethod
    def delete(warehouse_id: UUID, db: Session) -> None:
        warehouse = WarehouseService.get_by_id(warehouse_id, db)
        db.delete(warehouse)
        db.commit()


# ── StockService ───────────────────────────────────────────────────────────────

class StockService:

    @staticmethod
    def get_stocks(
        db: Session,
        warehouse_id: Optional[UUID] = None,
        variant_id: Optional[UUID] = None
    ) -> list[Stock]:
        query = db.query(Stock)
        if warehouse_id:
            query = query.filter(Stock.warehouse_id == warehouse_id)
        if variant_id:
            query = query.filter(Stock.variant_id == variant_id)
        return query.all()

    @staticmethod
    def get_or_create_stock(db: Session, warehouse_id: UUID, variant_id: UUID) -> Stock:
        stock = db.query(Stock).filter(
            Stock.warehouse_id == warehouse_id,
            Stock.variant_id == variant_id
        ).first()
        if not stock:
            stock = Stock(warehouse_id=warehouse_id, variant_id=variant_id, quantity=0)
            db.add(stock)
            db.flush()
        return stock


# ── StockMovementService ───────────────────────────────────────────────────────

class StockMovementService:

    @staticmethod
    def get_movements(
        db: Session,
        warehouse_id: Optional[UUID] = None,
        variant_id: Optional[UUID] = None
    ) -> list[StockMovement]:
        query = db.query(StockMovement)
        if warehouse_id:
            query = query.filter(StockMovement.warehouse_id == warehouse_id)
        if variant_id:
            query = query.filter(StockMovement.variant_id == variant_id)
        return query.order_by(StockMovement.created_at.desc()).all()


# ── StockAdjustmentService ─────────────────────────────────────────────────────

class StockAdjustmentService:

    @staticmethod
    def create(data: StockAdjustmentCreate, user_id: UUID, db: Session) -> StockAdjustment:
        WarehouseService.get_by_id(data.warehouse_id, db)

        adjustment = StockAdjustment(
            warehouse_id=data.warehouse_id,
            user_id=user_id,
            reason=data.reason,
            notes=data.notes
        )
        db.add(adjustment)
        db.flush()

        for item_in in data.items:
            variant = db.query(ProductVariant).filter(ProductVariant.id == item_in.variant_id).first()
            if not variant:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Product variant {item_in.variant_id} not found")

            stock = StockService.get_or_create_stock(db, data.warehouse_id, item_in.variant_id)
            old_qty = stock.quantity
            new_qty = item_in.new_quantity
            qty_diff = new_qty - old_qty

            stock.quantity = new_qty

            adj_item = StockAdjustmentItem(
                adjustment_id=adjustment.id,
                variant_id=item_in.variant_id,
                old_quantity=old_qty,
                new_quantity=new_qty
            )
            db.add(adj_item)

            movement = StockMovement(
                variant_id=item_in.variant_id,
                warehouse_id=data.warehouse_id,
                movement_type=MovementType.ADJUSTMENT,
                quantity=qty_diff,
                reference_type="ADJUSTMENT",
                reference_id=adjustment.id,
                notes=f"Reason: {data.reason}"
            )
            db.add(movement)

        db.commit()
        db.refresh(adjustment)
        return adjustment

    @staticmethod
    def get_all(db: Session) -> list[StockAdjustment]:
        return db.query(StockAdjustment).all()

    @staticmethod
    def get_by_id(adjustment_id: UUID, db: Session) -> StockAdjustment:
        adj = db.query(StockAdjustment).filter(StockAdjustment.id == adjustment_id).first()
        if not adj:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Stock adjustment not found")
        return adj


# ── InventoryTransferService ───────────────────────────────────────────────────

class InventoryTransferService:

    @staticmethod
    def create(data: InventoryTransferCreate, user_id: UUID, db: Session) -> InventoryTransfer:
        if data.from_warehouse_id == data.to_warehouse_id:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Source and destination warehouses cannot be the same")

        WarehouseService.get_by_id(data.from_warehouse_id, db)
        WarehouseService.get_by_id(data.to_warehouse_id, db)

        transfer = InventoryTransfer(
            from_warehouse_id=data.from_warehouse_id,
            to_warehouse_id=data.to_warehouse_id,
            user_id=user_id,
            status=TransferStatus.PENDING,
            notes=data.notes
        )
        db.add(transfer)
        db.flush()

        for item_in in data.items:
            variant = db.query(ProductVariant).filter(ProductVariant.id == item_in.variant_id).first()
            if not variant:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Product variant {item_in.variant_id} not found")

            transfer_item = InventoryTransferItem(
                transfer_id=transfer.id,
                variant_id=item_in.variant_id,
                quantity=item_in.quantity
            )
            db.add(transfer_item)

        db.commit()
        db.refresh(transfer)
        return transfer

    @staticmethod
    def get_all(db: Session) -> list[InventoryTransfer]:
        return db.query(InventoryTransfer).all()

    @staticmethod
    def get_by_id(transfer_id: UUID, db: Session) -> InventoryTransfer:
        transfer = db.query(InventoryTransfer).filter(InventoryTransfer.id == transfer_id).first()
        if not transfer:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Inventory transfer not found")
        return transfer

    @staticmethod
    def update_status(transfer_id: UUID, data: InventoryTransferStatusUpdate, db: Session) -> InventoryTransfer:
        transfer = InventoryTransferService.get_by_id(transfer_id, db)

        if transfer.status != TransferStatus.PENDING:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Cannot update transfer status from {transfer.status.value}"
            )

        if data.status == TransferStatus.CANCELLED:
            transfer.status = TransferStatus.CANCELLED
            db.commit()
            db.refresh(transfer)
            return transfer

        if data.status == TransferStatus.COMPLETED:
            for item in transfer.items:
                source_stock = db.query(Stock).filter(
                    Stock.warehouse_id == transfer.from_warehouse_id,
                    Stock.variant_id == item.variant_id
                ).first()

                available_qty = source_stock.quantity if source_stock else 0
                if available_qty < item.quantity:
                    raise HTTPException(
                        status.HTTP_400_BAD_REQUEST,
                        f"Insufficient stock for variant {item.variant_id} in source warehouse. Required: {item.quantity}, Available: {available_qty}"
                    )

            for item in transfer.items:
                source_stock = db.query(Stock).filter(
                    Stock.warehouse_id == transfer.from_warehouse_id,
                    Stock.variant_id == item.variant_id
                ).first()
                source_stock.quantity -= item.quantity

                dest_stock = StockService.get_or_create_stock(db, transfer.to_warehouse_id, item.variant_id)
                dest_stock.quantity += item.quantity

                mv_out = StockMovement(
                    variant_id=item.variant_id,
                    warehouse_id=transfer.from_warehouse_id,
                    movement_type=MovementType.TRANSFER_OUT,
                    quantity=-item.quantity,
                    reference_type="TRANSFER",
                    reference_id=transfer.id,
                    notes=f"Transfer to warehouse {transfer.to_warehouse_id}"
                )
                mv_in = StockMovement(
                    variant_id=item.variant_id,
                    warehouse_id=transfer.to_warehouse_id,
                    movement_type=MovementType.TRANSFER_IN,
                    quantity=item.quantity,
                    reference_type="TRANSFER",
                    reference_id=transfer.id,
                    notes=f"Transfer from warehouse {transfer.from_warehouse_id}"
                )
                db.add(mv_out)
                db.add(mv_in)

            transfer.status = TransferStatus.COMPLETED
            db.commit()
            db.refresh(transfer)
            return transfer

        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid status transition")
