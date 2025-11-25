import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def plan_next_action(task, ui_summary, step_index, previous_steps, app_context=None):
    """
    Calls the LLM to plan the next best action given the current UI summary.
    """
    prompt = f"""
You are Agent B. You control a real web browser to complete tasks in web apps.

You can perform ONE action per step. You receive:
- "task": user goal
- "ui_summary": live DOM summary (clickables, inputs)
- "previous_steps": what was already tried
- "app_context": optional hints

VALID ACTION TYPES:
1) click(selector)
2) type(selector, text)
3) press_key(key)
4) goto(url)
5) finish

If not on the right page (e.g., no tasks or filters visible),
navigate first by clicking links or using goto() to reach the correct area.

Return ONLY a JSON object, e.g.:
{{"action_type": "click", "selector": "text=Add task", "reason": "to create a new task"}}
"""

    data = {
        "task": task,
        "ui_summary": ui_summary,
        "previous_steps": previous_steps,
        "app_context": app_context,
        "step_index": step_index,
    }

    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": json.dumps(data, indent=2)},
    ]

    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.3,
    )

    try:
        text = completion.choices[0].message.content.strip()
        return json.loads(text)
    except Exception:
        return {"action_type": "finish", "reason": "Invalid or failed model output"}
