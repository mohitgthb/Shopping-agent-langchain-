#read from the reviews in store.db and returns aggregated rating information for products

import sqlite3
import os
DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")

def get_product_rating(product_id: int) -> dict:
    #return average rating and review count for a single product
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT AVG(rating), COUNT(*) FROM reviews WHERE product_id = ?", 
        (product_id,),
    )
    row = cursor.fetchone()
    conn.close()

    avg = round(row[0], 2) if row and row[0] is not None else 0.0
    count = row[1] if row else 0
    return {"product_id": product_id, "average_rating": avg, "review_count": count}

def get_ratings_for_products(product_ids: list[int]) -> list[dict]:
    #return average rating and review count for multiple products
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    placeholders = ', '.join('?' for _ in product_ids)
    query = f"SELECT product_id, AVG(rating), COUNT(*) FROM reviews WHERE product_id IN ({placeholders}) GROUP BY product_id"
    cursor.execute(query, product_ids)
    rows = cursor.fetchall()
    conn.close()

    ratings = {}
    for row in rows:
        avg = round(row[1], 2) if row[1] is not None else 0.0
        count = row[2]
        ratings[row[0]] = {"average_rating": avg, "review_count": count}

    # Ensure all requested product_ids are included in the result
    for pid in product_ids:
        if pid not in ratings:
            ratings[pid] = {"average_rating": 0.0, "review_count": 0}

    return ratings

if __name__ == "__main__":
    # Example usage
    print(get_product_rating(1))
    print(get_ratings_for_products([1, 2, 3]))