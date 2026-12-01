# Sweet Crumbs Home Bakery - Day 7

## Project structure
- `app.py` - command-line application
- `graph.py` - LangGraph workflow with FAQ and order specialist paths
- `tools.py` - menu, FAQ and approved-order storage helpers
- `data/bakery_menu.csv` - sample menu data loaded by the application
- `tests/test_tools.py` - unit tests for menu and pricing helpers
- `requirements.txt` - dependencies
- `.gitignore` - local environment and generated-file exclusions

## Setup
From this folder, install dependencies:

```bash
pip install -r requirements.txt
```

Set the `GROQ_API_KEY` environment variable before running the assistant.

## Run
```bash
python app.py
```

## Run tests
```bash
pytest -q
```

## Workflow
Customer messages are classified as FAQ, order or other. FAQ messages go to the FAQ specialist. Order messages are prepared by the order specialist and require owner approval before being saved to a CSV file.

**Note:** Menu prices, opening hours and FAQ entries are sample project data, not verified live bakery policies.
