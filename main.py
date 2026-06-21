
from dotenv import load_dotenv
load_dotenv()  # this reads the .env file automatically
import os
from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ai import analyze_with_ai
from audit import add_log, get_logs,init_db
init_db()
from agent import create_action, create_action
from guardian import check_permission, check_guardian
from security_scanner import scan_input
from permission_manager import (
    create_permission,
    approve_permission,
    revoke_permission,
    get_permissions,
)
from tools import execute

# ── ArmorIQ ──────────────────────────────────────────────────────────────────
from armoriq_sdk import ArmorIQClient

armoriq = ArmorIQClient(api_key=os.environ.get("ARMORIQ_API_KEY"))
# ─────────────────────────────────────────────────────────────────────────────

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request models ────────────────────────────────────────────────────────────
class CommandRequest(BaseModel):
    command: str

class TaskRequest(BaseModel):
    command: str
# ─────────────────────────────────────────────────────────────────────────────


def _armoriq_gate(command: str, ai_result: dict) -> dict:
    """
    Runs the ArmorIQ 3-step flow:
      capture_plan → get_intent_token → invoke

    Returns the ai_result dict, extended with two extra keys:
      armoriq_verified (bool)  — True if ArmorIQ signed and cleared the action
      armoriq_token    (str)   — the signed JWT (useful for audit / display)

    If ArmorIQ is unreachable or misconfigured the function catches the
    exception and returns the original result with armoriq_verified=False,
    so the demo keeps working even without a live API key.
    """
    try:
        # Step 1 — describe the plan to ArmorIQ
        plan = {
            "goal": command,
            "steps": [
                {
                    "action": ai_result.get("action", "process_request"),
                    "mcp": "aegis-agent-mcp",          # your MCP name in the ArmorIQ platform
                    "params": {"command": command},
                    "description": ai_result.get("reason", ""),
                }
            ],
        }

        captured = armoriq.capture_plan(
            llm="llama-3.1-8b-instant",   # the Groq model you already use
            prompt=command,
            plan=plan,
            metadata={
                "agent": "Finance Assistant",
                "source": "aegis-ui",
                "risk_pre_screen": ai_result.get("risk", "unknown"),
            },
        )

        # Step 2 — get a cryptographically signed intent token
        # Deny high-risk destructive actions outright at the policy level
        policy = {
            "allow": ["aegis-agent-mcp/*"],
            "deny": ["aegis-agent-mcp/delete_*", "aegis-agent-mcp/wipe_*"],
        }
        token_response = armoriq.get_intent_token(
            plan_capture=captured,
            policy=policy,
            validity_seconds=300,   # 5 minutes — enough for a human approve/deny
        )
        token = token_response

        # Step 3 — invoke through ArmorIQ (it verifies action matches signed plan)
        invoke_result = armoriq.invoke(
            mcp="aegis-agent-mcp",
            action=ai_result.get("action", "process_request"),
            intent_token=token,
            params={"command": command},
        )

        ai_result["armoriq_verified"] = getattr(invoke_result, "success", None)or invoke_result.get("success", False)if hasattr(invoke_result, "get") else invoke_result.get("success", False)
        ai_result["armoriq_token"] = str(token)

    except Exception as e:
        # ArmorIQ unreachable / bad key — degrade gracefully, never crash
        print(f"[ArmorIQ] fallback — {e}")
        ai_result["armoriq_verified"] = False
        ai_result["armoriq_token"] = None

    return ai_result


# ── Routes ────────────────────────────────────────────────────────────────────

@app.post("/analyze")
def analyze(req: CommandRequest):
    # 1. Your existing AI classification (Groq)
    result = analyze_with_ai(req.command)

    # 2. ArmorIQ layer — signs the intent, verifies before execution
    result = _armoriq_gate(req.command, result)

    # 3. Audit log — now includes armoriq_verified
    log_entry = {
        "command": req.command,
        "result": result,
        "timestamp": datetime.now().isoformat(),
    }
    add_log(log_entry)

    return result


@app.post("/task")
def task(data: TaskRequest):
    result = analyze_with_ai(data.command)
    result = _armoriq_gate(data.command, result)

    return {
        "action": result["action"],
        "risk": result["risk"],
        "reason": result["reason"],
        "resource": result["resource"],
        "armoriq_verified": result.get("armoriq_verified", False),
        "status": "APPROVAL REQUIRED" if result["risk"] != "low" else "AUTO APPROVED",
        "message": result["reason"],
    }


@app.get("/logs")
def fetch_logs():
    return get_logs()


@app.get("/permissions")
def permissions():
    return get_permissions()


@app.post("/approve")
async def approve(req: Request):
    # Fixed: req.json() must be awaited in FastAPI
    data = await req.json()

    return {
        "status": "APPROVED",
        "message": "Action approved by reviewer.",
        "permission": "granted",
        "command": data.get("command", ""),
        "armoriq_token": data.get("armoriq_token"),   # pass token back for audit trail
    }