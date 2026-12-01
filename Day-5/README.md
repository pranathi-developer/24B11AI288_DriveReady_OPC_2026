# Day 5 - Sweet Crumbs: Conversation Memory and RAG

## Goal
Add a ChromaDB FAQ knowledge base and per-customer conversation memory.

## Google Colab
```python
!pip install -q langchain langchain-groq langgraph chromadb pydantic
```
Add `GROQ_API_KEY` in Colab Secrets. Upload `task.py` and run `%run /content/task.py`.

## Concepts
- Retrieval-Augmented Generation (RAG)
- Embeddings and semantic retrieval
- ChromaDB collection and FAQ search tool
- LangGraph `InMemorySaver`
- Separate customer threads using `thread_id`

## FAQ facts
Sample policies cover delivery, payment, cancellation, notice periods, eggless cakes, allergens, storage, cake messages, candles, discounts and pickup hours.

## Expected result
The assistant retrieves policy facts, uses tools for menu prices and hours, saves confirmed orders to `sweet_crumbs_orders.csv`, and keeps separate histories for Ravi and Sravani.

## Limitations
Conversation memory and the ChromaDB client are in-memory and reset when the runtime restarts. The FAQ content is sample project data. Retrieval may return imperfect matches, so the assistant should check with the owner when facts are insufficient.

## File
- `task.py`
