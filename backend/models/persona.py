import os
import json
import httpx
from typing import Literal
from pydantic import BaseModel


class PersonaResult(BaseModel):
    persona: Literal["Technical Expert", "Frustrated User", "Business Executive"]
    confidence: float
    reasoning: str


class PersonaDetector:
    def __init__(self, api_key: str, base_url: str, model: str):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def detect(self, query: str) -> PersonaResult:
        """
        Classify user query into one of three personas using NVIDIA LLM.
        Uses structured prompt for reliable classification.
        """
        system_prompt = """You are an expert at classifying customer support inquiries.
        
Classify the user's message into exactly ONE of these personas:

1. Technical Expert:
   - Uses technical terminology
   - Discusses debugging, APIs, code
   - Already tried basic troubleshooting
   - Wants detailed root-cause analysis

2. Frustrated User:
   - Shows frustration, anger, urgency
   - Uses exclamation marks, negative language
   - Needs empathy and quick solutions
   - May demand escalation

3. Business Executive:
   - Focuses on business impact
   - Mentions metrics, KPIs, downtime
   - Wants concise explanations
   - Cares about risk and timelines

Return ONLY valid JSON in this exact format:
{
  "persona": "Technical Expert" | "Frustrated User" | "Business Executive",
  "confidence": 0.0-1.0,
  "reasoning": "brief explanation"
}"""

        user_message = f"Classify this query:\n\n{query}"
        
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
                    "temperature": 0.3,
                    "max_tokens": 256
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                
                # Parse JSON from response
                try:
                    result_json = json.loads(content)
                    return PersonaResult(
                        persona=result_json.get("persona", "Technical Expert"),
                        confidence=float(result_json.get("confidence", 0.5)),
                        reasoning=result_json.get("reasoning", "")
                    )
                except json.JSONDecodeError:
                    # Fallback: extract persona name from text
                    if "Technical Expert" in content:
                        return PersonaResult(persona="Technical Expert", confidence=0.7, reasoning=content)
                    elif "Frustrated" in content:
                        return PersonaResult(persona="Frustrated User", confidence=0.7, reasoning=content)
                    elif "Business Executive" in content or "Executive" in content:
                        return PersonaResult(persona="Business Executive", confidence=0.7, reasoning=content)
                    else:
                        return PersonaResult(persona="Technical Expert", confidence=0.5, reasoning=content)
            else:
                print(f"Error calling NVIDIA API: {response.status_code}")
                return PersonaResult(persona="Technical Expert", confidence=0.0, reasoning="API error")
        
        except Exception as e:
            print(f"Error in persona detection: {str(e)}")
            return PersonaResult(persona="Technical Expert", confidence=0.0, reasoning=str(e))
    
    async def close(self):
        await self.client.aclose()


# Global instance
persona_detector = None


def init_persona_detector(api_key: str, base_url: str, model: str):
    global persona_detector
    persona_detector = PersonaDetector(api_key, base_url, model)
