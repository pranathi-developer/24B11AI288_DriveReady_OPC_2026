# Day 6 - Sweet Crumbs: Workflows, Planning and LangGraph

## Goal
Build a LangGraph workflow that routes each customer message to an FAQ agent, order agent or general response node.

## Google Colab
```python
!pip install -q langchain langchain-groq langgraph chromadb pydantic typing-extensions
```
Add `GROQ_API_KEY` in Colab Secrets. Upload `task.py` and run `%run /content/task.py`.

## Routes
- **FAQ:** menu, price, opening-hours and bakery policy questions.
- **Order:** cake purchase and booking requests.
- **Other:** greetings and unrelated messages.

## Concepts
- StateGraph and shared state
- Nodes and edges
- Conditional routing
- Specialist agents
- Graph invocation and streaming
- Reuse of the Day-5 ChromaDB FAQ collection

## How it works
1. The customer message enters the graph.
2. The classifier selects `faq`, `order` or `other`.
3. A conditional edge routes to the matching node.
4. The specialist agent or fixed-response node creates the reply.
5. The graph returns the result.

The order agent must collect the name, item, quantity and pickup date, calculate the total, read the details back and receive clear confirmation before saving the order.

## Day 7 connection
Day 6 has separate FAQ and order paths. Day 7 can add a distinct owner-approval step before saving an order.

## File
- `task.py`

Menu and policy information are sample training data. The FAQ store is in-memory for this exercise.
