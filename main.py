from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv
import logging

# Import Agents
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.verifier import VerifierAgent

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

app = FastAPI(
    title="AI Operations Assistant",
    description="A multi-agent system for executing natural language tasks using real APIs.",
    version="1.0.0"
)

class TaskRequest(BaseModel):
    task: str

@app.get("/")
def read_root():
    return {"status": "AI Operations Assistant is running", "usage": "POST /assist with {'task': '...'}"}

@app.post("/assist")
async def assist_user(request: TaskRequest):
    """
    Main endpoint to process a user task:
    1. Planner: Generates execution plan.
    2. Executor: Executes the plan using tools.
    3. Verifier: Validates and formats the final response.
    """
    user_task = request.task
    logger.info(f"Received task: {user_task}")

    try:
        # Agent 1: Planner
        logger.info("Invoking Planner Agent...")
        planner = PlannerAgent()
        plan = planner.create_plan(user_task)
        logger.info(f"Generated Plan: {plan}")

        if "error" in plan:
             return {"status": "failure", "phase": "planner", "error": plan["error"]}

        # Agent 2: Executor
        logger.info("Invoking Executor Agent...")
        executor = ExecutorAgent()
        execution_results = executor.execute_plan(plan)
        logger.info(f"Execution Results: {execution_results}")

        # Agent 3: Verifier
        logger.info("Invoking Verifier Agent...")
        verifier = VerifierAgent()
        final_response = verifier.verify_and_format(user_task, execution_results)
        logger.info(f"Final Response: {final_response}")

        return final_response

    except Exception as e:
        logger.error(f"Internal error processing task: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
