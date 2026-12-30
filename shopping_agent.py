from typing import Optional
import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
import sqlite3
import json

from reviews_api import get_product_rating, get_ratings_for_products

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")

llm = ChatGroq(model="qwen/qwen3-32b", temperature=0)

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

if __name__ == "__main__":
    result = search_products("honey")
    print(result)