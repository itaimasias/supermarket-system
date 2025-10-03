import re
import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session
from dateutil import parser as dateparser
from shared.models import Base, Customer, Product, Purchase, PurchaseItem
from db import engine, SessionLocal, init_db

def split_items(s: str):
    if pd.isna(s) or not str(s).strip():
        return []
    raw = str(s)
    if "," in raw and ";" in raw:
        parts = raw.split(",") if raw.count(",") >= raw.count(";") else raw.split(";")
    elif "," in raw:
        parts = raw.split(",")
    elif ";" in raw:
        parts = raw.split(";")
    else:
        parts = raw.split()
    return [p.strip() for p in parts if p.strip()]

def parse_supermarket_id(value) -> int:
    """Accept '1', 1, 'SMKT003', 'SMKT-2' → return int in [1..3]"""
    s = str(value).strip()
    m = re.search(r"(\d+)", s)
    if not m:
        raise ValueError(f"Invalid supermarket_id: {value}")
    num = int(m.group(1))
    if num < 1 or num > 3:
        raise ValueError(f"supermarket_id out of range (1..3): {value}")
    return num

def upsert_products(db: Session, df_products: pd.DataFrame):
    for _, r in df_products.iterrows():
        name = str(r["product_name"]).strip()
        price = float(r["unit_price"])
        existing = db.execute(select(Product).where(Product.name == name)).scalar_one_or_none()
        if existing:
            existing.unit_price = price
        else:
            db.add(Product(name=name, unit_price=price))

def ensure_customer(db: Session, user_id):
    if pd.isna(user_id) or str(user_id).strip() == "":
        c = Customer(); db.add(c); db.flush(); return c
    else:
        from uuid import UUID
        try:
            uid = UUID(str(user_id))
        except Exception:
            c = Customer(); db.add(c); db.flush(); return c
        existing = db.get(Customer, uid)
        if existing:
            return existing
        c = Customer(id=uid); db.add(c); db.flush(); return c

def seed_purchases(db: Session, df_purchases: pd.DataFrame):
    prows = db.execute(select(Product)).scalars().all()
    products = {p.name: p for p in prows}
    for _, r in df_purchases.iterrows():
        supermarket_id = parse_supermarket_id(r["supermarket_id"])
        timestamp = dateparser.parse(str(r["timestamp"]))
        customer = ensure_customer(db, r["user_id"])
        items = split_items(r["items_list"])
        purchase = Purchase(
            supermarket_id=supermarket_id,
            timestamp=timestamp,
            user_id=customer.id,
            total_amount=0
        )
        db.add(purchase); db.flush()
        total = 0.0
        seen = set()
        for name in items:
            if name in seen:  # one unit per product per purchase
                continue
            seen.add(name)
            prod = products.get(name)
            if not prod:
                continue  # silently skip unknown product in seed
            db.add(PurchaseItem(
                purchase_id=purchase.id,
                product_id=prod.id,
                quantity=1,
                unit_price_snapshot=prod.unit_price
            ))
            total += float(prod.unit_price)
        purchase.total_amount = total

def main():
    init_db()
    df_products = pd.read_csv("/data/products_list.csv")
    df_purchases = pd.read_csv("/data/purchases.csv")
    with SessionLocal() as db:
        upsert_products(db, df_products)
        db.commit()
        seed_purchases(db, df_purchases)
        db.commit()

if __name__ == "__main__":
    main()
