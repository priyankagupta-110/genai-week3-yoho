import os
import time
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, APITimeoutError

# 1. Load GROQ_API_KEY from .env
load_dotenv()

groq_url = "".join(["https://", "api.", "groq.", "com/openai/v1"])
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url=groq_url
)

MODEL_NAME = client.models.list().data[0].id
print(f"Using model: {MODEL_NAME}\n")

# 2. Function with try/except error handling and 1 retry
def ask_llm(prompt, system_prompt="You are a helpful assistant.", temperature=0):
    for attempt in range(2):  # 1 initial try + 1 retry
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                timeout=10.0
            )
            answer = response.choices[0].message.content.strip()
            in_tokens = response.usage.prompt_tokens
            out_tokens = response.usage.completion_tokens
            return answer, in_tokens, out_tokens

        except (RateLimitError, APITimeoutError) as e:
            print(f"API Error ({e}). Retrying once in 2 seconds...")
            time.sleep(2)
        except Exception as e:
            print(f"Unexpected error: {e}")
            break
    return "Error: Failed to get response", 0, 0

# --- PART 1: Ask 3 Questions & Print Token Usage ---
print("=== TASK 1: FIRST LLM API CALL ===")
questions = [
    "What is RAG in one line?",
    "What is an LLM token in one line?",
    "Why use temperature 0 for classification?"
]

total_in, total_out = 0, 0

for q in questions:
    ans, in_tok, out_tok = ask_llm(q, temperature=0)
    total_in += in_tok
    total_out += out_tok
    print(f"Q: {q}")
    print(f"A: {ans}")
    print(f"Tokens -> input: {in_tok}, output: {out_tok}\n")

print(f"Usage Summary -> Total Input: {total_in}, Total Output: {total_out}\n")

# --- PART 2: System Prompt Anatomy (All 6 Parts) ---
print("=== TASK 2: SYSTEM PROMPT ANATOMY ===")

system_prompt_6_parts = """
Role: You are an expert customer support triage assistant.
Context: Users submit short support tickets for a SaaS web application.
Task: Classify the incoming ticket into exactly one category: Billing, Technical, or Account.
Output format: Return ONLY the category name. Do not add punctuation or extra words.
Constraints: Only use the three allowed categories. Never guess outside them.
Examples:
Ticket: "My credit card declined" -> Billing
Ticket: "The dashboard won't load" -> Technical
"""

tickets = [
    "I was charged twice",
    "App crashes on login",
    "Change my email address",
    "Invoice not received",
    "Cannot upload files"
]

for ticket in tickets:
    category, _, _ = ask_llm(ticket, system_prompt=system_prompt_6_parts, temperature=0)
    print(f"{ticket} -> {category}")
