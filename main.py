import requests
import time
from config import DISCORD_WEBHOOK, PRODUCTS, CHECK_INTERVAL_MINUTES

# Function to send a message to Discord
def send_discord(msg):
    try:
        requests.post(DISCORD_WEBHOOK, json={"content": msg})
    except Exception as e:
        print("Discord send failed:", e)

# Function to fetch products from Shopify shops
def fetch_shopify_products(shop):
    try:
        r = requests.get(f"{shop}/products.json?limit=250", timeout=10)
        return r.json().get("products", [])
    except Exception as e:
        print(f"Failed to fetch {shop}:", e)
        return []

# Function to check products for deals
def check_products(shop):
    products = fetch_shopify_products(shop)
    for p in products:
        title = p["title"].lower()  # Convert to lowercase for matching
        url = f"{shop}/products/{p.get('handle', '')}"
        for variant in p.get("variants", []):
            if not variant.get("available", False):
                continue
            price = float(variant.get("price", 0))

            # Check against products in config.py
            for prod in PRODUCTS:
                # If ALL keywords for the product are in the title
                if all(keyword in title for keyword in prod["keywords"]):
                    # Price check
                    if price < prod["msrp"]:
                        send_discord(
                            f"🔥 BELOW MSRP\n"
                            f"{prod['name']}\n"
                            f"Price: ${price:,.2f} vs MSRP ${prod['msrp']:,.2f}\n"
                            f"{url}"
                        )

# Load the shops from shops.txt
def load_shops():
    with open("shops.txt") as f:
        return [line.strip() for line in f if line.strip()]

# Main loop
if __name__ == "__main__":
    while True:
        shops = load_shops()
        for shop in shops:
            check_products(shop)
        print(f"Checked {len(shops)} shops. Waiting {CHECK_INTERVAL_MINUTES} minutes...")
        time.sleep(CHECK_INTERVAL_MINUTES * 60)
