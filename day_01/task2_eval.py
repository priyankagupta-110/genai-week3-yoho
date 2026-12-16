import os
import sys
import json
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

groq_url = "".join(["https://", "api.", "groq.", "com/openai/v1"])
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url=groq_url
)

available_models = [m.id for m in client.models.list().data]
MODEL_NAME = "llama-3.3-70b-versatile" if "llama-3.3-70b-versatile" in available_models else available_models[0]
print(f"Evaluating with model: {MODEL_NAME}\n")

def load_prompt(name, version, **kwargs):
    filepath = os.path.join("prompts", f"{name}_{version}.txt")
    with open(filepath, "r", encoding="utf-8") as f:
        template = f.read()
    return template.format(**kwargs)

def run_eval(prompt_version):
    with open("golden.jsonl", "r", encoding="utf-8") as f:
        dataset = [json.loads(line) for line in f]

    correct = 0
    failing_cases = []

    for idx, item in enumerate(dataset, start=1):
        prompt_text = load_prompt("classifier", prompt_version, ticket=item["ticket"])
        
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0,
            messages=[{"role": "user", "content": prompt_text}]
        )
        
        prediction = response.choices[0].message.content.strip()
        
        if prediction == item["expected"]:
            correct += 1
        else:
            failing_cases.append((idx, item["ticket"], item["expected"], prediction))

        time.sleep(1.5)

    total = len(dataset)
    accuracy = (correct / total) * 100
    print(f"Prompt {prompt_version}: {correct}/{total} correct ({accuracy:.0f}%)")
    return accuracy, failing_cases

if __name__ == "__main__":
    print("Running evaluation on golden dataset (takes ~60 seconds)...")
    acc_v1, fails_v1 = run_eval("v1")
    acc_v2, fails_v2 = run_eval("v2")

    if fails_v2:
        fail_ids = ", ".join([f"#{f[0]}" for f in fails_v2])
        print(f"Failing cases: {fail_ids}")
        for f in fails_v2:
            print(f"  - Case #{f[0]}: '{f[1]}' | Expected: {f[2]} | Got: {f[3]}")
    else:
        print("Failing cases: None")

    # Bonus Challenge: CI gate check (< 85% fails)
    if acc_v2 < 85.0:
        print(f"\nCI CHECK FAILED: Accuracy {acc_v2:.0f}% is below 85%.")
        sys.exit(1)
    else:
        print(f"\nCI CHECK PASSED: Accuracy {acc_v2:.0f}% meets >= 85%.")
