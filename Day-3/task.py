"""Day 3 - Sweet Crumbs: LangChain Conversation and Evaluation.
Colab install cell: !pip install -q langchain langchain-groq
"""
import csv
from pathlib import Path
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
from langchain.agents import create_agent

def get_api_key():
    import os
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        try:
            from google.colab import userdata
            key = userdata.get("GROQ_API_KEY")
        except Exception:
            key = None
    if not key:
        raise RuntimeError("Add GROQ_API_KEY in Colab Secrets and enable notebook access.")
    return key

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.3, api_key=get_api_key())
SYSTEM = """
You are Sweet Crumbs Home Bakery's assistant.
Sample menu: plum cake Rs 500, chocolate cake Rs 650, cupcake Rs 80.
Hours: Monday-Saturday 9 AM-8 PM; Sunday 10 AM-6 PM.
Regular orders need 24 hours' notice; photo cakes need 48 hours.
Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.
Do not invent stock, discounts or policies. Do not claim to save orders.
Reply in the customer's language.
"""
prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM), MessagesPlaceholder("history"), ("human", "{question}")
])
chain = prompt | llm | StrOutputParser()
history = []

def ask(question):
    if not question or not question.strip():
        return "Please enter a question."
    answer = chain.invoke({"history": history, "question": question.strip()})
    history.extend([HumanMessage(content=question), AIMessage(content=answer)])
    del history[:-10]
    return answer

TEST_CASES = [
    ("What is the price of a chocolate cake?", "650"),
    ("When are you open on Sunday?", "10 AM"),
    ("How much notice do photo cakes need?", "48 hours"),
    ("Which item contains nuts?", "plum cake"),
]

def create_test_file(path="sweet_crumbs_test.csv"):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["question", "expected_keyword"])
        writer.writerows(TEST_CASES)

def run_evaluation(path="sweet_crumbs_test.csv"):
    if not Path(path).exists():
        create_test_file(path)
    with open(path, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    passed = 0
    for row in rows:
        answer = chain.invoke({"history": [], "question": row["question"]})
        ok = row["expected_keyword"].lower() in answer.lower()
        passed += int(ok)
        print(("PASS" if ok else "CHECK"), row["question"], "->", answer[:120])
    rate = (passed / len(rows) * 100) if rows else 0
    print(f"Keyword checks matched: {passed}/{len(rows)} ({rate:.0f}%)")
    return rate

def agent_demo():
    basic_agent = create_agent(model=llm, tools=[], system_prompt=SYSTEM)
    result = basic_agent.invoke({"messages": [{
        "role": "user", "content": "What is the price of 2 cupcakes?"
    }]})
    print(result["messages"][-1].content)

if __name__ == "__main__":
    print("Assistant:", ask("I need two chocolate cakes. What is the price?"))
    print("Assistant:", ask("Are you open on Sunday?"))
    create_test_file()
    run_evaluation()
    print("--- Basic LangChain agent demo ---")
    agent_demo()
