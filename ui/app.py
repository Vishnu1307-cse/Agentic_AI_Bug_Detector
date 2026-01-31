import os
import asyncio

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

# -----------------------------
# Agents
# -----------------------------

from agents.agent2_code_parsing import CodeParsingAgent
from agents.agent3_context_understanding import ContextUnderstandingAgent
from agents.agent4_bug_detection import BugDetectionAgent
from agents.agent5_bug_classification import BugClassificationAgent
from agents.agent6_explanation_generation import ExplanationGenerationAgent


# -----------------------------
# App Setup
# -----------------------------

app = FastAPI(
    title="Agentic AI Bug Hunter",
    version="1.0",
)

# Allow Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Analyze Endpoint
# -----------------------------

@app.post("/analyze")
async def analyze_cpp(file: UploadFile = File(...)):

    # -----------------------------
    # Read file
    # -----------------------------

    code_bytes = await file.read()
    code = code_bytes.decode("utf-8", errors="ignore")

    # -----------------------------
    # Fake Agent 1 output (UI mode)
    # -----------------------------

    record = {
        "code_id": 0,
        "buggy_code": code,
        "correct_code": "",
        "context": "User uploaded C++ file",
        "mcp_knowledge": [],
    }

    # -----------------------------
    # Agent 2
    # -----------------------------

    agent2 = CodeParsingAgent()
    parsed = agent2.process(record)

    # -----------------------------
    # Agent 3–6
    # -----------------------------

    agent3 = ContextUnderstandingAgent()
    agent4 = BugDetectionAgent()
    agent5 = BugClassificationAgent()
    agent6 = ExplanationGenerationAgent()

    ctx = agent3.process(parsed)
    bugs = agent4.process(ctx)
    classified = agent5.process(bugs)
    explained = agent6.process(classified)

    return JSONResponse(explained)


# -----------------------------
# Health Check
# -----------------------------

@app.get("/health")
def health():
    return {"status": "ok"}


# -----------------------------
# Local Run
# -----------------------------

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "ui.app:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
