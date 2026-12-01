"""Day 1 - Sweet Crumbs Home Bakery AI Assistant.
Colab install cell: !pip install -q openai
"""
import os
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

SYSTEM_PROMPT = """
You are Sweet Crumbs, a friendly customer-support assistant for Sweet Crumbs Home Bakery.
Answer general questions about bakery products, services and how to place orders.
Do not invent prices, stock, opening hours or policies. If information is missing,
say you will check with the bakery owner. Do not claim an order has been saved.
Reply in English or Telugu according to the customer's language.
"""

def customer_support(message):
    if not message or not message.strip():
        return "Please enter a question."
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message.strip()},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content or "Sorry, I could not prepare a reply."

if __name__ == "__main__":
    print("Welcome to Sweet Crumbs Home Bakery!")
    for question in [
        "Do you provide eggless cakes?",
        "How can I order a birthday cake?",
        "How early should I place a custom cake order?",
    ]:
        print("\nCustomer:", question)
        print("Assistant:", customer_support(question))
    print("\nDay 1 completed.")
