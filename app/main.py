"""
FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import create_tables
from app.modules.auth.router import router as auth_router
from app.modules.category.router import router as category_router
from app.modules.product.router import router as product_router
from app.modules.inventory.router import router as inventory_router
from app.modules.supplier.router import router as supplier_router
from app.modules.customer.router import router as customer_router
from app.modules.employee.router import router as employee_router
from app.modules.purchase.router import router as purchase_router
from app.modules.sale.router import router as sale_router
from app.modules.returns.router import router as returns_router

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    debug=settings.debug
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    """Initialize application"""
    create_tables()


app.include_router(auth_router)
app.include_router(category_router)
app.include_router(product_router)
app.include_router(inventory_router)
app.include_router(supplier_router)
app.include_router(customer_router)
app.include_router(employee_router)
app.include_router(purchase_router)
app.include_router(sale_router)
app.include_router(returns_router)


@app.get("/", tags=["root"])
def read_root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "docs": "/docs"
    }


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)