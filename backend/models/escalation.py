from typing import Literal
from pydantic import BaseModel
import re


class EscalationCheck(BaseModel):
    escalate: bool
    reason: str
    severity: Literal["low", "medium", "high"]


class HandoffPackage(BaseModel):
    persona: str
    customer_query: str
    retrieved_context: str
    generated_response: str
    persona_confidence: float
    retrieval_confidence: float
    summary: str
    reason_for_escalation: str
    escalation_timestamp: str
    conversation_history: list = []


class EscalationLogic:
    def __init__(self, 
                 confidence_threshold: float = 0.5,
                 escalation_keywords: list = None):
        self.confidence_threshold = confidence_threshold
        self.escalation_keywords = escalation_keywords or [
            "urgent", "escalate", "manager", "supervisor",
            "frustrated", "angry", "unacceptable", "demand",
            "lawyer", "sue", "complaint"
        ]
    
    def check_escalation(self, 
                        query: str,
                        persona: str,
                        persona_confidence: float,
                        retrieval_confidence: float,
                        num_results: int) -> EscalationCheck:
        """
        Determine if escalation to human agent is needed.
        
        Escalation triggers:
        1. Low persona confidence
        2. Low retrieval confidence (no good KB matches)
        3. Frustrated user requesting escalation
        4. Keywords indicating urgency/escalation
        5. No relevant KB results
        """
        
        reasons = []
        severity = "low"
        should_escalate = False
        
        # Check 1: Low persona confidence - system uncertain about user type
        if persona_confidence < 0.4:
            reasons.append("Uncertain persona classification")
            severity = "medium"
            should_escalate = True
        
        # Check 2: Low retrieval confidence - KB doesn't have good answers
        if retrieval_confidence < self.confidence_threshold:
            reasons.append(f"Low retrieval confidence ({retrieval_confidence:.2f})")
            severity = "medium"
            should_escalate = True
        
        # Check 3: No relevant KB results
        if num_results == 0 or retrieval_confidence < 0.3:
            reasons.append("No relevant KB content found")
            severity = "high"
            should_escalate = True
        
        # Check 4: Frustrated user requesting escalation
        if persona == "Frustrated User":
            escalation_indicators = self._detect_escalation_keywords(query)
            if escalation_indicators:
                reasons.append(f"Frustrated user + escalation keywords: {', '.join(escalation_indicators)}")
                severity = "high"
                should_escalate = True
        
        # Check 5: Direct escalation keywords
        keywords_found = self._detect_escalation_keywords(query)
        if keywords_found:
            reasons.append(f"Escalation keywords detected: {', '.join(keywords_found)}")
            if "urgent" in keywords_found or "escalate" in keywords_found:
                severity = "high"
            should_escalate = True
        
        # Business Executive with low confidence should escalate
        if persona == "Business Executive" and persona_confidence < 0.6:
            reasons.append("Business Executive with low classification confidence")
            severity = "high"
            should_escalate = True
        
        reason_text = " | ".join(reasons) if reasons else "No escalation needed"
        
        return EscalationCheck(
            escalate=should_escalate,
            reason=reason_text,
            severity=severity
        )
    
    def _detect_escalation_keywords(self, text: str) -> list:
        """Find escalation keywords in text."""
        text_lower = text.lower()
        found_keywords = []
        
        for keyword in self.escalation_keywords:
            if re.search(r'\b' + keyword + r'\b', text_lower):
                found_keywords.append(keyword)
        
        return found_keywords
    
    def create_handoff_package(self,
                              persona: str,
                              customer_query: str,
                              retrieved_context: str,
                              generated_response: str,
                              persona_confidence: float,
                              retrieval_confidence: float,
                              escalation_reason: str,
                              conversation_history: list = None) -> HandoffPackage:
        """Create handoff package for human agent."""
        
        from datetime import datetime
        
        summary = f"""
CUSTOMER SUPPORT HANDOFF PACKAGE
================================

PERSONA: {persona} (confidence: {persona_confidence:.2%})
RETRIEVAL CONFIDENCE: {retrieval_confidence:.2%}
ESCALATION REASON: {escalation_reason}

CUSTOMER QUERY:
{customer_query}

GENERATED RESPONSE:
{generated_response}

RELEVANT KB CONTEXT:
{retrieved_context}
"""
        
        return HandoffPackage(
            persona=persona,
            customer_query=customer_query,
            retrieved_context=retrieved_context,
            generated_response=generated_response,
            persona_confidence=persona_confidence,
            retrieval_confidence=retrieval_confidence,
            summary=summary,
            reason_for_escalation=escalation_reason,
            escalation_timestamp=datetime.utcnow().isoformat(),
            conversation_history=conversation_history or []
        )


# Global instance
escalation_logic = None


def init_escalation_logic(confidence_threshold: float = 0.5,
                         escalation_keywords: list = None):
    global escalation_logic
    escalation_logic = EscalationLogic(confidence_threshold, escalation_keywords)
