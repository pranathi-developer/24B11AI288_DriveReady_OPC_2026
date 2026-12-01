# Day 4 - Sweet Crumbs: Tools, Pydantic and Google Sheets

## Goal
Add tools to calculate prices, check opening hours and save validated orders.

## Sample menu
- Plum cake: Rs 500
- Chocolate cake: Rs 650
- Cupcake: Rs 80

Sample hours: Monday-Saturday 9 AM-8 PM; Sunday 10 AM-6 PM.

## Google Colab
```python
!pip install -q langchain langchain-groq gspread pydantic google-auth
```
Add `GROQ_API_KEY` in Colab Secrets. Upload `task.py` and run `%run /content/task.py`.

The script requests Google authentication and opens or creates `Sweet Crumbs Orders`. If Sheets access is unavailable, it saves orders to `sweet_crumbs_orders.csv`.

## Tools
- `get_price`
- `is_open`
- `log_order`

## Validation
Pydantic checks the customer name, supported menu item, positive quantity and pickup date. The assistant must read the order details and total back and receive clear customer confirmation before saving.

## File
- `task.py`

All menu prices and hours are sample training values.
