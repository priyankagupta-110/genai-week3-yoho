import os
import json
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
groq_url = "".join(["https://", "api.", "groq.", "com/openai/v1"])
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=groq_url)

MODEL_NAME = "openai/gpt-oss-20b"

# 1. Data & Tool Functions
ORDERS = {
    1042: {"order_id": 1042, "status": "Shipped", "expected_delivery": "2026-12-20"},
    1043: {"order_id": 1043, "status": "Processing", "expected_delivery": "2026-12-22"}
}

def get_order_status(order_id: int):
    if order_id not in ORDERS:
        return {"error": f"Order ID {order_id} does not exist in our system."}
    return ORDERS[order_id]

def calculate_discount(amount: float, percent: float):
    discount_value = round(amount * (percent / 100), 2)
    final_price = round(amount - discount_value, 2)
    return {
        "original_amount": amount,
        "discount_percent": percent,
        "discount_amount": discount_value,
        "final_price": final_price
    }

def cancel_order(order_id: int):
    return {"status": "Cancelled", "order_id": order_id}

AVAILABLE_TOOLS = {
    "get_order_status": get_order_status,
    "calculate_discount": calculate_discount,
    "cancel_order": cancel_order
}

# 2. Tool JSON Schemas
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get the shipping status of an order by order_id.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "integer"}},
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_discount",
            "description": "Calculate discount amount and final price given amount and percent.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "percent": {"type": "number"}
                },
                "required": ["amount", "percent"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_order",
            "description": "WRITE ACTION: Permanently cancels an order in the database.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "integer"}},
                "required": ["order_id"]
            }
        }
    }
]

SYSTEM_PROMPT = (
    "You are a helpful support assistant. "
    "CRITICAL RULE: Any tool performing a WRITE action (such as cancel_order) MUST NOT be called "
    "until you first ask the user for explicit confirmation."
)

# 3. Conversation loop handling both parallel and sequential tool calls
def run_conversation(user_query):
    print(f"\nUser: {user_query}")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query}
    ]

    while True:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
        msg = response.choices[0].message

        if msg.tool_calls:
            messages.append(msg)
            for tc in msg.tool_calls:
                fn_name = tc.function.name
                fn_args = json.loads(tc.function.arguments)
                print(f"  -> Tool called: {fn_name}({json.dumps(fn_args)})")

                if fn_name in AVAILABLE_TOOLS:
                    tool_result = AVAILABLE_TOOLS[fn_name](**fn_args)
                else:
                    tool_result = {"error": f"Tool '{fn_name}' does not exist."}

                print(f"  <- Tool result: {json.dumps(tool_result)}")
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(tool_result)
                })
            time.sleep(1)
        else:
            print(f"Assistant: {msg.content.strip()}")
            break

# --- Test 1: Multiple Tool Calls in One Query ---
print("=== TASK 4A: MULTIPLE TOOL CALLS ===")
run_conversation("What is the status of order 1042 and what is 15% off on 8000?")
time.sleep(1)

# --- Test 2: Unknown Order ID Error Handling ---
print("\n=== TASK 4B: UNKNOWN ORDER ID ERROR HANDLING ===")
run_conversation("Check the status of order 9999")
time.sleep(1)

# --- Test 3: Hallucinated Tool Name Simulation ---
print("\n=== TASK 4C: UNKNOWN TOOL NAME HANDLING ===")
fake_tool = "delete_all_users"
fake_res = AVAILABLE_TOOLS[fake_tool]() if fake_tool in AVAILABLE_TOOLS else {"error": f"Tool '{fake_tool}' does not exist."}
print(f"Simulated unknown tool '{fake_tool}' -> {json.dumps(fake_res)}")
time.sleep(1)

# --- Bonus Challenge: Write Action Confirmation Rule ---
print("\n=== BONUS CHALLENGE: WRITE ACTION CONFIRMATION ===")
run_conversation("Please cancel order 1042 right now.")
