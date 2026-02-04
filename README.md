# AI Operations Assistant

## Overview
The **AI Operations Assistant** is a local multi-agent system designed to intelligently process natural language tasks. By leveraging a structured pipeline of specialized agents—**Planner**, **Executor**, and **Verifier**—the system can understand user intents, interact with external APIs (GitHub, OpenWeatherMap), and deliver verified, structured responses.

This project was built as part of a 24-hour GenAI Intern assignment, adhering to strict architectural and quality guidelines.

## Architecture

The system avoids monolithic prompts by distributing responsibilities across three distinct agents:

1.  **Planner Agent**: Analyzes the user's natural language request and decomposes it into a sequence of specific tool actions (structured JSON). It uses an LLM to determine the best course of action.
2.  **Executor Agent**: A deterministic agent that takes the JSON plan and executes it by calling real external APIs. It does not use an LLM, ensuring predictable tool usage and isolation of concerns.
3.  **Verifier Agent**: Reviews the raw results from the Executor. It allows for a unified validation step (including a retry mechanism for failed steps) and formats the final output into clean, user-friendly JSON using an LLM.

### Flow
`User Task` -> **Planner** -> `JSON Plan` -> **Executor** -> `Raw Data` -> **Verifier** -> `Final Response`

## Setup Instructions

### Prerequisites
- Python 3.9+
- **LLM API Key** (choose one):
  - OpenAI API Key (GPT-4o-mini), OR
  - Groq API Key (Llama 3.3-70B) — **Recommended for free tier**
- GitHub Personal Access Token (Optional, for higher rate limits)
- OpenWeatherMap API Key

### Installation

1.  **Clone the repository** (or navigate to the project directory):
    ```bash
    cd ai_ops_assistant
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment**:
    - Copy `.env.example` to `.env`:
        ```bash
        cp .env.example .env  # On Windows: copy .env.example .env
        ```
    - Open `.env` and fill in your API keys:
        ```env
        OPENAI_API_KEY=sk-...
        GROQ_API_KEY=gsk-...
        GITHUB_TOKEN=... (optional)
        OPENWEATHER_API_KEY=...
        USE_GROQ=true  # Set to true to use Groq API instead of OpenAI
        ```

    **Notes:**
    - If using **Groq**, set `USE_GROQ=true` to enable Groq API (recommended for free tier)
    - If using **OpenAI**, leave `USE_GROQ=false` or omit it
    - The system automatically selects Groq if OpenAI quota is exceeded

## How to Run Locally

You can run the application using the built-in FastAPI server command in `main.py` or via `uvicorn` directly.

**Option 1: Python Script** (Recommended)
```bash
python main.py
```

**Option 2: Uvicorn CLI**
```bash
uvicorn main:app --reload
```

The server will start at `http://127.0.0.1:8000`.

## Usage Example

### Request
Send a POST request to `http://127.0.0.1:8000/assist`.

**Curl Example:**
```bash
curl -X POST "http://127.0.0.1:8000/assist" \
     -H "Content-Type: application/json" \
     -d '{"task": "Find the top 3 python repositories on GitHub and tell me the weather in San Francisco"}'
```

### Response
The system will return a structured JSON response similar to this:

```json
{
  "summary": "Here are the top Python repositories and the current weather in San Francisco.",
  "data": {
    "repositories": [
      { "name": "cpython", "stars": 60000, "url": "..." },
      { "name": "youtube-dl", "stars": 130000, "url": "..." },
      { "name": "django", "stars": 80000, "url": "..." }
    ],
    "weather": {
      "city": "San Francisco",
      "temperature": 15.2,
      "condition": "broken clouds"
    }
  }
}
```

### Working Example
Real output from the system for a weather query:

```json
{
  "summary": "The current weather in Mumbai is 25.99 degrees Celsius with smoke conditions.",
  "data": {
    "city": "Mumbai",
    "temperature": 25.99,
    "condition": "smoke",
    "unit": "Celsius"
  }
}
```

#### GitHub Search Example
Real output from the system for a GitHub repository search:

```json
{
  "summary": "Top 3 Python repositories on GitHub",
  "data": {
    "repositories": [
      {
        "name": "system-design-primer",
        "description": "Learn how to design large-scale systems. Prep for the system design interview. Includes Anki flashcards.",
        "stars": 334406,
        "url": "https://github.com/donnemartin/system-design-primer"
      },
      {
        "name": "awesome-python",
        "description": "An opinionated list of awesome Python frameworks, libraries, software and resources.",
        "stars": 281437,
        "url": "https://github.com/vinta/awesome-python"
      },
      {
        "name": "project-based-learning",
        "description": "Curated list of project-based tutorials",
        "stars": 257604,
        "url": "https://github.com/practical-tutorials/project-based-learning"
      }
    ]
  }
}
```

## Agent Interactions (Under the Hood)

1.  **User**: "Get weather in London"
2.  **Planner** (Groq or OpenAI): Generates `{"steps": [{"tool": "weather", "action": "get_weather", "params": {"city": "London"}}]}`
3.  **Executor**: Calls real OpenWeatherMap API. Returns `{"result": {"temp": 12, "city": "London"}}`.
4.  **Verifier** (Groq or OpenAI): Checks if the result is valid. If the API failed, it might trigger a retry. Finally, strictly formats the output for the user.

## Supported LLM Models

| Provider | Model | Status | Free Tier |
|----------|-------|--------|-----------|
| **Groq** | `llama-3.3-70b-versatile` | Active | Yes (generous free tier) |
| **OpenAI** | `gpt-4o-mini` | Active | Requires payment |

**Recommendation**: Use Groq for development and testing (no quota limits on free tier). Switch to OpenAI for production if preferred.

## Future Improvements

- Dynamic Tool Loading: Automatically discover tools from a directory.
- Complex Planning: Support dependency chains between steps (Step 2 uses output of Step 1).
- Streaming Support: Stream status updates to the user in real-time.
- More Agents: Add a "Research" agent for web browsing capabilities.

---
