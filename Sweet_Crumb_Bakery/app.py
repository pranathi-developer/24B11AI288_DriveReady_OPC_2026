"""Command-line entry point for the Sweet Crumbs multi-agent bakery assistant."""
from graph import build_graph
from tools import MENU

def main():
    graph = build_graph()
    print("Sweet Crumbs Home Bakery assistant")
    print("Ask about the menu or prepare an order. Type 'exit' to stop.")
    while True:
        message = input("\nCustomer: ").strip()
        if message.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not message:
            continue
        result = graph.invoke({"message": message, "owner_approved": False})
        print("\nAssistant:", result.get("reply", "Please try again."))
        order = result.get("order_data")
        if order and result.get("needs_owner_approval"):
            print("\nOrder summary:", order)
            decision = input("Owner: type APPROVE to save this order, or anything else to cancel: ")
            if decision.strip().upper() == "APPROVE":
                saved = graph.invoke({
                    "message": message,
                    "owner_approved": True,
                })
                print("\nAssistant:", saved.get("reply", "Order processing finished."))
            else:
                print("\nAssistant: Owner approval was not given. The order was not saved.")

if __name__ == "__main__":
    main()
