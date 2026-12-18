
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="DevOps Product API",
    version="1.0.0",
    description="Sample API for DevOps CI/CD learning"
)

products = [
    {"id": 1, "name": "Laptop", "price": 75000, "category": "Electronics"},
    {"id": 2, "name": "Keyboard", "price": 1500, "category": "Accessories"},
    {"id": 3, "name": "Monitor", "price": 12000, "category": "Electronics"}
]


class Product(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0)
    category: str = Field(min_length=1)


@app.get("/")
def home():
    return {
        "application": "DevOps Product API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/info")
def app_info():
    return {
        "name": "DevOps Product API",
        "version": "1.0.0",
        "environment": "development"
    }


@app.get("/api/products")
def get_products():
    return products


@app.get("/api/products/{product_id}")
def get_product(product_id: int):
    product = next(
        (p for p in products if p["id"] == product_id),
        None
    )

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


@app.post("/api/products", status_code=201)
def add_product(product: Product):
    new_product = {
        "id": max(p["id"] for p in products) + 1,
        **product.model_dump()
    }

    products.append(new_product)

    return new_product
