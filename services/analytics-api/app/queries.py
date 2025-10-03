from sqlalchemy.orm import Session
from sqlalchemy import select, func, text
from shared.models import Purchase, PurchaseItem, Product

def count_unique_customers(db: Session) -> int:
    stmt = select(func.count(func.distinct(Purchase.user_id)))
    return db.execute(stmt).scalar() or 0

def loyal_customers(db: Session, min_purchases: int = 3):
    stmt = (
        select(Purchase.user_id, func.count(Purchase.id).label("purchases_count"))
        .group_by(Purchase.user_id)
        .having(func.count(Purchase.id) >= min_purchases)
        .order_by(text("purchases_count DESC"))
    )
    rows = db.execute(stmt).all()
    return [{"user_id": str(u), "purchases_count": int(c)} for (u, c) in rows]

def top_products_with_ties(db: Session, top: int = 3):
    counts_stmt = select(PurchaseItem.product_id, func.count(PurchaseItem.id).label("c")).group_by(PurchaseItem.product_id)
    counts = db.execute(counts_stmt).all()
    if not counts:
        return []
    counts_sorted = sorted(counts, key=lambda x: (-x[1], x[0]))
    idx = min(top-1, len(counts_sorted)-1)
    threshold = counts_sorted[idx][1]
    prod_ids = [pid for (pid, c) in counts_sorted if c >= threshold]
    names_stmt = select(Product.id, Product.name).where(Product.id.in_(prod_ids))
    name_map = {pid: name for pid, name in db.execute(names_stmt).all()}
    result = [{"product_name": name_map[pid], "count": int(c)} for (pid, c) in counts_sorted if (pid in name_map and c >= threshold)]
    return result
