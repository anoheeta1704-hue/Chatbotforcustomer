"""
knowledge_base.py
This is what makes the bot "real" instead of a hallucinating toy.
It grounds the LLM's answers in actual data: a SQLite orders table
and a small FAQ dict. The bot is only allowed to state facts that
come from here.
"""

import sqlite3
import re
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "orders.db")

FAQS = {
    "refund": "Refunds are processed within 5-7 business days after we receive the returned item. The amount is credited back to the original payment method.",
    "shipping": "Standard shipping takes 3-5 business days. Express shipping takes 1-2 business days and costs an additional $9.99.",
    "return": "Items can be returned within 30 days of delivery, provided they are unused and in original packaging.",
    "cancel": "Orders can be cancelled within 1 hour of placement. After that, the order may already be processing and cannot be cancelled, but can be returned once delivered.",
}


def init_db():
    """Create the orders table with some sample data if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            item TEXT,
            status TEXT,
            eta TEXT
        )
    """)
    # Seed sample data only if table is empty
    cur.execute("SELECT COUNT(*) FROM orders")
    if cur.fetchone()[0] == 0:
        sample_orders = [
            ("1001", "Wireless Headphones", "Shipped", "June 24, 2026"),
            ("1002", "Running Shoes (Size 9)", "Processing", "June 27, 2026"),
            ("1003", "Laptop Stand", "Delivered", "June 18, 2026"),
            ("1004", "Bluetooth Speaker", "Out for Delivery", "June 21, 2026"),
        ]
        cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", sample_orders)
    conn.commit()
    conn.close()


def get_order_info(order_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT status, item, eta FROM orders WHERE order_id = ?", (order_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        status, item, eta = row
        return f"Order #{order_id}: item='{item}', status='{status}', estimated arrival='{eta}'."
    return f"No order found with ID {order_id}. Ask the customer to double check the order number."


def build_context(user_message):
    """
    Inspect the user's message and pull in any relevant grounding data.
    This is a simple keyword + regex based retrieval step (a lightweight RAG).
    """
    context = []
    msg_lower = user_message.lower()

    # Look for something that looks like an order ID (3+ digit number)
    order_match = re.search(r"\b\d{3,}\b", user_message)
    if order_match:
        context.append(get_order_info(order_match.group()))

    for keyword, fact in FAQS.items():
        if keyword in msg_lower:
            context.append(fact)

    return "\n".join(context) if context else None
