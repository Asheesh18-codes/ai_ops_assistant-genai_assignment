import json
from llm.client import LLMClient

class PlannerAgent:
    def __init__(self):
        self.llm = LLMClient()

    def create_plan(self, user_task: str) -> dict:
        system_prompt = (
            "You are a Planner Agent. Your job is to break down a user task into executable steps using available tools.\n"
            "Available Tools:\n"
            "- github: search_repositories(query: str) -> Returns repo stats\n"
            "- weather: get_weather(city: str) -> Returns weather info\n\n"
            "Rules:\n"
            "1. Output MUST be valid JSON only.\n"
            "2. No markdown, no explanations.\n"
            "3. Plan must be a list of steps under the key 'steps'.\n"
            "4. Each step has: 'tool', 'action' (function name), and 'params' (dict).\n\n"
            "Example JSON:\n"
            "{\n"
            "  \"steps\": [\n"
            "    {\"tool\": \"github\", \"action\": \"search_repositories\", \"params\": {\"query\": \"fastapi\"}}\n"
            "  ]\n"
            "}"
        )
        
        response_text = self.llm.generate_response(user_task, system_prompt)
        
        # Clean potential markdown code blocks if the LLM adds them despite instructions
        clean_text = response_text.replace("```json", "").replace("```", "").strip()
        
        try:
            return json.loads(clean_text)
        except json.JSONDecodeError:
            # Fallback for invalid JSON
            return {"error": "Failed to parse Planner JSON", "raw_output": clean_text}
