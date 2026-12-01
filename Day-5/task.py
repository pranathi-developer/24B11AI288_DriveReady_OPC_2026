"""Day 5 - Sweet Crumbs: Conversation Memory and RAG.
Colab install cell: !pip install -q langchain langchain-groq langgraph chromadb pydantic
"""
import csv
from datetime import datetime
from pathlib import Path
from typing import Literal
import chromadb
from pydantic import BaseModel, Field
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver

MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}
HOURS = {
    "monday": "9 AM to 8 PM", "tuesday": "9 AM to 8 PM",
    "wednesday": "9 AM to 8 PM", "thursday": "9 AM to 8 PM",
    "friday": "9 AM to 8 PM", "saturday": "9 AM to 8 PM",
    "sunday": "10 AM to 6 PM",
}

def get_api_key():
    import os
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        try:
            from google.colab import userdata
            key = userdata.get("GROQ_API_KEY")
        except Exception:
            key = None
    if not key:
        raise RuntimeError("Add GROQ_API_KEY in Colab Secrets and enable notebook access.")
    return key

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, api_key=get_api_key())

class Order(BaseModel):
    name: str = Field(min_length=1)
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    quantity: int = Field(ge=1)
    pickup_date: str = Field(min_length=1)
    eggless: bool = False

def save_order(order):
    path = Path("sweet_crumbs_orders.csv")
    exists = path.exists()
    total = MENU[order.item] * order.quantity
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not exists:
            writer.writerow(["timestamp", "name", "item", "quantity", "pickup_date", "eggless", "total_rs"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), order.name,
                         order.item, order.quantity, order.pickup_date,
                         "Yes" if order.eggless else "No", total])
    return path, total

@tool
def get_price(item: str, quantity: int = 1) -> str:
    """Get a menu item's unit price and total for the requested quantity."""
    name = item.strip().lower()
    if name not in MENU:
        return "Item not on menu. Available: " + ", ".join(MENU)
    if quantity < 1:
        return "Quantity must be at least 1."
    return f"{name.title()} costs Rs {MENU[name]} each; total Rs {MENU[name] * quantity}."

@tool
def is_open(day: str) -> str:
    """Check Sweet Crumbs opening hours."""
    name = day.strip().lower()
    if name not in HOURS:
        return "Please provide a valid weekday."
    return f"Sweet Crumbs is open on {name.title()}: {HOURS[name]}."

@tool
def log_order(name: str, item: str, quantity: int, pickup_date: str, eggless: bool = False) -> str:
    """Save a validated order only after customer review and confirmation."""
    try:
        order = Order(name=name.strip(), item=item.strip().lower(),
                      quantity=quantity, pickup_date=pickup_date.strip(), eggless=eggless)
        path, total = save_order(order)
    except Exception as exc:
        return f"Order could not be validated or saved: {exc}"
    return f"Order saved for {order.name}; total Rs {total}; file: {path}."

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
    "pickup": "Pickup hours are Monday-Saturday 9 AM-8 PM and Sunday 10 AM-6 PM.",
}
db = chromadb.Client()
collection = db.get_or_create_collection("sweet_crumbs_faq")
collection.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))

@tool
def search_faq(question: str) -> str:
    """Retrieve bakery policy facts from the Sweet Crumbs FAQ collection."""
    if not question.strip():
        return "Please enter a policy question."
    result = collection.query(query_texts=[question], n_results=min(3, collection.count()))
    docs = result.get("documents", [[]])[0]
    return "\n".join("- " + doc for doc in docs) if docs else "No matching policy found; check with the owner."

SYSTEM = """
You are Sweet Crumbs Home Bakery's assistant.
Use get_price for prices, is_open for opening hours and search_faq for policy questions.
Use log_order only after collecting name, item, quantity and pickup date, reading back all
details and receiving clear customer confirmation. Never invent facts. If FAQ retrieval
does not answer a policy question, say you will check with the owner.
"""
memory = InMemorySaver()
agent = create_agent(model=llm, tools=[get_price, is_open, search_faq, log_order],
                     system_prompt=SYSTEM, checkpointer=memory)

def chat(message, thread_id="default-customer"):
    if not message or not message.strip():
        return "Please enter a message."
    result = agent.invoke(
        {"messages": [{"role": "user", "content": message.strip()}]},
        config={"configurable": {"thread_id": thread_id}},
    )
    content = result["messages"][-1].content
    return content if isinstance(content, str) else str(content)

if __name__ == "__main__":
    print(f"Loaded {collection.count()} FAQ facts.")
    print("Ravi:", chat("My name is Ravi. I like chocolate cake.", "ravi"))
    print("Ravi:", chat("What is the price of two?", "ravi"))
    print("Sravani:", chat("Do you have eggless cakes?", "sravani"))
    print("Policy:", chat("Do you deliver?", "policy-demo"))
