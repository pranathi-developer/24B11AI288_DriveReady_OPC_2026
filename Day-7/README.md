# Day 7 - Sweet Crumbs Multi-Agent Workflow

## Topic
Two specialist agents with an owner-approval step before saving an order.

## Files
- `task.ipynb` - Google Colab notebook containing installation, Groq API setup, the FAQ and order specialist agents, and the LangGraph workflow.

## Features
- FAQ specialist for menu, prices, opening hours and sample bakery FAQs.
- Order specialist to help prepare an order and calculate its price.
- Structured extraction of customer name, item, quantity, pickup date and eggless preference.
- Owner approval step before saving a complete order.
- Approved orders are written to `sweet_crumbs_orders_day7.csv`.
- If approval is not provided, the order is not saved.

## Run in Google Colab
1. Open `task.ipynb` in Google Colab.
2. Run the library installation cell.
3. Add `GROQ_API_KEY` in Colab Secrets and enable notebook access.
4. Run the remaining cells from top to bottom.
5. Try the FAQ and order examples.

## Important
The menu, opening hours and FAQ entries are sample project data for this learning project, not verified live bakery policies. Confirm real prices and policies with the bakery owner. An order is saved only when the owner explicitly types `APPROVE` at the approval prompt.
