# Day 2 - Sweet Crumbs: Intent Classification and Chat History

## Goal
Extend the Day-1 assistant with intent classification, order-detail extraction, a timing decorator and short-term conversation history.

## Google Colab
```python
!pip install -q openai ipywidgets
```
Add `GROQ_API_KEY` in Colab Secrets and enable notebook access. Upload `task.py` and run `%run /content/task.py`.

## Concepts
- Classifying menu, hours, order, policy and other messages
- Extracting order details as JSON without guessing missing values
- Decorators and execution-time measurement
- Bounded chat history
- Optional ipywidgets chat interface

## Expected result
The program prints a classified intent, extracted order fields and sample conversation responses. If ipywidgets is available, it also displays a chat interface.

## File
- `task.py`

History is temporary and clears when the runtime restarts. Per-customer checkpoint memory is introduced in Day 5.
