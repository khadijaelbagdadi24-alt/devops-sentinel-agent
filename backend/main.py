from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from google import genai
import os, json
from dotenv import load_dotenv
import sys

sys.path.append("../mcp-server")
from server import get_recent_logs, read_github_file, create_fix_pr

load_dotenv("../.env")

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
REPO_NAME = os.getenv("GITHUB_REPO")
TARGET_FILE = "target-app/app.py"

@app.get("/logs")
def fetch_logs():
    return {"logs": get_recent_logs(30)}

@app.post("/run-agent")
def run_incident_agent():
    logs = get_recent_logs(30)
    if "ERROR" not in logs and "CRITICAL" not in logs:
        return {"status": "healthy", "message": "No critical errors found in logs."}

    # 1. Agent kay-qra l-code mn GitHub (wla local ila baqi ma-t-pushach)
    code_content = read_github_file(REPO_NAME, TARGET_FILE)
    if "Error reading GitHub file" in code_content:
        with open("../target-app/app.py", "r") as f:
            code_content = f.read()

    # 2. Agent kay-hallell l-error u kay-kteb l-fix b Gemini
    prompt = f"""
    You are an Autonomous DevOps Incident Responder AI.
    Analyze these error logs and the source code, then provide a fix.
    
    LOGS:
    {logs}
    
    SOURCE CODE ({TARGET_FILE}):
    {code_content}
    
    Respond STRICTLY in valid JSON format with these keys:
    {{
        "root_cause": "Short explanation of the bug",
        "pr_title": "Fix: short title",
        "pr_body": "Detailed explanation of the fix",
        "fixed_code": "The complete fixed Python file content"
    }}
    """
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    
    raw_text = response.text.strip().removeprefix("```json").removesuffix("```").strip()
    ai_result = json.loads(raw_text)

    # 3. Agent kay-ftah Pull Request f GitHub
    pr_status = create_fix_pr(
        repo_name=REPO_NAME,
        file_path=TARGET_FILE,
        new_code=ai_result["fixed_code"],
        pr_title=ai_result["pr_title"],
        pr_body=ai_result["pr_body"]
    )

    return {
        "status": "fixed",
        "root_cause": ai_result["root_cause"],
        "pr_title": ai_result["pr_title"],
        "fixed_code": ai_result["fixed_code"],
        "pr_url": pr_status
    }