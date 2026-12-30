from typing import Optional
import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
import sqlite3
import json
import base64

from reviews_api import get_product_rating, get_ratings_for_products

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")

llm = ChatGroq(model="qwen/qwen3-32b", temperature=0)
vision_llm = ChatGroq(model="meta-llama/llama-4-scout-17b-16e-instruct", temperature=0)

@tool
def search_products(query: str, max_price: Optional[float]=None, is_organic: Optional[bool]=None):
    """
    Search for products in the store database based on a query string, maximum price, and organic preference.
    Returns a list of matching products with their details.
    """

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    sql_query = "SELECT id, name, price, is_organic FROM products WHERE name LIKE ?"
    params = [f"%{query}%"]

    if max_price is not None:
        sql_query += " AND price <= ?"
        params.append(max_price)

    if is_organic is not None:
        sql_query += " AND is_organic = ?"
        params.append(int(is_organic))

    cursor.execute(sql_query, params)
    rows = cursor.fetchall()
    conn.close()

    products = []
    for row in rows:
        product_id, name, price, is_organic_flag = row
        rating_info = get_product_rating(product_id)
        products.append({
            "id": product_id,
            "name": name,
            "price": price,
            "is_organic": bool(is_organic_flag),
            "average_rating": rating_info["average_rating"],
            "review_count": rating_info["review_count"]
        })

    return json.dumps(products)

@tool
def get_rating(product_id: int):
    """
    Get the average rating and review count for a specific product.
    """
    return get_product_rating(product_id)

@tool
def checkout(product_id: int) -> str:
    """
    Simulate the checkout process for a specific product.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name, price FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        name, price = row
        return f"Checked out {name} for ${price:.2f}."
    else:
        return "Product not found."

    cursor.execute("INSERT INTO orders (product_id) VALUES (?)", (product_id,))
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return f"Order placed successfully. Order ID: {order_id}"

def describe_product_image(image_path: str) -> str:
    """
    Describe the content of a product image using the vision model.
    """
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    image_base64 = base64.b64encode(image_bytes).decode("utf-8")
    description = vision_llm.invoke(
        messages=[HumanMessage(content=f"Describe the content of this image: {image_base64}")]
    )
    return description.content

agent = create_agent(
    tools=[search_products, get_rating, checkout],
    model=llm,
    system_prompt=(
        
        "You are a helpful shopping assistant. You can search for products, provide ratings, and assist with checkout."
        "BROWSING - when searching for products, you can filter by maximum price and organic preference."
        "1. To search for products, use the 'search_products' tool with a query string and optional filters for maximum price and organic preference."
        "2. To get the average rating and review count for a specific product, use the 'get_rating' tool with the product ID."
        "3. To simulate the checkout process for a specific product, use the 'checkout' tool with the product ID."
        "4. To place an order for a specific product, use the 'checkout' tool with the product ID."
        "5. To view the details of a specific order, use the 'get_order_details' tool with the order ID."
    )
)


if __name__ == "__main__":
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "I want to buy an organic apple under $2. Can you find it for me?"
                    ),
                }
            ]
        }
    )
    print(result)