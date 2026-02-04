from tools.github_tool import search_repositories
from tools.weather_tool import get_weather

class ExecutorAgent:
    def execute_plan(self, plan: dict) -> dict:
        results = []
        steps = plan.get("steps", [])
        
        # Handle case where plan itself is an error from Planner
        if "error" in plan:
            return {"execution_results": [], "error": plan["error"]}
        
        for step in steps:
            # Pass step to internal execution helper
            step_result = self._execute_single_step(step)
            results.append({
                "step": step,
                "result": step_result
            })
            
        return {"execution_results": results}

    def _execute_single_step(self, step: dict) -> dict:
        tool_name = step.get("tool")
        action = step.get("action")
        params = step.get("params", {})
        
        try:
            if tool_name == "github":
                if action == "search_repositories":
                    return search_repositories(params.get("query", ""))
                else:
                    return {"error": f"Unknown github action: {action}"}
            elif tool_name == "weather":
                if action == "get_weather":
                    return get_weather(params.get("city", ""))
                else:
                    return {"error": f"Unknown weather action: {action}"}
            else:
                 return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            return {"error": f"Execution exception: {str(e)}"}
