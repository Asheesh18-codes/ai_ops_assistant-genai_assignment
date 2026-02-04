import json
from llm.client import LLMClient
from agents.executor import ExecutorAgent

class VerifierAgent:
    def __init__(self):
        self.llm = LLMClient()
        self.executor = ExecutorAgent() # Used for retries

    def verify_and_format(self, original_task: str, execution_results: dict) -> dict:
        results_list = execution_results.get("execution_results", [])
        
        # Check for failures and retry once
        retry_made = False
        final_results_list = []
        
        for item in results_list:
            result_data = item.get("result", {})
            step = item.get("step", {})
            
            # Simple heuristic for failure: presence of "error" key
            if "error" in result_data and not retry_made:
                # Retry this step once
                print(f"Verifier: Retrying failed step {step}...")
                new_result = self.executor._execute_single_step(step)
                final_results_list.append({
                    "step": step,
                    "result": new_result,
                    "retried": True
                })
                retry_made = True 
            else:
                final_results_list.append(item)
                
        # Now normalize and produce final output
        system_prompt = (
            "You are a Verifier Agent. Validate the execution results against the user's task and format a final response.\n"
            "Input is the original task and the raw execution results.\n"
            "Output MUST be a clean, user-friendly JSON response summarizing the answer.\n"
            "Output Schema example: { \"summary\": \"...\", \"data\": { ... } }\n"
            "If results are partial or missing, explain that in the JSON fields.\n"
            "Do NOT include internal tool details/errors in the final summary unless relevant.\n"
            "Strict JSON output only."
        )
        
        user_content = f"Task: {original_task}\nResults: {json.dumps(final_results_list)}"
        
        response_text = self.llm.generate_response(user_content, system_prompt)
        
        clean_text = response_text.replace("```json", "").replace("```", "").strip()
        
        try:
            return json.loads(clean_text)
        except json.JSONDecodeError:
            return {
                "summary": "Verification processing generated invalid JSON",
                "raw_response": clean_text,
                "data": final_results_list
            }
