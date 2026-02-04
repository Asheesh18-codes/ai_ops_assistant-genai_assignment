import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class LLMClient:
    def __init__(self):
        # Determine provider based on available keys or preference
        self.provider = "openai"
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.base_url = None # Default for OpenAI
        self.model = "gpt-4o-mini"
        
        # Check if Groq should be used (if explicitly requested via env or if OpenAI key is missing/placeholder)
        groq_key = os.getenv("GROQ_API_KEY")
        openai_key_invalid = not self.api_key or self.api_key.strip() == ""
        
        if groq_key and (openai_key_invalid or os.getenv("USE_GROQ", "false").lower() == "true"):
            self.provider = "groq"
            self.api_key = groq_key
            self.base_url = "https://api.groq.com/openai/v1"
            self.model = "llama-3.3-70b-versatile" # Latest Groq model
            print(f"Using Groq (model: {self.model})")
        else:
             print(f"Using OpenAI (model: {self.model})")

        if not self.api_key:
             print("Warning: No valid API Key found for OpenAI or Groq.")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def generate_response(self, prompt: str, system_message: str = "You are a helpful assistant.") -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            return response.choices[0].message.content
        except Exception as e:
            error_msg = str(e)
            return f"{{\"error\": \"LLM generation failed ({self.provider}): {error_msg}\"}}"
