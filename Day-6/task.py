"""Day 6 - Sweet Crumbs: Workflows, Planning and LangGraph.
Colab install cell: !pip install -q langchain langchain-groq langgraph chromadb pydantic typing-extensions
"""
import csv
from datetime import datetime
from pathlib import Path
from typing import Literal
from typing_extensions import TypedDict
import chromadb
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq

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

FAQS = {
    "delivery": "We deliver within 5 km. Delivery is Rs 50, free for orders above Rs 1,000.",
    "payment": "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",
    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",
    "photo_cake": "Photo cakes and custom designs need 48 hours' notice.",
    "notice": "Regular orders need 24 hours' notice.",
    "eggless": "All cakes have eggless versions at the same price.",
    "allergens": "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",
    "storage": "Keep cakes in the fridge and eat them within 3 days.",
    "message": "A cake message is free, up to 20 letters.",
    "candles": "Candles are free with every cake.",
    "discounts": "Bulk-order discounts need the owner's approval.",
    "pickup": "Pickup hours are Monday-Saturday 9 AM-8 PM and Sunday 10 AM-6 PM.",
}
db = chromadb.Client()
faq_collection = db.get_or_create_collection("sweet_crumbs_faq")
faq_collection.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))

@tool
def search_faq(question: str) -> str:
    """Retrieve Sweet Crumbs policies using semantic FAQ search."""
    result = faq_collection.query(
        query_texts=[question], n_results=min(3, faq_collection.count())
    )
    docs = result.get("documents", [[]])[0]
    return "\n".join("- " + d for d in docs) if docs else "No matching policy found; check with the owner."

@tool
def get_price(item: str, quantity: int = 1) -> str:
    """Calculate the price for a Sweet Crumbs menu item."""
    name = item.strip().lower()
    if name not in MENU:
        return "Item not on menu. Available: " + ", ".join(MENU)
    if quantity < 1:
        return "Quantity must be at least 1."
    return f"{quantity} x {name} = Rs {MENU[name] * quantity}."

@tool
def is_open(day: str) -> str:
    """Check Sweet Crumbs opening hours for a weekday."""
    name = day.strip().lower()
    if name not in HOURS:
        return "Please provide a valid weekday."
    return f"Sweet Crumbs is open on {name.title()}: {HOURS[name]}."

class Order(BaseModel):
    name: str = Field(min_length=1)
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    quantity: int = Field(ge=1)
    pickup_date: str = Field(min_length=1)
    eggless: bool = False

@tool
def log_order(name: str, item: str, quantity: int, pickup_date: str, eggless: bool = False) -> str:
    """Save a validated order only after the customer has confirmed its details."""
    try:
        order = Order(name=name.strip(), item=item.strip().lower(),
                      quantity=quantity, pickup_date=pickup_date.strip(), eggless=eggless)
        total = MENU[order.item] * order.quantity
        path = Path("sweet_crumbs_orders.csv")
        exists = path.exists()
        with path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not exists:
                writer.writerow(["timestamp", "name", "item", "quantity", "pickup_date", "eggless", "total_rs"])
            writer.writerow([datetime.now().isoformat(timespec="seconds"), order.name,
                             order.item, order.quantity, order.pickup_date,
                             "Yes" if order.eggless else "No", total])
        return f"Order saved for {order.name}; total Rs {total}; file: {path}."
    except Exception as exc:
        return f"Order validation/save failed: {exc}"

class BakeryState(TypedDict, total=False):
    message: str
    intent: str
    reply: str

def classify_intent(message):
    result = llm.invoke(
        "Classify this bakery message as exactly one of order, faq, other. "
        "Use order for booking/purchase requests, faq for menu/prices/hours/policies, "
        "other for greetings or unrelated requests. Return only the category. Message: " + message
    )
    value = str(result.content).lower().strip()
    if "order" in value:
        return "order"
    if "faq" in value:
        return "faq"
    return "other"

faq_agent = create_agent(
    model=llm, tools=[search_faq, get_price, is_open],
    system_prompt=(
        "You are the Sweet Crumbs FAQ specialist. Use tools for menu prices, opening "
        "hours and policies. Do not guess. If facts are missing, say you will check "
        "with the owner. Reply in the customer's language."
    ),
)
order_agent = create_agent(
    model=llm, tools=[get_price, log_order],
    system_prompt=(
        "You are the Sweet Crumbs order specialist. Collect customer name, item, quantity "
        "and pickup date. Calculate the total, read all details back, and obtain clear "
        "customer confirmation before calling log_order. Do not claim an order is saved "
        "unless the tool confirms it. Reply in the customer's language."
    ),
)

def call_agent(agent, message):
    result = agent.invoke({"messages": [{"role": "user", "content": message}]})
    content = result["messages"][-1].content
    return content if isinstance(content, str) else str(content)

def classify_node(state: BakeryState):
    return {"intent": classify_intent(state["message"])}

def faq_node(state: BakeryState):
    return {"reply": call_agent(faq_agent, state["message"])}

def order_node(state: BakeryState):
    return {"reply": call_agent(order_agent, state["message"])}

def other_node(state: BakeryState):
    return {"reply": "Hello from Sweet Crumbs! I can help with our menu, prices, hours, orders and bakery policies."}

def choose_route(state: BakeryState):
    return state["intent"]

builder = StateGraph(BakeryState)
builder.add_node("classify", classify_node)
builder.add_node("faq", faq_node)
builder.add_node("order", order_node)
builder.add_node("other", other_node)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", choose_route, {
    "faq": "faq", "order": "order", "other": "other"
})
builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)
graph = builder.compile()

def run_message(message, show_steps=False):
    if not message or not message.strip():
        raise ValueError("Message cannot be empty.")
    state = {"message": message.strip()}
    if show_steps:
        for update in graph.stream(state, stream_mode="updates"):
            print(update)
    result = graph.invoke(state)
    return result["intent"], result["reply"]

if __name__ == "__main__":
    for question in [
        "Do you deliver, and is plum cake nut-free?",
        "I want to order 2 plum cakes for Saturday.",
        "Hello, good morning!",
    ]:
        intent, reply = run_message(question, show_steps=True)
        print("\nCustomer:", question)
        print("Selected route:", intent)
        print("Assistant:", reply)
    print("\nLangGraph diagram:")
    print(graph.get_graph().draw_mermaid())
