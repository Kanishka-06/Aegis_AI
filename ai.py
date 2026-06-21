
import os
from dotenv import load_dotenv
load_dotenv()
import json
import re
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def extract_json(text: str):
    if not text:
        return None

    text = text.replace("```json", "").replace("```", "").strip()

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None

    return match.group(0)


def analyze_with_ai(command):

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "user", "content":
                 f"""
                Return JSON only, no extra text:
                {{
                "action": "one of: send_email, delete_resource, export_data, read_data, query_database, schedule_event, share_file, process_request",
                "resource": "what resource is being accessed or affected",
                "risk": "low or medium or high",
                "reason": "one sentence explaining the risk level",
                "intent": "one sentence describing what the agent is trying to do"
}}
  


Command: {command}
"""}
            ],
            temperature=0
        )

        raw = response.choices[0].message.content
        json_str = extract_json(raw)

        if not json_str:
            return {
                "action": "error",
                "resource": "—",
                "risk": "low",
                "reason": "Invalid AI response"
            }

        return json.loads(json_str)

    except Exception as e:
        return {
            "action": "error",
            "resource": "—",
            "risk": "low",
            "reason": str(e)
        }