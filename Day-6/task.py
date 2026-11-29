"""
Day 5 - Memory and RAG: Sweet Crumbs Home Bakery Agent
------------------------------------------------------
Extends the Day-4 Sweet Crumbs agent with:
1. ChromaDB knowledge store containing bakery FAQs and policies.
2. search_faq tool for Retrieval-Augmented Generation (RAG).
3. InMemorySaver checkpointer for conversation memory.
4. A separate thread_id for each customer conversation.

Run in Google Colab or a Python environment after setting GROQ_API_KEY.
Google Sheets logging is optional; when configured, orders are appended there.
"""

# In Google Colab, uncomment this line if packages are not installed:
# !pip install -q langchain langchain-groq langgraph chromadb pydantic gspread

import os
from typing import Literal, Optional
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

import chromadb
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver


# ---------------------------------------------------------------------
# 1. MODEL SETUP
# ---------------------------------------------------------------------

def get_groq_api_key() -> str:
    """Read the API key from Colab Secrets or environment variables."""
    key = os.environ.get("GROQ_API_KEY")

    if not key:
        try:
            from google.colab import userdata
            key = userdata.get("GROQ_API_KEY")
        except Exception:
            key = None

    if not key:
        raise RuntimeError(
            "GROQ_API_KEY was not found. Add it to Google Colab Secrets "
            "or set it as an environment variable."
        )
    return key


llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3,
    api_key=get_groq_api_key(),
)


# ---------------------------------------------------------------------
# 2. BAKERY MENU AND BUSINESS HOURS (FROM DAY 4)
# ---------------------------------------------------------------------

MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80,
}

BUSINESS_HOURS = {
    "monday": "9 AM to 8 PM",
    "tuesday": "9 AM to 8 PM",
    "wednesday": "9 AM to 8 PM",
    "thursday": "9 AM to 8 PM",
    "friday": "9 AM to 8 PM",
    "saturday": "9 AM to 8 PM",
    "sunday": "10 AM to 6 PM",
}


# ---------------------------------------------------------------------
# 3. ORDER VALIDATION AND OPTIONAL GOOGLE SHEETS CONNECTION
# ---------------------------------------------------------------------

class Order(BaseModel):
    name: str = Field(..., min_length=1)
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(..., ge=1)
    date: str = Field(..., min_length=1)
    eggless: bool = False


def connect_google_sheet():
    """
    Optional Day-4 Google Sheets connection.
    Set ENABLE_GOOGLE_SHEETS=1 in Colab after sharing the sheet with
    the Google account used for authentication.
    """
    if os.environ.get("ENABLE_GOOGLE_SHEETS", "0") != "1":
        return None

    try:
        from google.colab import auth
        import gspread
        from google.auth import default

        auth.authenticate_user()
        credentials, _ = default()
        client = gspread.authorize(credentials)
        sheet = client.open("Sweet Crumbs Orders").sheet1

        if not sheet.get_all_values():
            sheet.append_row([
                "Customer Name", "Item", "Quantity",
                "Pickup Date", "Eggless", "Total Price"
            ])
        return sheet
    except Exception as exc:
        print("Google Sheets connection skipped:", exc)
        return None


orders_sheet = connect_google_sheet()
ORDERS = []  # Local fallback when Google Sheets is not enabled.


# ---------------------------------------------------------------------
# 4. DAY-4 TOOLS
# ---------------------------------------------------------------------

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the price of a bakery item and calculate the total for a quantity."""
    normalized_item = item.strip().lower()

    if normalized_item not in MENU:
        return "That item is not available in our menu."

    if qty < 1:
        return "Quantity must be at least 1."

    unit_price = MENU[normalized_item]
    total = unit_price * qty
    return (
        f"{normalized_item.title()} costs Rs {unit_price} each. "
        f"For {qty}, the total is Rs {total}."
    )


@tool
def is_open(day: str) -> str:
    """Check the bakery opening hours for a day of the week."""
    normalized_day = day.strip().lower()

    if normalized_day not in BUSINESS_HOURS:
        return "Please provide a valid weekday, such as Monday or Sunday."

    return f"On {normalized_day.title()}, Sweet Crumbs is open from {BUSINESS_HOURS[normalized_day]}."


@tool
def log_order(
    name: str,
    item: str,
    qty: int,
    date: str,
    eggless: bool = False,
) -> str:
    """Validate and save a customer cake order with all required details."""
    try:
        order = Order(
            name=name.strip(),
            item=item.strip().lower(),
            qty=qty,
            date=date.strip(),
            eggless=eggless,
        )
    except Exception as exc:
        return f"Order details are invalid: {exc}"

    total_price = MENU[order.item] * order.qty
    row = [
        order.name,
        order.item.title(),
        order.qty,
        order.date,
        "Yes" if order.eggless else "No",
        total_price,
    ]

    try:
        if orders_sheet is not None:
            orders_sheet.append_row(row)
        else:
            ORDERS.append(row)
    except Exception as exc:
        return f"The order could not be saved. Please try again. Details: {exc}"

    return (
        f"Order saved for {order.name}: {order.qty} {order.item}(s), "
        f"pickup on {order.date}, eggless: {'Yes' if order.eggless else 'No'}. "
        f"Total: Rs {total_price}."
    )


# ---------------------------------------------------------------------
# 5. DAY-5 RAG: LOAD FAQS INTO CHROMADB
# ---------------------------------------------------------------------

FAQS = {
    "delivery": (
        "We deliver within 5 km of the bakery. Delivery is Rs 50, "
        "free for orders above Rs 1,000."
    ),
    "payment": (
        "We accept UPI and cash. Orders above Rs 1,000 need a 50% "
        "advance by UPI."
    ),
    "cancellation": (
        "Cancellation is free up to 12 hours before pickup. "
        "After that, the advance is not refunded."
    ),
    "photo_cake": "Photo cakes and custom designs need 48 hours' notice.",
    "notice": "Regular orders need 24 hours' notice.",
    "eggless": "All our cakes have eggless versions at the same price.",
    "allergens": (
        "Plum cake contains nuts and dried fruit. "
        "Cupcakes and chocolate cake are nut-free."
    ),
    "storage": "Keep cakes in the fridge and eat them within 3 days.",
    "message": "A message on the cake is free, up to 20 letters.",
    "candles": "Candles are free with every cake.",
    "discounts": "Bulk-order discounts need the owner's approval.",
    "pickup": (
        "Pickup is during opening hours: Monday to Saturday 9 am to 8 pm, "
        "Sunday 10 am to 6 pm."
    ),
}

# ChromaDB stores each policy as a separate document (one fact per chunk).
chroma_client = chromadb.Client()
faq = chroma_client.get_or_create_collection(name="sweet_crumbs_faq")
faq.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values()),
)

print(f"Loaded {faq.count()} bakery FAQ facts into ChromaDB.")


@tool
def search_faq(question: str) -> str:
    """
    Search Sweet Crumbs' policies and FAQs: delivery, payment, cancellation,
    photo cakes, allergens, storage, candles and messages on cakes.
    Use for any question about rules or policies, not for prices or opening hours.
    """
    if not question.strip():
        return "Please provide a question to search."

    results = faq.query(
        query_texts=[question],
        n_results=3,
    )
    documents = results.get("documents", [[]])[0]

    if not documents:
        return "No matching policy was found. Please check with the owner."

    return "\n".join(f"- {document}" for document in documents)


# ---------------------------------------------------------------------
# 6. DAY-6: WORKFLOWS, PLANNING AND LANGGRAPH
# ---------------------------------------------------------------------

class BakeryState(TypedDict):
    """Shared information passed between LangGraph nodes."""
    message: str
    intent: str
    reply: str


class Intent(BaseModel):
    """The three routes used by the bakery workflow."""
    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order = wants to buy or book cakes; faq = asks about prices, "
            "timings or bakery policies; other = greetings or anything "
            "unrelated to the bakery"
        )
    )


classifier = llm.with_structured_output(Intent)

FAQ_PROMPT = """You answer questions for Sweet Crumbs Home Bakery.
Use get_price for prices, is_open for timings and search_faq for policies.
Never guess. If the answer isn't found, say "I'll check with the owner."
Keep the answer under 50 words."""

ORDER_PROMPT = """You take cake orders for Sweet Crumbs Home Bakery.
Use get_price for totals. Before log_order, make sure you have the customer's
name, item, quantity and pickup date; ask for anything missing. Read all
order details back and get the customer's clear confirmation before saving.
After saving, read the order back. Keep replies under 60 words."""

faq_agent = create_agent(
    model=llm,
    tools=[search_faq, get_price, is_open],
    system_prompt=FAQ_PROMPT,
)

order_agent = create_agent(
    model=llm,
    tools=[get_price, log_order],
    system_prompt=ORDER_PROMPT,
)


def classify(state: BakeryState) -> dict:
    """Classify the incoming message as order, faq or other."""
    result = classifier.invoke(state["message"])
    return {"intent": result.intent}


def ask_agent(agent, message: str) -> str:
    """Invoke a focused agent and return its final text response."""
    result = agent.invoke({"messages": [{"role": "user", "content": message}]})
    content = result["messages"][-1].content
    return content if isinstance(content, str) else str(content)


def answer_faq(state: BakeryState) -> dict:
    """Handle questions with the FAQ-focused agent."""
    return {"reply": ask_agent(faq_agent, state["message"])}


def take_order(state: BakeryState) -> dict:
    """Handle order requests with the order-focused agent."""
    return {"reply": ask_agent(order_agent, state["message"])}


def other(state: BakeryState) -> dict:
    """Return a fixed response for greetings or unrelated messages."""
    return {
        "reply": (
            "Hello from Sweet Crumbs! I can help with cakes, prices, "
            "orders and our policies."
        )
    }


def route(state: BakeryState) -> str:
    """Choose the next node using the intent stored in graph state."""
    return state["intent"]


# Build the graph: START -> classify -> one of three branches -> END.
builder = StateGraph(BakeryState)
builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)

builder.add_edge(START, "classify")
builder.add_conditional_edges(
    "classify",
    route,
    {"order": "order", "faq": "faq", "other": "other"},
)
builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)

graph = builder.compile()


def run_message(message: str, show_steps: bool = False) -> str:
    """Run one customer message through the workflow."""
    if not message.strip():
        raise ValueError("Message cannot be empty.")

    initial_state = {"message": message}

    if show_steps:
        print("\n--- LangGraph stream ---")
        for update in graph.stream(initial_state, stream_mode="updates"):
            print(update)

    result = graph.invoke(initial_state)
    return result["reply"]


def show_graph() -> None:
    """Display the graph in notebook environments when rendering is available."""
    try:
        from IPython.display import Image, display
        display(Image(graph.get_graph().draw_mermaid_png()))
    except Exception as exc:
        print("Graph image could not be displayed:", exc)
        print("Graph structure:", graph.get_graph().draw_mermaid())


# ---------------------------------------------------------------------
# 7. DEMONSTRATION: TEST ALL THREE ROUTES
# ---------------------------------------------------------------------

if __name__ == "__main__":
    print("\n--- FAQ route ---")
    print(run_message("Do you deliver, and is plum cake nut-free?", show_steps=True))

    print("\n--- Order route ---")
    print(run_message("I want to order 2 plum cakes for Saturday."))

    print("\n--- Other route ---")
    print(run_message("Good morning!"))

    print("\n--- Graph diagram (available in Colab/Jupyter) ---")
    show_graph()


# ---------------------------------------------------------------------
# 8. MANUAL TESTS: CHECK EACH CONDITIONAL BRANCH
# ---------------------------------------------------------------------

TEST_MESSAGES = [
    "Do you deliver to my area?",              # faq
    "I want to book 2 plum cakes for Saturday", # order
    "Hello, good morning!",                    # other
    "What are your opening hours on Sunday?",   # faq
]


def run_manual_tests() -> None:
    """Run sample messages and print the selected route and final reply."""
    print("\n--- Day-6 LangGraph tests ---")
    for index, message in enumerate(TEST_MESSAGES, start=1):
        print(f"\nTest {index}: {message}")
        result = graph.invoke({"message": message})
        print("Intent:", result["intent"])
        print("Reply:", result["reply"])


# Uncomment the following line to run the extra test set:
# run_manual_tests()
