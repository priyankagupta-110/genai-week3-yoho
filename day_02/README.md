# GenAI Application Development — Week 3, Day 2

This folder contains the complete implementation for **JSON Extraction, JSON Mode, Pydantic Validation with Retry, and Multi-Tool Calling**.

## ?? Project Structure (`day_02/`)
- `task1_json_extraction.py` — **Task 1:** Extracting structured invoice JSON from 5 texts using `response_format={"type": "json_object"}` and `json.loads()`, plus checking cleaning needed without JSON mode (`0/5`).
- `task2_pydantic_retry.py` — **Task 2:** Pydantic `Invoice` model validation (`amount > 0`, `0 <= gst_percent <= 28`, valid `date`) with up to 3 error-feedback retries + Bonus Challenge attempt summary table.
- `task3_first_tool_call.py` — **Task 3:** Defining `get_customer(customer_id)` JSON schema, executing tool calls, and generating a final natural-language answer.
- `task4_multi_tools.py` — **Task 4:** Multi-tool execution (`get_order_status`, `calculate_discount`), unknown order/tool error handling, and Bonus Challenge write-action confirmation rule.

## ?? How to Run
```bash
pip install openai python-dotenv pydantic
python task1_json_extraction.py
python task2_pydantic_retry.py
python task3_first_tool_call.py
python task4_multi_tools.py
```

## ?? Key Results & Observations
- **JSON Mode vs. Raw Output:** All 5 invoice strings parsed cleanly via `json.loads()` with exact ISO dates (`YYYY-MM-DD`) and numeric fields.
- **Pydantic Retry Feedback:** When invalid date/amount/GST values triggered a `ValidationError` on Attempt 1, feeding the exact field errors back to the model allowed it to self-correct and pass on Attempt 2.
- **Multi-Tool & Safety Guardrails:** Sequential tool calls resolved both order status (`#1042`) and discount calculation (`15%` off `8000` = `6800`) in one turn, while the write-action guardrail prevented `cancel_order` from running without explicit user confirmation.
