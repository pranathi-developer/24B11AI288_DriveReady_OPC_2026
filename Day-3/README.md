# Day 3 - Sweet Crumbs: LangChain Conversation and Evaluation

## Goal
Use LangChain prompt templates and output parsing, preserve conversation history, create CSV test cases and demonstrate a basic agent.

## Google Colab
```python
!pip install -q langchain langchain-groq
```
Add `GROQ_API_KEY` in Colab Secrets and enable notebook access. Upload `task.py` and run `%run /content/task.py`.

## Concepts
- ChatGroq
- ChatPromptTemplate and MessagesPlaceholder
- String output parser
- Conversation history
- CSV test dataset and keyword-match evaluation
- Basic LangChain agent

## Expected result
The script prints a short conversation, creates `sweet_crumbs_test.csv`, displays evaluation checks and runs an agent demonstration.

## File
- `task.py`

The evaluation is a simple keyword check, not a full measure of response quality.
