import re
import sqlite3
from contextlib import closing
from shopping_agent import DB_PATH


def local_search(request):
    words = set(re.findall(r"[a-z]+", request.lower())) - {"organic", "and", "the", "for", "a"}
    limit = re.search(r"(?:under|below|up to|max)\s*\$?(\d+(?:\.\d+)?)", request.lower())
    with closing(sqlite3.connect(DB_PATH)) as conn:
        rows = conn.execute("""
            SELECT p.name, p.category, p.price, AVG(r.rating), COUNT(r.rating)
            FROM products p LEFT JOIN reviews r ON p.id = r.product_id
            WHERE p.price <= ? AND p.is_organic >= ?
            GROUP BY p.id ORDER BY AVG(r.rating) DESC, p.price
        """, (float(limit[1]) if limit else 1e10, int("organic" in request.lower())))
        matches = []
        for name, category, price, rating, count in rows:
            if words.intersection((name + " " + category).lower().split()):
                stars = f"{rating:.1f}/5 ({count} reviews)" if count else "No reviews"
                matches.append(f"- **{name}** — ${price:.2f} · {stars}")
    if matches:
        return "**Groq unavailable. Local keyword matches** (up to 10 by rating)\n\n" + "\n".join(matches[:10])
    return "Groq is unavailable. Local search found no matches. Try a product keyword like honey or tea."



