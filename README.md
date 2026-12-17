GenAI Application Development — Week 3, Day 1

This folder contains the complete implementation for LLM API Integration, System Prompt Anatomy, Prompts-as-Code Versioning, and Golden Dataset Evaluation.

📁 Folder Structure

Show Code
Download diagram SVG

⚙️ Setup & Installation

1. Install required dependencies:bash
pip install openai python-dotenv
Use code with caution.
2. Configure environment variables:
Create a .env file inside day_01/ (ignored by Git via .gitignore) and add your API key:env
GROQ_API_KEY=your_api_key_here
Use code with caution.

📋 Task-by-Task Breakdown & Solutions


Task 1: First LLM API Call & Error Handling (task1_api_and_anatomy.py)

• Goal: Make authenticated calls to an LLM API without hardcoding keys, track token usage, and handle transient failures gracefully.
• Implementation:
	• Loaded credentials securely using python-dotenv (os.getenv("GROQ_API_KEY")).
	• Built an ask_llm() helper wrapped in a try/except block with automatic 1-retry logic for RateLimitError and APITimeoutError.
	• Queried 3 foundational GenAI questions at temperature=0 and logged exact prompt/completion token counts plus a total usage summary.
• How to Run:bash
python task1_api_and_anatomy.py
Use code with caution.

Task 2: System Prompt Anatomy & Ablation (task2_prompt_anatomy.py)

• Goal: Construct a production-grade system prompt using all 6 core anatomy blocks and observe how removing sections affects output reliability.
• The 6 Prompt Building Blocks Used:
	1. Role: Expert customer support triage assistant.
	2. Context: SaaS web application support tickets.
	3. Task: Classify into Billing, Technical, or Account.
	4. Output Format: Return ONLY the single category word without punctuation.
	5. Constraints: Never guess outside the three allowed categories.
	6. Examples: Few-shot input/output pairs guiding edge cases.
• Key Observation (Ablation Study):
	• Removing Output Format and Constraints caused the model to include conversational prefixes (e.g., "Category: Billing" instead of "Billing"), which breaks downstream programmatic parsing.
	• Removing Examples reduced consistency on borderline tickets.
• How to Run:bash
python task2_prompt_anatomy.py
Use code with caution.

Task 3: Prompts as Code & Git Versioning (task3_prompts_as_code.py)

• Goal: Decouple prompt text from Python logic, version prompts in Git, and compare behavior across versions.
• Implementation:
	• Stored prompts as external templates in prompts/classifier_v1.txt and prompts/classifier_v2.txt using {ticket} placeholders.
	• Implemented load_prompt(name, version, **kwargs) to load and format templates dynamically at runtime.
	• Committed v1 and v2 separately in Git and inspected changes via git diff.
• One-Line Diff Explanation (v1 → v2):
	• classifier_v2.txt adds explicit role framing, strict single-word output constraints, and 3 few-shot examples to prevent verbose prefixes like "Category: ".
• How to Run:bash
python task3_prompts_as_code.py
Use code with caution.

Task 4: Golden Dataset Testing & CI Gate (task4_golden_eval.py)

• Goal: Run deterministic regression tests (temperature=0) against a 20-item golden.jsonl dataset and enforce a quality threshold.
• Evaluation Results:text
Prompt v1: 0/20 correct (0%)
Prompt v2: 20/20 correct (100%)
Failing cases: None

CI CHECK PASSED: Prompt v2 accuracy (100%) meets the >= 85% threshold.
Use code with caution.
• Analysis & Engineering Decisions:
	• Why v1 scored 0%: Without strict formatting rules, v1 output "Category: Billing" instead of "Billing", failing exact-match checks across all 20 cases.
	• Prompt vs. Dataset Fix: When an edge-case ticket fails (e.g., "Two-factor authentication code is not arriving" misclassified as Technical instead of Account), we update the prompt by adding a representative authentication example rather than altering the golden dataset, preserving ground-truth business logic.
	• CI Gate Bonus: Included an automated check (sys.exit(1)) that fails the pipeline if v2 accuracy drops below 85%.
• How to Run:bash
python task4_golden_eval.py
Use code with caution.
