# Persona-Adaptive Customer Support Agent

An AI-powered customer support system that detects user personas, retrieves relevant knowledge base content using RAG (Retrieval-Augmented Generation), generates persona-adaptive responses, and escalates to human agents when necessary.

## 🎯 Architecture Overview

```
┌─────────────────────┐
│    User Message     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ FastAPI Backend API │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Persona Detection   │
│                     │
│ • Technical Expert  │
│ • Frustrated User   │
│ • Business Executive│
└──────────┬──────────┘
           │
           ▼

┌─────────────────────────────────┐
│ Hybrid Retrieval Layer          │
│                                 │
│ • BM25 Retrieval                │
│ • Vector Retrieval              │
└──────────┬──────────────────────┘
           │
           ▼

┌─────────────────────┐
│ RRF Fusion          │
│ (Rank Aggregation)  │
└──────────┬──────────┘
           │
           ▼

┌─────────────────────┐
│ Cross Encoder       │
│ Re-ranking          │
└──────────┬──────────┘
           │
           ▼

┌─────────────────────┐
│ Top Relevant        │
│ Knowledge Chunks    │
└──────────┬──────────┘
           │
           ▼

┌─────────────────────┐
│ OpenAI GPT          │
│ Response Generation │
└──────────┬──────────┘
           │
           ▼

┌─────────────────────┐
│ Tone Adaptation     │
│                     │
│ Technical Expert    │
│ → Detailed          │
│                     │
│ Frustrated User     │
│ → Empathetic        │
│                     │
│ Business Executive  │
│ → Concise           │
└──────────┬──────────┘
           │
           ▼

┌─────────────────────┐
│ Escalation Manager  │
└──────────┬──────────┘
           │
     ┌─────┴─────┐
     │           │
     ▼           ▼

Resolved     Escalate
     │           │
     │           ▼

     │   ┌─────────────────────┐
     │   │ Context Handoff     │
     │   │                     │
     │   │ • Persona           │
     │   │ • Conversation      │
     │   │ • Retrieved KB      │
     │   │ • Escalation Reason │
     │   └─────────┬───────────┘
     │             │
     ▼             ▼

 User Response   Human Agent
```

## 🚀 Features

### 1. **Persona Detection**
- **Technical Expert**: Uses technical terminology, expects detailed debugging
- **Frustrated User**: Shows frustration, needs empathy and quick solutions
- **Business Executive**: Focuses on business impact, wants concise explanations

### 2. **Knowledge Base Retrieval (RAG)**
- Semantic chunking: Splits documents by embedding similarity
- FAISS vector database: Fast similarity search
- Reranking: Ensures top results are most relevant
- Sources tracked: Know where information comes from

### 3. **Persona-Adaptive Responses**
- Technical Expert: Deep technical detail, root-cause analysis
- Frustrated User: Empathetic tone, actionable steps, reassurance
- Business Executive: Business metrics, risk, timelines, conciseness

### 4. **Escalation Logic**
- Low confidence detection
- No KB match scenarios
- Frustration indicators
- Direct escalation keywords
- Handoff package generation

## 📋 System Components

### Backend (Python + FastAPI)

**Core Modules:**
- `models/rag.py` - FAISS-based RAG with semantic chunking
- `models/persona.py` - NVIDIA LLM-based persona detection
- `models/response_generator.py` - Persona-adaptive response generation
- `models/escalation.py` - Escalation logic and handoff package creation

**Knowledge Base:**
- `authentication.txt` - Auth, tokens, API keys
- `billing.txt` - Plans, payment, invoices
- `account_management.txt` - Profiles, teams, credentials
- `deployment.txt` - Deployment environments, processes
- `security.txt` - Security practices, compliance
- `troubleshooting.txt` - Common issues and solutions

**Endpoints:**
- `POST /support` - Process query through full pipeline
- `POST /escalate` - Escalate to human with handoff package
- `GET /health` - System health check
- `POST /init-kb` - Reinitialize knowledge base

### Frontend (Next.js + React)

**Components:**
- `ChatInterface` - Main chat UI and state management
- `MessageBubble` - Formatted messages with metadata
- `EscalationDialog` - Handoff package display and confirmation

**API Integration:**
- `lib/api.ts` - Type-safe API client for backend communication

## 🛠️ Installation

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
# .env file should include:
# NVIDIA_API_KEY=your_key
# NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
# NVIDIA_MODEL=meta/llama-3.3-70b-instruct
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set up environment
# .env.local should include:
# NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🎬 Running the System

### Terminal 1: Start Backend

```bash
cd backend
python main.py
```

Backend starts on `http://localhost:8000`
- Loads KB on startup (creates FAISS index)
- Initializes NVIDIA LLM connections
- Ready to receive support queries

### Terminal 2: Start Frontend

```bash
cd frontend
npm run dev
```

Frontend starts on `http://localhost:3000`
- Opens chat interface
- Connects to backend at `http://localhost:8000`

## 📊 Data Flow Example

### Input
```json
{
  "query": "My API keeps returning 401 Unauthorized errors"
}
```

### Step 1: Persona Detection
```json
{
  "persona": "Technical Expert",
  "confidence": 0.92,
  "reasoning": "Uses technical terminology (API, 401 error)"
}
```

### Step 2: KB Retrieval
```
Retrieved 3 chunks from authentication.txt:
- Token expiration and refresh handling
- API authentication methods
- Common 401 troubleshooting steps
```

### Step 3: Response Generation (Technical Expert Style)
```
A 401 Unauthorized response indicates authentication failure.
Verify: token expiration, refresh-token flow, Authorization headers,
clock skew. Check token validity with debugging tools. Ensure proper
header formatting: "Authorization: Bearer {token}"
```

### Step 4: Escalation Check
```json
{
  "escalate": false,
  "reason": "Adequate KB match with high confidence",
  "severity": "low"
}
```

## 🔄 Semantic Chunking Process

1. **Load Document**: Read full KB file
2. **Split Sentences**: Break into sentences
3. **Progressive Embedding**: Generate embeddings for each sentence
4. **Similarity Tracking**: Monitor cosine similarity between chunks
5. **Threshold Detection**: Create new chunk when similarity drops
6. **Result**: Semantically coherent chunks for better retrieval

## 📈 Performance Metrics

**Retrieval:**
- Vector search: ~1-2ms per query
- Reranking: ~50-100ms
- Total retrieval time: <150ms

**LLM Processing:**
- Persona detection: ~2-3 seconds
- Response generation: ~5-10 seconds
- Total response time: ~8-13 seconds

**Storage:**
- FAISS index: ~2-5MB (depends on KB size)
- Embeddings dimension: 384 (all-MiniLM-L6-v2)

## 🎓 Use Cases

### 1. Technical Support
```
User: "Getting 503 Service Unavailable on production"
→ Persona: Technical Expert
→ Response: Detailed debugging steps, service status, rollback procedures
```

### 2. Frustrated Customer
```
User: "This is absolutely unacceptable! I need this fixed NOW!"
→ Persona: Frustrated User
→ Response: Empathetic, acknowledge frustration, quick solutions
```

### 3. Executive Inquiry
```
User: "What's the impact of this outage on customers?"
→ Persona: Business Executive
→ Response: Business metrics, timelines, risk assessment
```

## 🚨 Escalation Scenarios

**Automatic escalation occurs when:**
1. Low persona confidence (<40%) - Uncertain classification
2. Low retrieval confidence (<50%) - No good KB match
3. No relevant KB content found - Zero results
4. Frustrated user + escalation keywords - "angry", "lawyer", "demand"
5. Business Executive with low confidence - High-value inquiry

**Handoff Package Includes:**
- Customer persona and confidence
- Original query
- Retrieved KB context
- Generated response
- Retrieval confidence score
- Conversation history
- Escalation timestamp
- Reason for escalation

## 🔐 Security Considerations

1. **API Keys**: Store NVIDIA API key in .env (never commit)
2. **CORS**: Configured for development (update for production)
3. **Input Validation**: Pydantic models validate all requests
4. **Rate Limiting**: Implement in production deployment
5. **KB Sensitivity**: Review KB content for sensitive information

## 🔄 KB Updates

To update the knowledge base:

1. **Edit KB Files**: Modify files in `backend/knowledge_base/`
2. **Reinitialize Index**:
   ```bash
   curl -X POST http://localhost:8000/init-kb
   ```
3. **Index Rebuilt**: FAISS index and metadata regenerated
4. **New Chunks**: Semantic chunking applied to updated content

## 🧪 Testing Queries

### Test Technical Expert
```
"I'm getting CORS errors on my API requests. 
The preflight OPTIONS request is returning 403. 
Where do I configure CORS headers?"
```

### Test Frustrated User
```
"I'm FURIOUS! Your platform is down AGAIN! 
This is unacceptable! I need a manager NOW!"
```

### Test Business Executive
```
"How long will this authentication issue impact our 
customer access? What's the SLA for resolution?"
```

### Test Escalation
```
"I've tried everything and nothing works! 
Escalate me to a human agent immediately!"
```

## 📝 API Reference

### POST /support
Process a customer support query

**Request:**
```json
{
  "query": "string",
  "conversation_history": [{"role": "user", "content": "..."}]
}
```

**Response:**
```json
{
  "query": "string",
  "persona": "Technical Expert|Frustrated User|Business Executive",
  "persona_confidence": 0.92,
  "response": "AI-generated response",
  "retrieval_confidence": 0.85,
  "retrieved_sources": ["authentication.txt"],
  "escalate": false,
  "escalation_reason": null
}
```

### POST /escalate
Escalate query with full handoff package

**Request:**
```json
{
  "query": "string",
  "conversation_history": []
}
```

**Response:**
```json
{
  "handoff_package": {
    "persona": "Frustrated User",
    "customer_query": "...",
    "retrieved_context": "...",
    "generated_response": "...",
    "persona_confidence": 0.9,
    "retrieval_confidence": 0.7,
    "summary": "...",
    "reason_for_escalation": "...",
    "escalation_timestamp": "2024-01-15T10:30:00",
    "conversation_history": []
  },
  "agent_assigned": "support-agent-001"
}
```

### GET /health
Check system health

**Response:**
```json
{
  "status": "healthy",
  "kb_loaded": true,
  "kb_chunks": 45
}
```

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Use secrets manager (AWS Secrets, GCP Secret Manager)
2. **CORS**: Restrict to specific origins
3. **Rate Limiting**: Implement per-user/IP limits
4. **Caching**: Cache common responses
5. **Monitoring**: Log all queries and responses
6. **Scaling**: Use load balancer for multiple backend instances
7. **Database**: Store conversation history in database
8. **Webhooks**: Notify agents of escalations

## 🤝 Contributing

To extend the system:

1. **Add KB Documents**: Create new .txt files in `knowledge_base/`
2. **Custom Personas**: Modify persona detection logic
3. **Response Styles**: Add persona-specific templates
4. **Escalation Rules**: Extend escalation logic
5. **Frontend Features**: Add new UI components

## 📞 Support

For issues or questions:
- Check backend logs: `backend/main.py` output
- Check frontend logs: Browser console
- Verify .env files are configured
- Test API: `curl http://localhost:8000/health`
- Test connectivity: Frontend console network tab

## 📄 License

MIT License - See LICENSE file for details

---

**Built with:**
- FastAPI (Backend)
- Next.js (Frontend)
- NVIDIA LLM (LLM)
- Sentence Transformers (Embeddings)
- FAISS (Vector Database)
- Tailwind CSS (Styling)
