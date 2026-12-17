import os
import json
import time
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load Groq API key
load_dotenv()
groq_url = "".join(["https://", "api.", "groq.", "com/openai/v1"])
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=groq_url)

MODEL_NAME = "openai/gpt-oss-20b"

# 2. Five sample invoice texts
invoices = [
    "Invoice INV-204 from Sri Traders dated 12 March 2026 for Rs. 45,000 including 18% GST",
    "Bill #INV-309 issued by Apex Electronics on 2026-04-05. Total amount: 12500 INR (GST 12%)",
    "Received invoice INV-512 from GreenLeaf Foods dated 18 May 2026 for Rs. 8,400 with 5% GST",
    "Metro Logistics invoice INV-618 dated 02 June 2026, billed amount Rs. 92,000 plus 18% GST",
    "Invoice INV-725 from CloudNet Services on 15 July 2026 for Rs. 30,000 including 28% GST"
]

schema_desc = '{"invoice_number": "string", "vendor": "string", "date": "YYYY-MM-DD", "amount": number, "gst_percent": number}'
base_prompt = (
    "Respond ONLY with valid JSON. No explanation. "
    f"Schema: {schema_desc} to extract invoice_number, vendor, date, amount, gst_percent.\n\n"
    "Invoice text: "
)

# --- PART A: Extract using JSON Mode ---
print("=== TASK 1A: JSON EXTRACTION WITH JSON MODE ===")
for inv in invoices:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": base_prompt + inv}]
    )
    raw_output = response.choices[0].message.content.strip()
    parsed = json.loads(raw_output)
    print(json.dumps(parsed))
    time.sleep(1)

# --- PART B: Compare WITHOUT JSON Mode ---
print("\n=== TASK 1B: CHECKING CLEANING NEEDED WITHOUT JSON MODE ===")
needs_cleaning_count = 0

for idx, inv in enumerate(invoices, start=1):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=0,
        messages=[{"role": "user", "content": base_prompt + inv}]
    )
    raw = response.choices[0].message.content.strip()
    try:
        json.loads(raw)
        print(f"Invoice #{idx}: Clean JSON")
    except json.JSONDecodeError:
        needs_cleaning_count += 1
        print(f"Invoice #{idx}: Needed cleaning (markdown fences or extra text detected)")
    time.sleep(1)

print(f"\nSummary: {needs_cleaning_count}/{len(invoices)} outputs needed cleaning without JSON mode.")
