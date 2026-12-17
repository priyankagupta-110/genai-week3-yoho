import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
groq_url = "".join(["https://", "api.", "groq.", "com/openai/v1"])
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=groq_url)

MODEL_NAME = "openai/gpt-oss-20b"

# 1. Customer dictionary & Python tool function
CUSTOMERS = {
    1: {"id": 1, "name": "Aarav", "plan": "Basic", "city": "Bengaluru"},
    2: {"id": 2, "name": "Priya", "plan": "Premium", "city": "Chennai"},
    3: {"id": 3, "name": "Rohan", "plan": "Enterprise", "city": "Mumbai"}
}

def get_customer(customer_id: int):
    return CUSTOMERS.get(customer_id, {"error": f"Customer {customer_id} not found"})

# 2. JSON Schema describing the tool
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Retrieve customer details (id, name, plan, city) using their customer_id.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "The unique numeric ID of the customer"
                    }
                },
                "required": ["customer_id"]
            }
        }
    }
]

# 3. Send user message with tool schema
messages = [{"role": "user", "content": "Tell me the plan of customer 2"}]

response = client.chat.completions.create(
    model=MODEL_NAME,
    temperature=0,
    messages=messages,
    tools=tools,
    tool_choice="auto"
)

assistant_msg = response.choices[0].message

# 4. Detect tool call, execute Python function, and send result back
if assistant_msg.tool_calls:
    messages.append(assistant_msg)
    for tool_call in assistant_msg.tool_calls:
        func_name = tool_call.function.name
        func_args = json.loads(tool_call.function.arguments)
        
        print(f"Tool called: {func_name}({json.dumps(func_args)})")
        
        if func_name == "get_customer":
            result = get_customer(**func_args)
            
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result)
        })

    # 5. Get final natural-language response
    final_response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=0,
        messages=messages
    )
    print(f"Final: {final_response.choices[0].message.content.strip()}")
