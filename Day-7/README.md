# Day 7 - Sweet Crumbs Multi-Agent Workflow

## Topic
Two specialist agents (FAQ and Order) connected through a LangGraph workflow, with explicit owner approval before an order is saved.

## Project files
The Python application is in `Sweet_Crumb_Bakery/`:
- `app.py` - command-line application entry point
- `graph.py` - classifier, FAQ specialist, order specialist and approval workflow
- `tools.py` - sample menu, opening hours, FAQ data, price helper and CSV order storage
- `requirements.txt` - Python dependencies
- `.gitignore` - ignores local secrets, virtual environments and generated order data

The `task.ipynb` file is also provided as a Google Colab learning notebook.

## Run in Google Colab
1. Open `task.ipynb` in Google Colab.
2. Run the install cell and add `GROQ_API_KEY` in Colab Secrets.
3. Run the notebook cells from top to bottom.

## Run the Python application
1. Install dependencies: `pip install -r Sweet_Crumb_Bakery/requirements.txt`
2. Set the `GROQ_API_KEY` environment variable.
3. Run: `python Sweet_Crumb_Bakery/app.py`

## Workflow
1. Classify the customer message as FAQ, order or other.
2. Route FAQ questions to the FAQ specialist.
3. Route order requests to the Order specialist and extract only details the customer provided.
4. Ask the owner to type `APPROVE` before saving a complete order.
5. Save approved orders to `sweet_crumbs_orders_day7.csv`; otherwise, do not save.

## Important
The menu, prices, opening hours and FAQ entries are sample project data for this learning project, not verified live bakery policies. Confirm real prices and policies with the bakery owner. Never place a real order based only on this demo.
