from pydantic import BaseModel

class UniqueCustomersOut(BaseModel):
    unique_customers: int
