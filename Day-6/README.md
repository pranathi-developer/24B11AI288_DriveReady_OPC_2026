# Day 6 - Workflows, Planning and LangGraph

## Project
**Sweet Crumbs Home Bakery AI Agent**

Day 6 extends the Day-5 bakery assistant by organizing it into a workflow using **LangGraph**. Instead of sending every message to one agent, the workflow first classifies the message and routes it to the correct handler.

The three routes are:

- **Order:** sends cake-order requests to a focused order agent.
- **FAQ:** sends questions about prices, opening hours and policies to a focused FAQ agent.
- **Other:** handles greetings and unrelated messages with a simple response.

## Folder structure

```text
24B11AI288_DriveReady_OPC_2026/
└── Day-6/
    ├── task.py
    └── README.md
```

## Requirements

- Python 3.10+
- Groq API key
- Google Colab or a local Python environment
- Day-5 concepts and tools: `get_price`, `is_open`, `log_order`, and `search_faq`
- Optional Google Sheets connection for saving orders

## Install packages

In Google Colab:

```python
!pip install -q langchain langchain-groq langgraph chromadb pydantic gspread typing-extensions
```

## Configure the Groq API key

In Google Colab:

1. Open the **Secrets** panel.
2. Add a secret named `GROQ_API_KEY`.
3. Paste your Groq API key in the value field.
4. Enable notebook access for the secret.

The script also accepts `GROQ_API_KEY` as an environment variable.

## Run

Run `task.py` after installing the packages and configuring the API key. The code includes the bakery menu, tools and FAQ knowledge from the earlier tasks, then builds the Day-6 LangGraph workflow.

The demonstration tests:

1. An FAQ question.
2. A cake-order request.
3. A greeting or unrelated message.

In Google Colab or Jupyter, the script also attempts to display the graph diagram. If diagram rendering is unavailable, it prints the Mermaid graph text instead.

## How the workflow works

1. The customer message enters the graph through `START`.
2. The `classify` node uses structured output to identify `order`, `faq` or `other`.
3. The `route` function reads the intent from the shared state.
4. A conditional edge sends the message to the matching node.
5. The selected node creates a reply and the graph reaches `END`.

## Important LangGraph concepts

| Concept | Meaning |
|---|---|
| Workflow | A fixed sequence of steps controlled by code |
| Agent | A model that can choose how to handle a task and which available tools to use |
| Planning | Breaking a larger request into steps; Day 6 introduces Chain-of-Thought, ReAct and Plan-and-Execute |
| `StateGraph` | Creates a graph that passes shared state between nodes |
| State | A shared dictionary containing values such as `message`, `intent` and `reply` |
| Node | A Python function that reads state and returns updates |
| Edge | A connection that determines which node runs next |
| Conditional edge | Uses a routing function to select the next node |
| `START` and `END` | Mark the beginning and end of the graph |
| `compile()` | Builds the graph so it can be invoked or streamed |
| `invoke()` | Runs the graph and returns the final state |
| `stream()` | Shows updates as individual graph steps run |

## Safety and design notes

- The FAQ agent receives only `search_faq`, `get_price` and `is_open`; it does not receive `log_order` because it should not save orders.
- The order agent receives `get_price` and `log_order` only.
- The order agent is instructed to collect the customer's name, item, quantity and pickup date, read the details back, and get clear confirmation before saving.
- The workflow routes messages; the focused agents handle the work inside each route.
- The sample bakery policies and prices are training data. Verify real business information before using this design in an actual business.

## Your Day-6 practice

- Draw your own business workflow and mark each decision point.
- Identify the state keys required by your workflow.
- Create at least three nodes and one conditional edge.
- Test every route with a sample message.
- Compare the graph diagram with your paper workflow and inspect the streamed output.

## Expected outcome

By the end of Day 6, the Sweet Crumbs assistant should classify incoming messages, route them through a LangGraph workflow, use focused agents for FAQs and orders, handle other messages separately, and show the graph's execution path through streaming.
