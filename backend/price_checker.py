import random

def get_comparison_prices(product_name: str, base_price: float) -> list:
    comparisons = []
    
    amazon_price = base_price * random.uniform(0.9, 1.1)
    comparisons.append({
        "site": "Amazon",
        "price": round(amazon_price, 2),
        "url": f"https://www.amazon.in/s?k={product_name.replace(' ', '+')}"
    })
    
    flipkart_price = base_price * random.uniform(0.92, 1.15)
    comparisons.append({
        "site": "Flipkart",
        "price": round(flipkart_price, 2),
        "url": f"https://www.flipkart.com/search?q={product_name.replace(' ', '%20')}"
    })

    return comparisons