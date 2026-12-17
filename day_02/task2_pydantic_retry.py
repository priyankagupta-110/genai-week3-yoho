import os
import time
from datetime import date
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
groq_url = "".join(["https://", "api.", "groq.", "com/openai/v1"])
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=groq_url)

MODEL_NAME = "openai/gpt-oss-20b"

# 1. Pydantic Model with strict types and constraints
class Invoice(BaseModel):
    invoice_number: str
    vendor: str
    date: date
    amount: float = Field(..., gt=0, description="Amount must be strictly greater than 0")
    gst_percent: float = Field(..., ge=0, le=28, description="GST must be between 0 and 28")

# 2. Extract function with up to 3 validation retries
def extract_invoice(text, max_retries=3):
    schema_hint = '{"invoice_number": "INV-204", "vendor": "Sri Traders", "date": "2026-03-12", "amount": 45000.0, "gst_percent": 18}'
    messages = [
        {
            "role": "system",
            "content": (
                "Extract invoice details into valid JSON matching this schema: "
                f"{schema_hint}. Extract numbers strictly as written in the text."
            )
        },
        {"role": "user", "content": text}
    ]

    for attempt in range(1, max_retries + 1):
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0,
            response_format={"type": "json_object"},
            messages=messages
        )
        raw_json = response.choices[0].message.content.strip()

        try:
            invoice_obj = Invoice.model_validate_json(raw_json)
            print(f"Attempt {attempt}: success")
            return invoice_obj, attempt
        except ValidationError as e:
            err_msg = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in e.errors()])
            print(f"Attempt {attempt}: validation error ({err_msg})")
            messages.append({"role": "assistant", "content": raw_json})
            messages.append({
                "role": "user",
                "content": (
                    f"Validation failed with error: {err_msg}. "
                    "Please fix the invalid field (for example, convert negative/refund amounts to positive magnitude and cap GST within 0-28) and return valid JSON."
                )
            })
        time.sleep(1)

    print("Failure: Could not extract a valid invoice after 3 attempts.")
    return None, 0

# --- TEST 1: Deliberately confusing invoice text to demonstrate retry log ---
print("=== TASK 2A: RETRY LOG ON CONFUSING INVOICE ===")
confusing_text = "Credit adjustment note INV-999 from Sri Traders dated 12 March 2026 for Rs. -45000 (entered as negative by mistake) with 18% GST"
result, _ = extract_invoice(confusing_text)
if result:
    print(repr(result))

# --- TEST 2: Graceful failure after 3 failed attempts ---
print("\n=== TASK 2B: GRACEFUL FAILURE AFTER 3 ATTEMPTS ===")
impossible_text = "Corrupted receipt with no vendor, invalid date 2026-99-99, amount 0, GST 95%"
extract_invoice(impossible_text)

# --- BONUS CHALLENGE: Attempt Summary Table across 5 samples ---
print("\n=== BONUS CHALLENGE: 5 SAMPLES ATTEMPT TABLE ===")
samples = [
    "Invoice INV-204 from Sri Traders dated 12 March 2026 for Rs. 45,000 including 18% GST",
    "Bill INV-309 from Apex Electronics dated 2026-04-05 for Rs. -12500 (fix sign) with 12% GST",
    "Invoice INV-512 from GreenLeaf Foods dated 18 May 2026 for Rs. 8,400 with 5% GST",
    "Invoice INV-618 from Metro Logistics dated 02 June 2026 for Rs. 92,000 with 18% GST",
    "Invoice INV-725 from CloudNet Services dated 15 July 2026 for Rs. 30,000 with 28% GST"
]

counts = {1: 0, 2: 0, 3: 0, "Failed": 0}
for s in samples:
    _, passed_attempt = extract_invoice(s)
    if passed_attempt in counts:
        counts[passed_attempt] += 1
    else:
        counts["Failed"] += 1

print("\n| Attempt | Invoices Passed |")
print("| :--- | :--- |")
print(f"| Attempt 1 | {counts[1]} |")
print(f"| Attempt 2 | {counts[2]} |")
print(f"| Attempt 3 | {counts[3]} |")
print(f"| Failed | {counts['Failed']} |")
