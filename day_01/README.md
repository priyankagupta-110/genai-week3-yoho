# GenAI Application Development — Week 4, Day 1

## Setup & Run
1. Install dependencies: `pip install openai python-dotenv`
2. Add `GROQ_API_KEY` inside `.env`
3. Run Part A: `python task1_api_and_anatomy.py`
4. Run Part B: `python task2_eval.py`

## Task Reflections
- **Git Diff (`v1` vs `v2`):** `classifier_v2.txt` adds explicit role framing, strict single-word output constraints, and 3 few-shot examples to prevent verbose answers.
- **Most Important Prompt Section:** **Output format** and **Constraints** mattered the most because without them, the model returns full sentences instead of a single category word that Python can evaluate accurately.
- **Failing Case Decision:** When edge-case tickets fail (e.g., 2FA or password issues), we update the **prompt** by adding clear examples rather than altering the golden dataset.
