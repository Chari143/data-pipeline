import httpx
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from models.customer import Customer

MOCK_SERVER_URL = "http://mock-server:5000"


def fetch_all_customers():
    all_data = []
    page = 1
    
    while True:
        resp = httpx.get(f"{MOCK_SERVER_URL}/api/customers?page={page}&limit=50", timeout=30)
        resp.raise_for_status()
        
        result = resp.json()
        customers = result.get('data', [])
        
        if not customers:
            break
            
        all_data.extend(customers)
        
        if len(all_data) >= result.get('total', 0):
            break
            
        page += 1
    
    return all_data


def parse_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, '%Y-%m-%d').date()
    except:
        return None


def parse_datetime(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace('Z', '+00:00'))
    except:
        return None


def upsert_customers(db: Session, customers: list):
    count = 0
    
    for c in customers:
        data = {
            'customer_id': c['customer_id'],
            'first_name': c['first_name'],
            'last_name': c['last_name'],
            'email': c['email'],
            'phone': c.get('phone'),
            'address': c.get('address'),
            'date_of_birth': parse_date(c.get('date_of_birth')),
            'account_balance': c.get('account_balance'),
            'created_at': parse_datetime(c.get('created_at'))
        }
        
        stmt = insert(Customer).values(**data)
        stmt = stmt.on_conflict_do_update(
            index_elements=['customer_id'],
            set_={
                'first_name': stmt.excluded.first_name,
                'last_name': stmt.excluded.last_name,
                'email': stmt.excluded.email,
                'phone': stmt.excluded.phone,
                'address': stmt.excluded.address,
                'date_of_birth': stmt.excluded.date_of_birth,
                'account_balance': stmt.excluded.account_balance,
                'created_at': stmt.excluded.created_at
            }
        )
        db.execute(stmt)
        count += 1
    
    db.commit()
    return count


def run_ingestion(db: Session):
    customers = fetch_all_customers()
    count = upsert_customers(db, customers)
    return {'status': 'success', 'records_processed': count}
