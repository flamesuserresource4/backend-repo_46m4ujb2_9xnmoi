import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from pydantic import BaseModel

from database import create_document, get_documents, db
from schemas import Course, Ebook, Order, OrderItem

app = FastAPI(title="Midwife Education Store API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "Midwife Education Store Backend Running"}


# ---------- Catalog Endpoints ----------
@app.get("/api/courses", response_model=List[Course])
def list_courses(published: Optional[bool] = None):
    filt = {}
    if published is not None:
        filt["published"] = published
    docs = get_documents("course", filt)
    # Convert ObjectId to str and filter fields to match Course model
    out = []
    for d in docs:
        d.pop("_id", None)
        out.append(Course(**d))
    return out


@app.get("/api/ebooks", response_model=List[Ebook])
def list_ebooks(published: Optional[bool] = None):
    filt = {}
    if published is not None:
        filt["published"] = published
    docs = get_documents("ebook", filt)
    out = []
    for d in docs:
        d.pop("_id", None)
        out.append(Ebook(**d))
    return out


# ---------- Orders ----------
class OrderCreate(BaseModel):
    customer_name: str
    customer_email: str
    items: List[OrderItem]
    notes: Optional[str] = None


@app.post("/api/orders")
def create_order(payload: OrderCreate):
    # Compute total based on cached price if provided; otherwise, attempt lookup
    total = 0.0
    items_out = []
    for item in payload.items:
        price = item.price
        title = item.title
        if price is None or title is None:
            # try to fetch from appropriate collection
            collection = item.product_type
            if collection not in ("course", "ebook"):
                raise HTTPException(status_code=400, detail="Invalid product type")
            docs = get_documents(collection, {"_id": {"$exists": True}})  # fallback simple fetch
            # This environment does not expose ObjectId utilities in schemas; keep cached required
            raise HTTPException(status_code=400, detail="Please provide title and price for each item")
        total += price * item.quantity
        items_out.append(item.model_dump())

    order_doc = Order(
        customer_name=payload.customer_name,
        customer_email=payload.customer_email,
        items=payload.items,
        notes=payload.notes,
        status="pending",
        total=total,
    )

    order_id = create_document("order", order_doc)
    return {"order_id": order_id, "status": "pending", "total": total}


# ---------- Utility & Health ----------
@app.get("/test")
def test_database():
    response = {
        "backend": "✅ Running",
        "database": "❌ Not Available",
        "database_url": None,
        "database_name": None,
        "connection_status": "Not Connected",
        "collections": []
    }

    try:
        if db is not None:
            response["database"] = "✅ Available"
            response["database_url"] = "✅ Set" if os.getenv("DATABASE_URL") else "❌ Not Set"
            response["database_name"] = db.name if hasattr(db, 'name') else "✅ Connected"
            response["connection_status"] = "Connected"
            try:
                collections = db.list_collection_names()
                response["collections"] = collections[:10]
                response["database"] = "✅ Connected & Working"
            except Exception as e:
                response["database"] = f"⚠️  Connected but Error: {str(e)[:50]}"
        else:
            response["database"] = "⚠️  Available but not initialized"
    except Exception as e:
        response["database"] = f"❌ Error: {str(e)[:50]}"

    return response


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
