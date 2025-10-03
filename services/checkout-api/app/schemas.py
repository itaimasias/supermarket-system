from pydantic import BaseModel, Field, UUID4
from typing import List, Optional

class PurchaseRequest(BaseModel):
    supermarket_id: int = Field(ge=1, le=3)
    user_id: Optional[UUID4] = None
    items: List[str]

class PurchaseResponse(BaseModel):
    purchase_id: int
    user_id: UUID4
    timestamp: str
    total_amount: float
