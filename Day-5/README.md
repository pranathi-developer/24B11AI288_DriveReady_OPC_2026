

## Requirements

- Python 3.10+
- Groq API key
- Google Colab is recommended for the workshop workflow
- Optional: Google account access to the `Sweet Crumbs Orders` Google Sheet

## Install packages

In a Google Colab cell:

```python
!pip install -q langchain langchain-groq langgraph chromadb pydantic gspread
```

## Configure the Groq API key

In Google Colab:

1. Open the **Secrets** panel.
2. Add a secret named `GROQ_API_KEY`.
3. Paste your Groq API key into its value field.
4. Enable notebook access for the secret.

The script also accepts `GROQ_API_KEY` as an environment variable.

## Optional Google Sheets order logging

By default, orders are saved in the local `ORDERS` list for this exercise.

To use the Day-4 Google Sheets workflow:

1. Make sure a Google Sheet named `Sweet Crumbs Orders` exists.
2. Set `ENABLE_GOOGLE_SHEETS=1` in the environment before running the script.
3. Run in Google Colab and complete Google account authentication when prompted.
4. The script creates the header row if the sheet is empty.

Expected columns:

`Customer Name | Item | Quantity | Pickup Date | Eggless | Total Price`

## Run

Run `task.py` after installing the packages and configuring the API key.

The demonstration creates two separate conversations:

- `ravi`
- `sravani`

The same `thread_id` continues a conversation. A different `thread_id` keeps another customer's conversation separate.

To run the FAQ test questions, uncomment this line at the bottom of `task.py`:

```python
run_manual_tests()
```

## Day-5 FAQ knowledge

The ChromaDB collection contains 12 policy facts:

1. Delivery
2. Payment
3. Cancellation
4. Photo cake notice
5. Regular order notice
6. Eggless options
7. Allergens
8. Cake storage
9. Cake message
10. Candles
11. Bulk discounts
12. Pickup hours

The agent should use `search_faq` for policy questions. If the retrieved facts do not answer a question, it should say that it will check with the owner instead of inventing a policy.

## Important concepts

| Concept | Meaning |
|---|---|
| Conversation memory | Earlier messages in the same chat |
| `InMemorySaver` | Keeps conversation state while the runtime is running |
| `thread_id` | Identifies one conversation |
| Embedding | Converts text meaning into numerical vectors |
| ChromaDB | Stores and searches text using vector similarity |
| Chunking | Splits knowledge into smaller meaningful pieces |
| RAG | Retrieval-Augmented Generation: retrieve, add context, then generate |

## Limitations

- `InMemorySaver` is temporary. Restarting the Colab runtime clears conversation memory.
- `chromadb.Client()` is in-memory in this task. The FAQ collection is recreated when the script runs.
- The bakery policies are sample case-study data. Replace them with verified business policies for a real deployment.
- Similarity search returns relevant text, but it does not guarantee that every retrieved result is correct. The agent is instructed to answer only from the retrieved facts.

## Expected outcome

By the end of Day 5, the single Sweet Crumbs agent should be able to:

- Answer price questions with `get_price`.
- Answer opening-hour questions with `is_open`.
- Save validated orders with `log_order`.
- Retrieve policy information with `search_faq`.
- Remember earlier messages in the same customer thread.
- Keep two customers' conversation histories separate.
- Avoid guessing when the FAQ knowledge does not contain an answer.
