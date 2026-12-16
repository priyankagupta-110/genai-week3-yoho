import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
groq_url = "".join(["https://", "api.", "groq.", "com/openai/v1"])
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=groq_url)

MODEL_NAME = "openai/gpt-oss-20b"

def load_prompt(name, version, **kwargs):
    filepath = os.path.join("prompts", f"{name}_{version}.txt")
    with open(filepath, "r", encoding="utf-8") as f:
        template = f.read()
    return template.format(**kwargs)

def run_with_version(version, ticket):
    prompt_text = load_prompt("classifier", version, ticket=ticket)
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=0,
        messages=[{"role": "user", "content": prompt_text}]
    )
    return response.choices[0].message.content.strip()

sample_tickets = [
    "I was charged twice",
    "App crashes on login",
    "Change my email address"
]

print("=== TASK 3: COMPARING PROMPT V1 VS V2 ===")
for t in sample_tickets:
    out_v1 = run_with_version("v1", t)
    time.sleep(1)
    out_v2 = run_with_version("v2", t)
    time.sleep(1)
    print(f"Ticket: '{t}'")
    print(f"  v1 output -> {out_v1}")
    print(f"  v2 output -> {out_v2}\n")
