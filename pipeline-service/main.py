
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import engine, get_db, Base
from models.customer import Customer
from services.ingestion import run_ingestion

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Pipeline Service")


@app.get("/api/health")
def health():
    return {"status": "healthy", "service": "pipeline-service"}


@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    try:
        result = run_ingestion(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    page = max(1, page)
    limit = max(1, min(100, limit))
    
    total = db.query(Customer).count()
    offset = (page - 1) * limit
    rows = db.query(Customer).offset(offset).limit(limit).all()
    
    data = []   
    for row in rows:
        data.append({
            'customer_id': row.customer_id,
            'first_name': row.first_name,
            'last_name': row.last_name,
            'email': row.email,
            'phone': row.phone,
            'address': row.address,
            'date_of_birth': str(row.date_of_birth) if row.date_of_birth else None,
            'account_balance': float(row.account_balance) if row.account_balance else None,
            'created_at': row.created_at.isoformat() if row.created_at else None
        })
    
    return {'data': data, 'total': total, 'page': page, 'limit': limit}


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    row = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    
    if not row:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return {
        'customer_id': row.customer_id,
        'first_name': row.first_name,
        'last_name': row.last_name,
        'email': row.email,
        'phone': row.phone,
        'address': row.address,
        'date_of_birth': str(row.date_of_birth) if row.date_of_birth else None,
        'account_balance': float(row.account_balance) if row.account_balance else None,
        'created_at': row.created_at.isoformat() if row.created_at else None
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
