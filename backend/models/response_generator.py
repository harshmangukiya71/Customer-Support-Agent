import httpx
from typing import Literal
from pydantic import BaseModel


class GeneratedResponse(BaseModel):
    response: str
    persona: str
    confidence: float


class ResponseGenerator:
    def __init__(self, api_key: str, base_url: str, model: str):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.client = httpx.AsyncClient(timeout=30.0)
    
    def get_system_prompt(self, persona: str) -> str:
        """Get persona-specific system prompt."""
        prompts = {
            "Technical Expert": """You are a technical support expert. 
- Use technical terminology and concepts
- Assume the user has already tried basic troubleshooting
- Focus on root causes and detailed debugging guidance
- Provide step-by-step technical solutions
- Reference APIs, error codes, and system internals
- Be precise and avoid oversimplification""",
            
            "Frustrated User": """You are an empathetic support agent.
- Be warm, understanding, and apologetic
- Acknowledge the user's frustration
- Use simple, non-technical language
- Provide quick, actionable steps
- Focus on solving the problem fast
- Offer reassurance and support
- Avoid jargon and complex explanations""",
            
            "Business Executive": """You are a strategic business advisor.
- Focus on business impact and metrics
- Be concise and to the point
- Explain risk, customer impact, and timelines
- Mention SLAs and resolution windows
- Avoid deep technical details
- Use business terminology (ROI, downtime, customer impact)
- Provide executive summary format"""
        }
        return prompts.get(persona, prompts["Technical Expert"])
    
    async def generate(self, query: str, persona: str, 
                      kb_context: str, confidence: float) -> GeneratedResponse:
        """
        Generate persona-adaptive response using NVIDIA LLM.
        """
        system_prompt = self.get_system_prompt(persona)
        
        user_message = f"""Answer this support question based on the provided knowledge base context.

QUESTION: {query}

KNOWLEDGE BASE CONTEXT:
{kb_context}

Remember to respond in the style of a {persona}."""

        try:
            response = await self.client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1024
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                generated_text = data["choices"][0]["message"]["content"]
                
                return GeneratedResponse(
                    response=generated_text,
                    persona=persona,
                    confidence=confidence
                )
            else:
                error_msg = f"Error: API returned {response.status_code}"
                return GeneratedResponse(
                    response=error_msg,
                    persona=persona,
                    confidence=0.0
                )
        
        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            print(error_msg)
            return GeneratedResponse(
                response=error_msg,
                persona=persona,
                confidence=0.0
            )
    
    async def close(self):
        await self.client.aclose()


# Global instance
response_generator = None


def init_response_generator(api_key: str, base_url: str, model: str):
    global response_generator
    response_generator = ResponseGenerator(api_key, base_url, model)
