from typing import List, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import select
from .models import Customer, Product, Purchase, PurchaseItem

def get_or_create_customer(db: Session, existing_id: Optional[UUID]) -> Customer:
    if existing_id:
        cust = db.get(Customer, existing_id)
        if cust:
            return cust
    cust = Customer()
    db.add(cust)
    db.flush()
    return cust

def fetch_products_by_names(db: Session, names: List[str]):
    stmt = select(Product).where(Product.name.in_(names))
    return {p.name: p for p in db.execute(stmt).scalars().all()}

def create_purchase(db: Session, supermarket_id: int, customer: Customer, items: List[str]) -> Purchase:
    names = list(dict.fromkeys([i.strip() for i in items if i.strip()]))
    if not names:
        raise ValueError("Empty items list")
    products = fetch_products_by_names(db, names)
    missing = [n for n in names if n not in products]
    if missing:
        raise ValueError(f"Unknown products: {missing}")
    now = datetime.utcnow()
    purchase = Purchase(supermarket_id=supermarket_id, timestamp=now, user_id=customer.id, total_amount=0)
    db.add(purchase)
    db.flush()
    total = 0.0
    for n in names:
        p = products[n]
        item = PurchaseItem(purchase_id=purchase.id, product_id=p.id, quantity=1, unit_price_snapshot=p.unit_price)
        db.add(item)
        total += float(p.unit_price)
    purchase.total_amount = total
    db.flush()
    return purchase
