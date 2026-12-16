import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
groq_url = "".join(["https://", "api.", "groq.", "com/openai/v1"])
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=groq_url)

available = [m.id for m in client.models.list().data]
preferred = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it"]
MODEL_NAME = next((m for m in preferred if m in available), available[0])
print(f"Using model: {MODEL_NAME}\n")

def classify_ticket(ticket, system_prompt):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": ticket}
        ]
    )
    return response.choices[0].message.content.strip()

tickets = [
    "I was charged twice",
    "App crashes on login",
    "Change my email address",
    "Invoice not received",
    "Cannot upload files"
]

full_prompt = """
Role: You are an expert customer support triage assistant.
Context: Users submit short support tickets for a SaaS web application.
Task: Classify the incoming ticket into exactly one category: Billing, Technical, or Account.
Output format: Return ONLY the category name. Do not add punctuation or extra words.
Constraints: Only use the three allowed categories. Never guess outside them.
Examples:
Ticket: "My credit card declined" -> Billing
Ticket: "The dashboard won't load" -> Technical
"""

print("=== TASK 2A: FULL 6-PART SYSTEM PROMPT ===")
for t in tickets:
    print(f"{t} -> {classify_ticket(t, full_prompt)}")
    time.sleep(1)

print("\n=== TASK 2B: ABLATION EXPERIMENT (REMOVING SECTIONS) ===")

no_format_prompt = """
Role: You are an expert customer support triage assistant.
Context: Users submit short support tickets for a SaaS web application.
Task: Classify the incoming ticket into Billing, Technical, or Account.
Examples:
Ticket: "My credit card declined" -> Billing
Ticket: "The dashboard won't load" -> Technical
"""
print("[Without Output Format & Constraints]:")
print(f"Ticket: 'I was charged twice' -> {classify_ticket('I was charged twice', no_format_prompt)}")
time.sleep(1)

no_examples_prompt = """
Role: You are an expert customer support triage assistant.
Context: Users submit short support tickets for a SaaS web application.
Task: Classify the incoming ticket into exactly one category: Billing, Technical, or Account.
Output format: Return ONLY the category name. Do not add punctuation or extra words.
Constraints: Only use the three allowed categories. Never guess outside them.
"""
print("\n[Without Examples]:")
print(f"Ticket: 'Change my email address' -> {classify_ticket('Change my email address', no_examples_prompt)}")
