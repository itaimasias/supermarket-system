from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from .db import SessionLocal, init_db
from . import repository
from .schemas import PurchaseRequest, PurchaseResponse
from shared.models import Product

app = FastAPI(title="checkout-api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/products")
def list_products(db: Session = Depends(get_db)):
    rows = db.execute(select(Product)).scalars().all()
    return [{"id": p.id, "name": p.name, "unit_price": float(p.unit_price)} for p in rows]

@app.post("/purchase", response_model=PurchaseResponse)
def make_purchase(req: PurchaseRequest, db: Session = Depends(get_db)):
    try:
        customer = repository.get_or_create_customer(db, req.user_id)
        purchase = repository.create_purchase(db, req.supermarket_id, customer, req.items)
        db.commit()
        return PurchaseResponse(
            purchase_id=purchase.id,
            user_id=customer.id,
            timestamp=purchase.timestamp.isoformat(),
            total_amount=float(purchase.total_amount),
        )
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
