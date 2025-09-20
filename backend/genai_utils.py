# backend/genai_utils.py

def generate_content(description: str) -> dict:
    print(f"Generating AI content for: {description}")
    
    ai_description = f"This beautifully crafted item tells a unique story. Inspired by traditional techniques, it brings a touch of elegance. Originally described as: '{description}'."
    caption = "Discover the magic behind our latest creation! ✨ Each piece is made with love and passion. #HandmadeWithLove"
    hashtags = ["#ArtisanCraft", "#Handmade", "#SupportLocalArt", "#UniqueGift"]

    return {
        "ai_description": ai_description,
        "caption": caption,
        "hashtags": hashtags,
    }

def enhance_image(image_path: str):
    print(f"AI enhancing image at: {image_path}")

def generate_promo_post(product_name: str, artisan_name: str, description: str) -> str:
    print(f"Generating promo post for: {product_name}")
    
    post = f"""
    🔥 Fresh from the workshop! 🔥

    Introducing the "{product_name}," a stunning creation by the talented {artisan_name}!

    ✨ {description} ✨

    This isn't just an item; it's a piece of art. Perfect for a unique gift or a special treat for yourself. Support local artisans and bring home something truly special today!

    #SupportArtisans #{artisan_name.replace(' ', '')} #{product_name.replace(' ', '')} #ShopLocal
    """
    return post

# --- NEW FUNCTION ---
def suggest_price(product_name: str, description: str) -> dict:
    """Analyzes product details to suggest a price."""
    print(f"AI suggesting price for: {product_name}")

    # Placeholder for a real GenAI call that analyzes text
    # Here, we simulate logic based on description length and keywords
    base_price = 500
    length_bonus = len(description) * 1.5
    
    keyword_bonus = 0
    if "wood" in description.lower():
        keyword_bonus += 300
    if "silver" in description.lower() or "gold" in description.lower():
        keyword_bonus += 1000
    if "handmade" in description.lower() or "handcrafted" in description.lower():
        keyword_bonus += 250

    suggested_price = base_price + length_bonus + keyword_bonus
    suggested_price = round(suggested_price / 50) * 50 # Round to nearest 50

    price_min = int(suggested_price * 0.85)
    price_max = int(suggested_price * 1.15)
    
    justification = f"Based on the detailed description and keywords like 'handmade', a price point around ₹{suggested_price} is recommended. This positions it as a premium, high-quality item. A fair market range would be ₹{price_min} - ₹{price_max}."

    return {
        "suggested_price": suggested_price,
        "price_range": f"₹{price_min} - ₹{price_max}",
        "justification": justification
    }