# 🏥 Pharmacy Chain Operations Platform

A minimal full-stack prototype demonstrating core pharmacy workflows:
JWT authentication, inventory management, billing with stock deduction, and
an AI-assisted reorder/chatbot feature.

---

## Tech Stack

| Layer      | Technology                        |
|------------|-----------------------------------|
| Backend    | Python 3.9+ · Flask 3.x           |
| Database   | SQLite (via built-in `sqlite3`)   |
| Auth       | JWT (`PyJWT`) · bcrypt (`Werkzeug`)|
| AI Feature | Rule-based NLP (no external API)  |

---

## Project Structure

```
pharmacy_platform/
├── run.py                        # Entry point
├── requirements.txt
├── pharmacy.db                   # Auto-created on first run
└── app/
    ├── __init__.py               # Flask app factory
    ├── middleware/
    │   └── auth.py               # JWT decorators (token_required, admin_required)
    ├── models/
    │   └── database.py           # sqlite3 connection, schema, seed data
    └── routes/
        ├── auth.py               # POST /login
        ├── inventory.py          # GET|POST /medicines, PATCH /medicines/<id>
        ├── billing.py            # GET|POST /billing
        └── ai.py                 # GET /ai/reorder-suggestions, POST /ai/chat
```

---

## Setup & Run

```bash
# 1. Clone / download the project
cd pharmacy_platform

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install Flask PyJWT Werkzeug

# 4. Run the server
python run.py
```

The server starts at **http://localhost:5000**

On first run, the database is seeded with:

| Username     | Password   | Role        |
|--------------|------------|-------------|
| admin        | admin123   | admin       |
| pharmacist1  | pharma123  | pharmacist  |

---

## API Reference & curl Examples

### 1. Login — `POST /login`

```bash
# Admin login
curl -s -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# Pharmacist login
curl -s -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "pharmacist1", "password": "pharma123"}'
```

**Response:**
```json
{
  "message": "Login successful",
  "token": "<JWT_TOKEN>",
  "user": { "id": 1, "username": "admin", "role": "admin" }
}
```

> Copy the `token` value and use it as `Bearer <token>` in all subsequent requests.

---

### 2. List Medicines — `GET /medicines`

```bash
TOKEN="<your_jwt_token>"

# All medicines
curl -s http://localhost:5000/medicines \
  -H "Authorization: Bearer $TOKEN"

# Filter: low stock only
curl -s "http://localhost:5000/medicines?low_stock=true" \
  -H "Authorization: Bearer $TOKEN"

# Filter: search by name
curl -s "http://localhost:5000/medicines?search=para" \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "count": 5,
  "low_stock_threshold": 10,
  "medicines": [
    {
      "id": 1,
      "name": "Paracetamol 500mg",
      "price": 2.5,
      "quantity": 5,
      "expiry_date": "2026-12-31",
      "low_stock": true
    }
  ]
}
```

---

### 3. Add Medicine — `POST /medicines` *(Admin only)*

```bash
ADMIN_TOKEN="<admin_jwt_token>"

curl -s -X POST http://localhost:5000/medicines \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ibuprofen 400mg",
    "price": 4.50,
    "quantity": 100,
    "expiry_date": "2027-06-30"
  }'
```

**Response `201`:**
```json
{
  "message": "Medicine added successfully",
  "medicine": {
    "id": 6,
    "name": "Ibuprofen 400mg",
    "price": 4.5,
    "quantity": 100,
    "expiry_date": "2027-06-30",
    "low_stock": false
  }
}
```

---

### 4. Update Stock / Price — `PATCH /medicines/<id>` *(Admin only)*

```bash
curl -s -X PATCH http://localhost:5000/medicines/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"quantity": 50}'
```

---

### 5. Create Bill — `POST /billing`

```bash
PHARMA_TOKEN="<pharmacist_jwt_token>"

curl -s -X POST http://localhost:5000/billing \
  -H "Authorization: Bearer $PHARMA_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "items": [
      {"medicine_id": 1, "quantity": 2},
      {"medicine_id": 4, "quantity": 1}
    ]
  }'
```

**Response `201`:**
```json
{
  "message": "Bill created successfully",
  "invoice": {
    "order_id": 1,
    "pharmacist_id": 2,
    "total_amount": 17.0,
    "created_at": "2026-04-04T10:30:00",
    "items": [
      {
        "medicine_id": 1,
        "medicine_name": "Paracetamol 500mg",
        "quantity": 2,
        "unit_price": 2.5,
        "subtotal": 5.0
      },
      {
        "medicine_id": 4,
        "medicine_name": "Azithromycin 500mg",
        "quantity": 1,
        "unit_price": 12.0,
        "subtotal": 12.0
      }
    ]
  },
  "warnings": {
    "low_stock_after_billing": ["Paracetamol 500mg (now 3 units)"],
    "action": "Consider reordering these medicines."
  }
}
```

---

### 6. List Orders — `GET /billing`

```bash
# Admin sees all orders; pharmacist sees only their own
curl -s http://localhost:5000/billing \
  -H "Authorization: Bearer $TOKEN"
```

---

### 7. AI: Reorder Suggestions — `GET /ai/reorder-suggestions`

```bash
curl -s http://localhost:5000/ai/reorder-suggestions \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "generated_at": "2026-04-04",
  "low_stock_threshold": 10,
  "total_alerts": 3,
  "suggestions": [
    {
      "medicine_id": 1,
      "name": "Paracetamol 500mg",
      "current_stock": 3,
      "expiry_date": "2026-12-31",
      "days_to_expiry": 270,
      "is_expired": false,
      "is_near_expiry": false,
      "priority": "HIGH",
      "suggested_reorder_qty": 27,
      "estimated_reorder_cost": 67.5
    }
  ]
}
```

---

### 8. AI: Chatbot — `POST /ai/chat`

```bash
curl -s -X POST http://localhost:5000/ai/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Which medicines are low in stock?"}'

curl -s -X POST http://localhost:5000/ai/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Which medicines are expiring soon?"}'

curl -s -X POST http://localhost:5000/ai/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "What medicines should we reorder?"}'

curl -s -X POST http://localhost:5000/ai/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "How many medicines do we have?"}'
```

**Response:**
```json
{
  "query": "Which medicines are low in stock?",
  "intent_detected": "low_stock",
  "answer": "3 medicine(s) have low stock (< 10 units):",
  "medicines": [
    "Paracetamol 500mg — 3 units left",
    "Metformin 500mg — 3 units left",
    "Vitamin D3 1000IU — 8 units left"
  ]
}
```

---

## Role Permissions Summary

| Endpoint                     | Admin | Pharmacist |
|------------------------------|:-----:|:----------:|
| POST /login                  | ✅    | ✅         |
| GET /medicines               | ✅    | ✅         |
| POST /medicines              | ✅    | ❌         |
| PATCH /medicines/<id>        | ✅    | ❌         |
| POST /billing                | ✅    | ✅         |
| GET /billing                 | all   | own only   |
| GET /ai/reorder-suggestions  | ✅    | ✅         |
| POST /ai/chat                | ✅    | ✅         |

---

## Chatbot Supported Queries

| What you say                              | Intent detected  |
|-------------------------------------------|-----------------|
| "Which medicines are low in stock?"       | `low_stock`     |
| "What's running out?"                     | `low_stock`     |
| "Which medicines are expiring soon?"      | `expiry`        |
| "What should we reorder?"                 | `reorder`       |
| "How much does Paracetamol 500mg cost?"   | `price`         |
| "How many medicines do we have?"          | `total_medicines`|
| "Show me the inventory"                   | `stock_check`   |

---

## Extending This Prototype

| Feature               | How to add                                              |
|-----------------------|---------------------------------------------------------|
| PostgreSQL            | Replace `sqlite3` with `psycopg2`, update `get_conn()`  |
| Real AI chatbot       | Call OpenAI/Claude API in `handle_intent()`             |
| Frontend UI           | Add `templates/` folder with Flask Jinja2 templates     |
| Email alerts          | Use `smtplib` to email reorder suggestions on schedule  |
| Rate limiting         | Add `flask-limiter` per route                           |
| Refresh tokens        | Add a `/refresh` endpoint with longer-lived tokens      |
