"""Day 4 - Sweet Crumbs: Tools, Pydantic and Google Sheets.
Colab install cell: !pip install -q langchain langchain-groq gspread pydantic google-auth
"""
import csv
from pathlib import Path
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent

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
    qty: int = Field(ge=1)
    date: str = Field(min_length=1)
    eggless: bool = False

class OrderDraft(BaseModel):
    name: Optional[str] = None
    item: Optional[str] = None
    qty: Optional[int] = None
    date: Optional[str] = None
    eggless: Optional[bool] = None

def extract_order_details(message):
    extractor = llm.with_structured_output(OrderDraft)
    return extractor.invoke(
        "Extract the bakery order details. Do not invent missing information; "
        "use null for fields not stated.\n" + message
    )

def connect_sheet():
    try:
        from google.colab import auth
        import gspread
        from google.auth import default
        auth.authenticate_user()
        credentials, _ = default()
        gc = gspread.authorize(credentials)
        try:
            spreadsheet = gc.open("Sweet Crumbs Orders")
        except gspread.SpreadsheetNotFound:
            spreadsheet = gc.create("Sweet Crumbs Orders")
        ws = spreadsheet.sheet1
        if not ws.get_all_values():
            ws.append_row(["Customer Name", "Item", "Quantity", "Pickup Date", "Eggless", "Total Price"])
        print("Google Sheet:", spreadsheet.url)
        return ws
    except Exception as exc:
        print("Sheets unavailable; orders will use CSV:", exc)
        return None

worksheet = connect_sheet()

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Calculate the total price for a Sweet Crumbs menu item."""
    name = item.strip().lower()
    if name not in MENU:
        return "Item not on menu. Available: " + ", ".join(MENU)
    if qty < 1:
        return "Quantity must be at least 1."
    return f"{qty} x {name} = Rs {MENU[name] * qty}."

@tool
def is_open(day: str) -> str:
    """Check Sweet Crumbs opening hours for a weekday."""
    name = day.strip().lower()
    if name not in HOURS:
        return "Please provide a valid weekday."
    return f"Sweet Crumbs is open on {name.title()}: {HOURS[name]}."

@tool
def log_order(name: str, item: str, qty: int, date: str, eggless: bool = False) -> str:
    """Save an order only after the customer has reviewed and confirmed it."""
    try:
        order = Order(name=name.strip(), item=item.strip().lower(),
                      qty=qty, date=date.strip(), eggless=eggless)
    except Exception as exc:
        return f"Order validation failed: {exc}"
    total = MENU[order.item] * order.qty
    row = [order.name, order.item, order.qty, order.date,
           "Yes" if order.eggless else "No", total]
    try:
        if worksheet is not None:
            worksheet.append_row(row)
            target = "Google Sheets"
        else:
            path = Path("sweet_crumbs_orders.csv")
            exists = path.exists()
            with path.open("a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                if not exists:
                    writer.writerow(["Customer Name", "Item", "Quantity", "Pickup Date", "Eggless", "Total Price"])
                writer.writerow(row)
            target = str(path)
    except Exception as exc:
        return f"Unable to save order: {exc}"
    return f"Order saved for {order.name}; total Rs {total}. Saved to {target}."

SYSTEM = """
You are Sweet Crumbs Home Bakery's friendly assistant.
Use get_price for price calculations and is_open for opening hours.
Collect customer name, item, quantity and pickup date. Read the details and total back
and obtain clear customer confirmation before using log_order.
Never invent prices, availability or policies. Reply in the customer's language.
"""
agent = create_agent(model=llm, tools=[get_price, is_open, log_order], system_prompt=SYSTEM)

if __name__ == "__main__":
    print("Extracted order:", extract_order_details(
        "My name is Ravi. I need 2 eggless chocolate cakes for 24 December."
    ))
    for question in ["What is the price of 2 chocolate cakes?", "Are you open on Sunday?"]:
        result = agent.invoke({"messages": [{"role": "user", "content": question}]})
        print("\nCustomer:", question)
        print("Assistant:", result["messages"][-1].content)
