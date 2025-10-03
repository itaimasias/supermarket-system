from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .db import SessionLocal, init_db
from .queries import count_unique_customers, loyal_customers, top_products_with_ties

app = FastAPI(title="analytics-api")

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

@app.get("/metrics/unique-customers")
def unique_customers(db: Session = Depends(get_db)):
    return {"unique_customers": count_unique_customers(db)}

@app.get("/metrics/loyal-customers")
def loyal(min_purchases: int = 3, db: Session = Depends(get_db)):
    return loyal_customers(db, min_purchases)

@app.get("/metrics/top-products")
def top_products(top: int = 3, include_ties: bool = True, db: Session = Depends(get_db)):
    return top_products_with_ties(db, top)
