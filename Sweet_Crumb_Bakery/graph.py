"""LangGraph workflow with separate FAQ and order specialist agents."""
import os
from typing import Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from tools import MENU, HOURS, FAQS, get_price, get_faq_context, save_order

class OrderDraft(BaseModel):
    customer_name: Optional[str] = Field(default=None)
    item: Optional[str] = Field(default=None)
    quantity: Optional[int] = Field(default=None)
    pickup_date: Optional[str] = Field(default=None)
    eggless: Optional[bool] = Field(default=None)

class BakeryState(TypedDict, total=False):
    message: str
    intent: str
    reply: str
    order_data: dict
    owner_approved: bool
    needs_owner_approval: bool

def build_graph():
    if not os.getenv("GROQ_API_KEY"):
        raise ValueError("Set GROQ_API_KEY before starting the assistant.")
    llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"), temperature=0.2)

    def classify(state: BakeryState):
        response = llm.invoke(
            "Classify the customer message as exactly faq, order, or other. "
            "Use order for preparing or placing a purchase; faq for menu, price, hours or policy. "
            "Return only one label. Message: " + state["message"]
        )
        label = str(response.content).strip().lower()
        intent = "order" if "order" in label else "faq" if "faq" in label else "other"
        return {"intent": intent}

    def faq_specialist(state: BakeryState):
        context = get_faq_context(state["message"])
        prompt = (
            "You are the Sweet Crumbs FAQ specialist. Answer using only the sample information below. "
            "Do not invent policies. State when information needs owner confirmation. Reply in the customer's language.\n\n"
            f"{context}\n\nCustomer question: {state['message']}"
        )
        answer = llm.invoke(prompt)
        return {"reply": str(answer.content)}

    def order_specialist(state: BakeryState):
        extractor = llm.with_structured_output(OrderDraft)
        draft = extractor.invoke(
            "Extract only order details explicitly stated in this message. Use null for missing fields. "
            "Valid menu items: plum cake, chocolate cake, cupcake. "
            "Fields: customer_name, item, quantity, pickup_date, eggless.\n"
            + state["message"]
        )
        data = draft.model_dump()
        if data.get("item"):
            data["item"] = data["item"].strip().lower()
        missing = [key for key in ("customer_name", "item", "quantity", "pickup_date") if not data.get(key)]
        if data.get("item") and data["item"] not in MENU:
            missing.append("a valid menu item (plum cake, chocolate cake, cupcake)")
        if data.get("quantity") is not None and data["quantity"] < 1:
            missing.append("a quantity greater than zero")
        if missing:
            return {
                "order_data": data,
                "needs_owner_approval": False,
                "reply": "I can help prepare that order. Please provide: " + ", ".join(missing) + ".",
            }
        data["eggless"] = bool(data.get("eggless", False))
        data["total_rs"] = get_price(data["item"], data["quantity"])
        summary = (
            f"Order draft for {data['customer_name']}: {data['quantity']} {data['item']}(s), "
            f"pickup {data['pickup_date']}, eggless: {'yes' if data['eggless'] else 'no'}, "
            f"sample total: Rs {data['total_rs']}."
        )
        return {
            "order_data": data,
            "needs_owner_approval": True,
            "reply": summary + " This is only a draft; it has not been saved.",
        }

    def owner_approval(state: BakeryState):
        if not state.get("owner_approved", False):
            return {"reply": state.get("reply", "") + " Waiting for explicit owner approval; nothing has been saved."}
        return {"reply": "Owner approval received. Saving the order."}

    def save_order_node(state: BakeryState):
        if not state.get("owner_approved", False):
            return {"reply": "Order not saved because owner approval was not provided."}
        path = save_order(state["order_data"])
        return {"reply": f"Owner approved. Order saved to {path}."}

    builder = StateGraph(BakeryState)
    builder.add_node("classify", classify)
    builder.add_node("faq_specialist", faq_specialist)
    builder.add_node("order_specialist", order_specialist)
    builder.add_node("owner_approval", owner_approval)
    builder.add_node("save_order", save_order_node)
    builder.add_node("other", lambda state: {
        "reply": "Hello! I can help with Sweet Crumbs menu, prices, opening hours, FAQs and order preparation."
    })
    builder.add_edge(START, "classify")
    builder.add_conditional_edges("classify", lambda s: s["intent"], {
        "faq": "faq_specialist", "order": "order_specialist", "other": "other"
    })
    builder.add_edge("faq_specialist", END)
    builder.add_conditional_edges(
        "order_specialist",
        lambda s: "approval" if s.get("needs_owner_approval") else "finish",
        {"approval": "owner_approval", "finish": END},
    )
    builder.add_conditional_edges(
        "owner_approval",
        lambda s: "save" if s.get("owner_approved") else "finish",
        {"save": "save_order", "finish": END},
    )
    builder.add_edge("save_order", END)
    builder.add_edge("other", END)
    return builder.compile()
