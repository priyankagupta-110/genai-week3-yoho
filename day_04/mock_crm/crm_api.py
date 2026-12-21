from fastapi import FastAPI, HTTPException

app = FastAPI(title="Mock CRM API")

CUSTOMERS = {
    1: {"id": 1, "name": "Aarav Sharma", "plan": "Enterprise", "email": "aarav.sharma@example.com", "city": "Bengaluru"},
    2: {"id": 2, "name": "Priya Patel", "plan": "Pro", "email": "priya.patel@example.com", "city": "Mumbai"},
    3: {"id": 3, "name": "Rohan Verma", "plan": "Starter", "email": "rohan.verma@example.com", "city": "Delhi"},
    4: {"id": 4, "name": "Ananya Nair", "plan": "Pro", "email": "ananya.nair@example.com", "city": "Hyderabad"},
    5: {"id": 5, "name": "Vikram Rao", "plan": "Enterprise", "email": "vikram.rao@example.com", "city": "Chennai"},
}

@app.get("/customers/{customer_id}")
def get_customer(customer_id: int):
    customer = CUSTOMERS.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")
    return customer
