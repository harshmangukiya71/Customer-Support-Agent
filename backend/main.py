import os
import json
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import asyncio

# Load environment variables
load_dotenv()

# Import models
# Note: rag_pipeline is now HybridRAGPipeline (BM25 + FAISS + RRF fusion)
from models.rag import rag_pipeline
from models.persona import init_persona_detector, persona_detector
from models.response_generator import init_response_generator, response_generator
from models.escalation import init_escalation_logic, escalation_logic, HandoffPackage

# Initialize FastAPI app
app = FastAPI(
    title="Persona-Adaptive Customer Support Agent",
    description="AI-powered customer support with persona detection and RAG",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class SupportQueryRequest(BaseModel):
    query: str
    conversation_history: Optional[List[dict]] = None


class SupportQueryResponse(BaseModel):
    query: str
    persona: str
    persona_confidence: float
    response: str
    retrieval_confidence: float
    retrieved_sources: List[str]
    escalate: bool
    escalation_reason: Optional[str] = None


class EscalationResponse(BaseModel):
    handoff_package: HandoffPackage
    agent_assigned: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    kb_loaded: bool
    kb_chunks: int


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize all components on startup."""
    print("Starting up Persona-Adaptive Support Agent...")
    
    # Initialize RAG pipeline (loads KB and builds FAISS index)
    print("✓ RAG pipeline initialized")
    
    # Initialize persona detector
    api_key = os.getenv("NVIDIA_API_KEY")
    base_url = os.getenv("NVIDIA_BASE_URL")
    model = os.getenv("NVIDIA_MODEL")
    
    init_persona_detector(api_key, base_url, model)
    print("✓ Persona detector initialized")
    
    # Initialize response generator
    init_response_generator(api_key, base_url, model)
    print("✓ Response generator initialized")
    
    # Initialize escalation logic
    confidence_threshold = float(os.getenv("CONFIDENCE_THRESHOLD", 0.5))
    escalation_keywords = os.getenv("ESCALATION_KEYWORDS", "").split(",")
    init_escalation_logic(confidence_threshold, escalation_keywords)
    print("✓ Escalation logic initialized")
    
    print("\n✅ All components initialized successfully!")


# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Check system health and readiness."""
    kb_chunks = len(rag_pipeline.chunks) if rag_pipeline.chunks else 0
    return HealthResponse(
        status="healthy",
        kb_loaded=rag_pipeline.index is not None,
        kb_chunks=kb_chunks
    )


# Main support endpoint
@app.post("/support", response_model=SupportQueryResponse)
async def process_query(request: SupportQueryRequest):
    """
    Process customer support query through the full pipeline.
    
    Pipeline:
    1. Detect persona
    2. Retrieve KB context
    3. Generate persona-adaptive response
    4. Check escalation
    """
    
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        # Step 1: Detect persona
        print(f"\n📋 Processing: {query[:100]}...")
        persona_result = await persona_detector.detect(query)
        print(f"   Persona: {persona_result.persona} ({persona_result.confidence:.2%})")
        
        # Step 2: Retrieve KB context using RAG
        top_k = int(os.getenv("RETRIEVAL_TOP_K", 3))
        retrieved_results = rag_pipeline.retrieve(query, top_k=top_k)
        
        # Calculate retrieval confidence (average similarity of top results)
        retrieval_confidence = 0.0
        if retrieved_results:
            similarities = [score for _, score, _ in retrieved_results]
            retrieval_confidence = sum(similarities) / len(similarities)
        
        # Rerank results for better relevance
        reranked_results = rag_pipeline.rerank(query, retrieved_results, top_k=2)
        
        # Combine retrieved context
        kb_context = "\n---\n".join([
            f"[Source: {source}]\n{content}"
            for content, _, source in reranked_results
        ])
        
        retrieved_sources = [source for _, _, source in reranked_results]
        
        print(f"   Retrieved {len(reranked_results)} KB chunks")
        print(f"   Retrieval confidence: {retrieval_confidence:.2%}")
        
        # Step 3: Generate persona-adaptive response
        generated = await response_generator.generate(
            query,
            persona_result.persona,
            kb_context if kb_context else "No relevant KB content found.",
            persona_result.confidence
        )
        
        print(f"   Response generated ({len(generated.response)} chars)")
        
        # Step 4: Check escalation
        escalation_check = escalation_logic.check_escalation(
            query,
            persona_result.persona,
            persona_result.confidence,
            retrieval_confidence,
            len(reranked_results)
        )
        
        print(f"   Escalation needed: {escalation_check.escalate}")
        if escalation_check.escalate:
            print(f"   Reason: {escalation_check.reason}")
        
        # Return response
        return SupportQueryResponse(
            query=query,
            persona=persona_result.persona,
            persona_confidence=persona_result.confidence,
            response=generated.response,
            retrieval_confidence=retrieval_confidence,
            retrieved_sources=retrieved_sources,
            escalate=escalation_check.escalate,
            escalation_reason=escalation_check.reason if escalation_check.escalate else None
        )
    
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


# Escalation endpoint
@app.post("/escalate", response_model=EscalationResponse)
async def escalate_query(request: SupportQueryRequest):
    """
    Escalate a query to human support with full context handoff.
    """
    
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        # Re-run full pipeline to get all context
        persona_result = await persona_detector.detect(query)
        retrieved_results = rag_pipeline.retrieve(query, top_k=3)
        
        kb_context = "\n---\n".join([
            f"[Source: {source}]\n{content}"
            for content, _, source in retrieved_results
        ])
        
        retrieval_confidence = sum([score for _, score, _ in retrieved_results]) / len(retrieved_results) if retrieved_results else 0.0
        
        # Generate response
        generated = await response_generator.generate(
            query,
            persona_result.persona,
            kb_context if kb_context else "No KB content available",
            persona_result.confidence
        )
        
        # Create handoff package
        handoff = escalation_logic.create_handoff_package(
            persona=persona_result.persona,
            customer_query=query,
            retrieved_context=kb_context,
            generated_response=generated.response,
            persona_confidence=persona_result.confidence,
            retrieval_confidence=retrieval_confidence,
            escalation_reason="User requested escalation to human agent",
            conversation_history=request.conversation_history or []
        )
        
        print(f"\n🚀 Escalation created for: {query[:100]}...")
        print(f"   Handoff package generated")
        
        return EscalationResponse(
            handoff_package=handoff,
            agent_assigned="support-agent-001"  # In real system, assign to available agent
        )
    
    except Exception as e:
        print(f"   ❌ Escalation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error escalating query: {str(e)}")


# Initialize KB endpoint
@app.post("/init-kb")
async def initialize_kb():
    """Reinitialize knowledge base (for testing/debugging)."""
    try:
        chunk_count = rag_pipeline.load_kb()
        return {
            "status": "success",
            "message": f"Knowledge base initialized with {chunk_count} chunks",
            "chunks": chunk_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error initializing KB: {str(e)}")


# Graceful shutdown
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    print("\nShutting down...")
    if persona_detector:
        await persona_detector.close()
    if response_generator:
        await response_generator.close()
    print("✓ Cleanup completed")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

