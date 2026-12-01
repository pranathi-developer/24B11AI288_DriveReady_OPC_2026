"""Sample bakery data and safe order-storage helpers."""
import csv
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
MENU_FILE = DATA_DIR / "bakery_menu.csv"

def load_menu():
    """Load the sample menu from the project's data folder."""
    menu = {}
    with MENU_FILE.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            menu[row["item"].strip().lower()] = int(row["price_rs"])
    return menu

MENU = load_menu()
HOURS = {
    "monday": "9 AM to 8 PM", "tuesday": "9 AM to 8 PM",
    "wednesday": "9 AM to 8 PM", "thursday": "9 AM to 8 PM",
    "friday": "9 AM to 8 PM", "saturday": "9 AM to 8 PM",
    "sunday": "10 AM to 6 PM",
}
FAQS = {
    "delivery": "Sample information: delivery within 5 km may be possible. Confirm availability and fee with the owner.",
    "payment": "Sample information: UPI and cash are listed as payment methods. Confirm current details with the owner.",
    "notice": "Sample information: regular orders need 24 hours' notice; custom/photo cakes need 48 hours.",
    "eggless": "Eggless options may be requested. Confirm availability for the selected item.",
    "allergens": "Check the complete ingredient and allergen information with the bakery before ordering.",
    "storage": "Keep cakes refrigerated and follow the bakery's freshness guidance.",
}

def get_price(item: str, quantity: int = 1) -> int:
    name = item.strip().lower()
    if name not in MENU:
        raise ValueError(f"Unknown item. Available items: {', '.join(MENU)}")
    if not isinstance(quantity, int) or quantity < 1:
        raise ValueError("Quantity must be a positive whole number.")
    return MENU[name] * quantity

def get_faq_context(question: str) -> str:
    q = question.lower()
    matches = [f"{key}: {value}" for key, value in FAQS.items() if key in q]
    if "price" in q or "cost" in q or any(item in q for item in MENU):
        matches.append("Sample menu prices: " + "; ".join(
            f"{name}: Rs {price}" for name, price in MENU.items()
        ))
    for day, hours in HOURS.items():
        if day in q:
            matches.append(f"Sample opening hours on {day}: {hours}")
    if not matches:
        matches = [f"{key}: {value}" for key, value in FAQS.items()]
        matches.append("Sample menu prices: " + "; ".join(
            f"{name}: Rs {price}" for name, price in MENU.items()
        ))
        matches.append("Opening hours: Monday-Saturday 9 AM-8 PM; Sunday 10 AM-6 PM.")
    return "\n".join(matches) + "\nAll menu, hours and FAQ values are sample training data, not verified live bakery policies."

def save_order(order: dict) -> str:
    """Append an order only after the graph has received owner approval."""
    path = Path("sweet_crumbs_orders_day7.csv")
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not exists:
            writer.writerow([
                "timestamp", "customer_name", "item", "quantity",
                "pickup_date", "eggless", "total_rs"
            ])
        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            order["customer_name"], order["item"], order["quantity"],
            order["pickup_date"], "Yes" if order.get("eggless") else "No",
            order["total_rs"],
        ])
    return str(path)
