# Day 5 - Memory and RAG: Sweet Crumbs Home Bakery
# Run in Google Colab. This is a standalone Day-5 example.
# It demonstrates ChromaDB FAQ retrieval + LangGraph conversation memory.

!pip -q install -U langchain langchain-groq langgraph chromadb

import os
import csv
from datetime import datetime
from getpass import getpass

# In Google Colab, you can store GROQ_API_KEY in Secrets.
try:
    from google.colab import userdata
    GROQ_API_KEY = userdata.get("GROQ_API_KEY")
except Exception:
    GROQ_API_KEY = None

if not GROQ_API_KEY:
    GROQ_API_KEY = getpass("Enter your Groq API key: ")

os.environ["GROQ_API_KEY"] = GROQ_API_KEY

from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
import chromadb

# ----------------------------
# 1. Model
# ----------------------------
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)

# ----------------------------
# 2. Bakery tools (standalone examples)
# Replace these with your Day-4 tools if you already have them.
# ----------------------------
MENU = {
    "chocolate cake": 650,
    "vanilla cake": 550,
    "cupcakes": 300,
    "plum cake": 700,
}

@tool
def get_price(item: str) -> str:
    """Get the listed price of a bakery item."""
    key = item.lower().strip()
    for name, price in MENU.items():
        if name in key or key in name:
            return f"{name.title()} costs Rs {price}."
    return "That item is not in the sample menu. I'll check with the owner."

@tool
def is_open(day: str) -> str:
    """Check bakery opening hours for a day."""
    day = day.lower().strip()
    if day in ("sunday", "sun"):
        return "Sunday opening hours are 10 am to 6 pm."
    return "Monday to Saturday opening hours are 9 am to 8 pm."

@tool
def log_order(name: str, item: str, quantity: int, pickup_date: str) -> str:
    """Save an order after the customer has provided all required details."""
    if not name.strip() or not item.strip() or quantity < 1 or not pickup_date.strip():
        return "Please provide the customer's name, item, quantity and pickup date."
    file_exists = os.path.exists("orders.csv")
    with open("orders.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "name", "item", "quantity", "pickup_date"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"),
                         name, item, quantity, pickup_date])
    return f"Order saved for {name}: {quantity} {item}, pickup {pickup_date}."

# ----------------------------
# 3. Store bakery policies in ChromaDB
# ----------------------------
FAQS = {
    "delivery": "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",
    "payment": "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",
    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",
    "photo_cake": "Photo cakes and custom designs need 48 hours' notice.",
    "notice": "Regular orders need 24 hours' notice.",
    "eggless": "All our cakes have eggless versions at the same price.",
    "allergens": "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",
    "storage": "Keep cakes in the fridge and eat them within 3 days.",
    "message": "A message on the cake is free, up to 20 letters.",
    "candles": "Candles are free with every cake.",
    "discounts": "Bulk-order discounts need the owner's approval.",
    "pickup": "Pickup is during opening hours: Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm.",
}
