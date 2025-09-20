import json
from pathlib import Path
import uuid
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import aiofiles
from pydantic import BaseModel
from datetime import datetime, timezone

from genai_utils import generate_content, enhance_image, generate_promo_post, suggest_price
from price_checker import get_comparison_prices

class PriceSuggestionRequest(BaseModel):
    product_name: str
    description: str

BASE = Path(__file__).resolve().parent
STATIC_DIR = BASE / "static"
FRONTEND_DIR = BASE / "frontend"
IMAGES_DIR = STATIC_DIR / "images"
DATA_FILE = BASE / "data.json"
# --- NEW: Path to workers data ---
WORKERS_FILE = BASE / "workers.json"

IMAGES_DIR.mkdir(parents=True, exist_ok=True)
if not DATA_FILE.exists():
    DATA_FILE.write_text("[]", encoding="utf-8")
if not WORKERS_FILE.exists():
    WORKERS_FILE.write_text("[]", encoding="utf-8")

app = FastAPI(title="Artisan Marketplace API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# --- NEW: Function to load worker data ---
def load_workers_data():
    with open(WORKERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/api-status")
async def root():
    return {"message": "Hey There!! Welcome to Artisan Marketplace API"}

# --- NEW: Endpoint to get the list of workers ---
@app.get("/workers")
async def list_workers():
    return load_workers_data()

@app.post("/suggest-price")
async def suggest_price_endpoint(request: PriceSuggestionRequest):
    if not request.product_name or not request.description:
        raise HTTPException(status_code=400, detail="Product name and description are required.")
    
    suggestion = suggest_price(request.product_name, request.description)
    return suggestion

@app.post("/upload")
async def upload_product(
    artisan_name: str = Form(...),
    product_name: str = Form(...),
    description: str = Form(...),
    price: float = Form(0.0),
    image: UploadFile = File(None),
):
    try:
        image_url = None
        if image:
            suffix = Path(image.filename).suffix or ".jpg"
            filename = f"{uuid.uuid4().hex}{suffix}"
            dest = IMAGES_DIR / filename
            contents = await image.read()
            async with aiofiles.open(dest, "wb") as out_file:
                await out_file.write(contents)
            try:
                enhance_image(str(dest))
            except Exception as e:
                print(f"Warning: Image enhancement failed for {filename}. Reason: {e}")
            image_url = f"/static/images/{filename}"

        ai = generate_content(description)
        data = load_data()
        new_id = (max(p["id"] for p in data) + 1) if data else 1
        product = {
            "id": new_id,
            "artisan_name": artisan_name,
            "product_name": product_name,
            "description": description,
            "price": float(price),
            "ai_description": ai.get("ai_description"),
            "caption": ai.get("caption"),
            "hashtags": ai.get("hashtags"),
            "image_url": image_url,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        data.append(product)
        save_data(data)
        return {"success": True, "product": product}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/products")
async def list_products():
    return load_data()

@app.get("/product/{product_id}")
async def get_product(product_id: int):
    data = load_data()
    for p in data:
        if p["id"] == product_id:
            return p
    raise HTTPException(status_code=404, detail="Product not found")

@app.get("/product/{product_id}/compare")
async def compare_product_prices(product_id: int):
    data = load_data()
    product = next((p for p in data if p["id"] == product_id), None)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    our_price = {
        "site": "ArtisanHub",
        "price": product.get("price"),
        "url": "#"
    }
    
    comparison_prices = get_comparison_prices(
        product_name=product.get("product_name"),
        base_price=product.get("price")
    )
    
    all_prices = [our_price] + comparison_prices
    return sorted(all_prices, key=lambda x: x["price"])


@app.post("/product/{product_id}/promote")
async def promote_product(product_id: int):
    data = load_data()
    product = next((p for p in data if p["id"] == product_id), None)
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    promo_post = generate_promo_post(
        product_name=product.get("product_name"),
        artisan_name=product.get("artisan_name"),
        description=product.get("description")
    )
    return {"promo_post": promo_post}

@app.get("/search")
async def search_products(q: str = "", sort: str = "newest"):
    data = load_data()
    if q:
        q_lower = q.lower()
        data = [p for p in data if q_lower in p.get("product_name", "").lower() or q_lower in p.get("artisan_name", "").lower()]
    if sort == "price_low_high":
        data = sorted(data, key=lambda x: x.get("price", 0))
    elif sort == "price_high_low":
        data = sorted(data, key=lambda x: x.get("price", 0), reverse=True)
    else:
        data = sorted(data, key=lambda x: x.get("created_at"), reverse=True)
    return data

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")