# Customer Data Pipeline

A simple data pipeline that pulls customer data from a Flask API and stores it in PostgreSQL.

## Services

- Flask mock server (port 5000) - serves customer data from JSON
- FastAPI pipeline (port 8000) - ingests data into postgres  
- PostgreSQL database (port 5433)

## Setup

Make sure Docker is installed and running.

Start everything:
```bash
docker-compose up -d
```

Wait about 30 seconds for services to be ready.

## Testing

Check if services are running:
```bash
curl http://localhost:5000/api/health
curl http://localhost:8000/api/health
```

Ingest the data:
```bash
curl -X POST http://localhost:8000/api/ingest
```

Get customers from database:
```bash
curl "http://localhost:8000/api/customers?page=1&limit=5"
curl http://localhost:8000/api/customers/CUST001
```

## Project Structure

data-pipeline/
├── docker-compose.yml
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── database.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── Dockerfile
    └── requirements.txt


## Stopping

docker-compose down
