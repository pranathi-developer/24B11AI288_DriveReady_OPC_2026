"""Day 2 - Sweet Crumbs: Intent Classification and Chat History.
Colab install cell: !pip install -q openai ipywidgets
"""
import json
import time
from functools import wraps
from openai import OpenAI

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

client = OpenAI(api_key=get_api_key(), base_url="https://api.groq.com/openai/v1")
MODEL = "openai/gpt-oss-20b"
MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}
VALID_INTENTS = {"menu", "hours", "order", "policy", "other"}

SYSTEM_PROMPT = f"""
You are Sweet Crumbs Home Bakery's friendly assistant.
Sample menu: {json.dumps(MENU)} (prices in rupees).
Opening hours: Monday-Saturday 9 AM-8 PM; Sunday 10 AM-6 PM.
Regular orders need 24 hours' notice; photo cakes/custom designs need 48 hours.
Do not invent facts or claim an order is saved. Reply in the customer's language.
"""

def classify_intent(message):
    prompt = (
        "Classify this bakery message as exactly one of menu, hours, order, policy, other. "
        "Return only the category. Message: " + message
    )
    result = client.chat.completions.create(
        model=MODEL, messages=[{"role": "user", "content": prompt}], temperature=0
    )
    value = (result.choices[0].message.content or "other").strip().lower()
    for intent in VALID_INTENTS:
        if intent in value:
            return intent
    return "other"

def extract_order_details(message):
    prompt = (
        "Extract order details and return JSON with keys customer_name, item, quantity, "
        "pickup_date, eggless. Use null for missing information. Do not guess."
    )
    result = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": prompt}, {"role": "user", "content": message}],
        temperature=0,
        response_format={"type": "json_object"},
    )
    try:
        data = json.loads(result.choices[0].message.content or "{}")
        return {k: data.get(k) for k in
                ["customer_name", "item", "quantity", "pickup_date", "eggless"]}
    except (json.JSONDecodeError, TypeError):
        return {"error": "Could not parse structured order details."}

def measure_time(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            print(f"{function.__name__} took {time.perf_counter()-start:.2f} seconds")
    return wrapper

class SweetCrumbsAgent:
    def __init__(self, max_turns=5):
        self.max_turns = max_turns
        self.history = []

    def reset(self):
        self.history.clear()

    @measure_time
    def chat(self, message):
        if not message or not message.strip():
            return "Please enter a message."
        intent = classify_intent(message)
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(self.history)
        messages.append({"role": "user", "content": f"Intent: {intent}\nMessage: {message}"})
        result = client.chat.completions.create(
            model=MODEL, messages=messages, temperature=0.3
        )
        answer = result.choices[0].message.content or "Sorry, please try again."
        self.history.extend([
            {"role": "user", "content": message},
            {"role": "assistant", "content": answer},
        ])
        self.history = self.history[-(self.max_turns * 2):]
        return answer

agent = SweetCrumbsAgent()

if __name__ == "__main__":
    print("Intent:", classify_intent("What is the price of chocolate cake?"))
    print("Order details:", extract_order_details(
        "I am Ravi. I need 2 eggless chocolate cakes for 24 December."
    ))
    print("Assistant:", agent.chat("Do you have eggless cakes?"))
    print("Assistant:", agent.chat("What is the price of two chocolate cakes?"))
    try:
        import ipywidgets as widgets
        from IPython.display import display
        entry = widgets.Text(description="You:", placeholder="Ask Sweet Crumbs...")
        send = widgets.Button(description="Send", button_style="success")
        reset = widgets.Button(description="Reset")
        output = widgets.Output()
        def send_message(_):
            msg = entry.value.strip()
            if msg:
                entry.value = ""
                with output:
                    print("You:", msg)
                    print("Sweet Crumbs:", agent.chat(msg))
        def reset_chat(_):
            agent.reset()
            output.clear_output()
        send.on_click(send_message)
        reset.on_click(reset_chat)
        display(entry, send, reset, output)
    except ImportError:
        print("Optional chat widget unavailable; use agent.chat('your message').")
