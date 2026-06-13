# Architecture & Implementation Document

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│              Persona-Adaptive Support Agent System              │
└─────────────────────────────────────────────────────────────────┘

                    Frontend (Next.js)
                  ┌──────────────────────┐
                  │   ChatInterface      │
                  │  - Message History   │
                  │  - Input Processing  │
                  │  - State Management  │
                  └──────────┬───────────┘
                             │
                   HTTP / REST API
                             │
        ┌────────────────────┴────────────────────┐
        │         FastAPI Backend                 │
        │                                          │
        ├─ Persona Detector (NVIDIA LLM)          │
        ├─ RAG Pipeline (FAISS + Embeddings)      │
        ├─ Response Generator (Persona-Adaptive)  │
        ├─ Escalation Logic & Handoff             │
        └──────────┬────────────────────┬─────────┘
                   │                    │
         ┌─────────▼─────────┐  ┌──────▼──────────┐
         │  Knowledge Base   │  │  NVIDIA API     │
         │  (Text Files)     │  │  (LLM Service)  │
         └─────────┬─────────┘  └─────────────────┘
                   │
         ┌─────────▼─────────────┐
         │  Semantic Chunking    │
         │  - Split by sentences │
         │  - Embed chunks       │
         │  - Similarity based   │
         └─────────┬─────────────┘
                   │
         ┌─────────▼──────────────┐
         │   FAISS Vector DB      │
         │   - Fast similarity    │
         │   - Scalable indexing  │
         │   - Metadata tracking  │
         └────────────────────────┘
```

## Component Architecture

### 1. Backend Components

#### 1.1 RAG Pipeline (`models/rag.py`)

**Purpose:** Retrieve relevant knowledge base content using embeddings and FAISS

**Key Methods:**
- `_semantic_chunking()`: Split documents by embedding similarity
  - Loads full document
  - Splits into sentences
  - Generates embeddings
  - Monitors cosine similarity
  - Creates new chunk when similarity drops below threshold
  
- `load_kb()`: Build FAISS index from KB files
  - Load all .txt files from knowledge_base/
  - Apply semantic chunking to each
  - Generate embeddings (all-MiniLM-L6-v2)
  - Build FAISS L2 index
  - Save index + metadata
  
- `retrieve()`: Find top-k relevant chunks
  - Embed query with same model
  - Search FAISS index
  - Convert L2 distance to similarity
  - Return top-k results with scores
  
- `rerank()`: Reorder results for quality
  - Compute cross-similarity with query
  - Sort by relevance
  - Return top reranked results

**Data Flow:**
```
KB Files → Semantic Chunks → Embeddings → FAISS Index
           ↓
    Query → Embedding → FAISS Search → Retrieved Chunks → Rerank → Top Results
```

#### 1.2 Persona Detector (`models/persona.py`)

**Purpose:** Classify user into one of three personas

**Personas:**
1. **Technical Expert**
   - Keywords: debugging, API, error codes, logs, stack trace
   - Response style: Detailed technical depth
   
2. **Frustrated User**
   - Keywords: angry, frustrated, unacceptable, NOW
   - Response style: Empathy + quick solutions
   
3. **Business Executive**
   - Keywords: downtime, impact, customer, risk, timeline
   - Response style: Business metrics, concise

**Classification Process:**
- Use NVIDIA LLM with structured prompt
- Return JSON with persona, confidence, reasoning
- Confidence score helps escalation decisions

**Prompt Engineering:**
```
System: "You are an expert at classifying customer support inquiries.
Classify into: Technical Expert, Frustrated User, or Business Executive"

User: "My API keeps returning 401 Unauthorized"

Response JSON:
{
  "persona": "Technical Expert",
  "confidence": 0.92,
  "reasoning": "Uses technical terminology (API, 401 error)"
}
```

#### 1.3 Response Generator (`models/response_generator.py`)

**Purpose:** Generate persona-specific responses using NVIDIA LLM

**Three Response Templates:**

1. **Technical Expert**
   ```
   Use technical terminology
   Assume basic troubleshooting done
   Focus on root causes
   Provide detailed debugging guidance
   Reference APIs and system internals
   ```

2. **Frustrated User**
   ```
   Be warm and empathetic
   Acknowledge frustration
   Use simple language
   Provide quick actionable steps
   Offer reassurance
   ```

3. **Business Executive**
   ```
   Focus on business impact
   Be concise
   Mention risk and timelines
   Avoid deep technical details
   Use business terminology
   ```

**Response Pipeline:**
```
Query + Persona + KB Context → NVIDIA LLM → Persona-Specific Response
```

#### 1.4 Escalation Logic (`models/escalation.py`)

**Purpose:** Determine when to escalate to human support

**Escalation Triggers:**

1. **Low Persona Confidence** (<40%)
   - Reason: System uncertain about user type
   - Severity: MEDIUM

2. **Low Retrieval Confidence** (<50%)
   - Reason: KB doesn't have good answers
   - Severity: MEDIUM

3. **No Relevant KB Content**
   - Reason: Zero results or very low confidence
   - Severity: HIGH

4. **Frustrated User + Escalation Keywords**
   - Keywords: urgent, escalate, manager, lawyer
   - Severity: HIGH

5. **Business Executive + Low Confidence**
   - Reason: High-value inquiry needs accuracy
   - Severity: HIGH

**Handoff Package Contents:**
```json
{
  "persona": "Frustrated User",
  "customer_query": "Original question",
  "retrieved_context": "KB content used",
  "generated_response": "AI response",
  "persona_confidence": 0.9,
  "retrieval_confidence": 0.7,
  "summary": "Full summary for agent",
  "reason_for_escalation": "Why escalated",
  "escalation_timestamp": "ISO timestamp",
  "conversation_history": []
}
```

### 2. Frontend Components

#### 2.1 ChatInterface (`components/ChatInterface.tsx`)

**State Management:**
- `messages`: Array of chat messages with metadata
- `input`: Current text input
- `loading`: API call status
- `error`: Error messages
- `showEscalation`: Modal visibility
- `escalationData`: Handoff package data
- `systemHealth`: KB status

**Key Features:**
- Auto-scroll to latest message
- Loading indicator with spinner
- Error display with AlertCircle icon
- Automatic escalation handling
- System health display (KB chunks)

**Message Structure:**
```typescript
interface Message {
  id: string
  type: "user" | "agent"
  content: string
  persona?: string
  confidence?: number
  sources?: string[]
  isEscalated?: boolean
  timestamp: Date
  escalationData?: any
}
```

#### 2.2 MessageBubble (`components/MessageBubble.tsx`)

**Display Features:**
- User messages (blue, right-aligned)
- Agent messages (gray, left-aligned)
- Persona badge with color coding
- Confidence score percentage
- Retrieved sources display
- Escalation indicator
- Message timestamp

**Persona Colors:**
- Technical Expert: Blue
- Frustrated User: Red
- Business Executive: Purple

#### 2.3 EscalationDialog (`components/EscalationDialog.tsx`)

**Display Information:**
- Assigned agent details
- Escalation reason
- Persona & confidence
- Original query
- Generated response
- KB context
- Escalation timestamp

**Actions:**
- Copy summary to clipboard
- Download as text file
- Connect to agent button

### 3. API Endpoints

#### POST /support
**Process query through full pipeline**

Request:
```json
{
  "query": "user message",
  "conversation_history": []
}
```

Response:
```json
{
  "query": "user message",
  "persona": "Technical Expert",
  "persona_confidence": 0.92,
  "response": "generated response",
  "retrieval_confidence": 0.85,
  "retrieved_sources": ["authentication.txt"],
  "escalate": false,
  "escalation_reason": null
}
```

Pipeline:
1. Detect persona (2-3s)
2. Retrieve KB content (<200ms)
3. Generate response (5-10s)
4. Check escalation (<10ms)
5. Return result

#### POST /escalate
**Create handoff package and escalate**

Similar request/response with full HandoffPackage in response.

#### GET /health
**Check system status**

Response:
```json
{
  "status": "healthy",
  "kb_loaded": true,
  "kb_chunks": 45
}
```

## Knowledge Base Structure

### Documents

```
authentication.txt (1,684 chars)
- HTTP status codes (401, 403, 400)
- Token management (access/refresh)
- Authentication flow
- API key authentication
- Common issues
- Best practices

billing.txt (1,637 chars)
- Billing cycles
- Payment methods
- Subscription plans
- Invoice/disputes
- Usage tracking
- Downgrade/upgrade

account_management.txt (2,096 chars)
- Account setup
- Profile management
- Organization management
- API keys
- 2FA
- Account deletion

deployment.txt (2,109 chars)
- Deployment environments
- Deployment process
- Docker deployment
- Kubernetes deployment
- Database migration
- Monitoring and rollback

security.txt (2,058 chars)
- Security best practices
- Vulnerability management
- Access control
- API security
- Compliance standards
- Incident response

troubleshooting.txt (2,651 chars)
- Connection issues
- Authentication problems
- Rate limiting
- Performance issues
- Data consistency
- Common error codes
```

### Semantic Chunking Example

**Original Text:**
```
401 Unauthorized errors occur when access tokens are invalid or expired.
Refresh tokens should be used to obtain new access tokens.
API keys can be regenerated from the developer portal.
```

**After Semantic Chunking:**
```
Chunk 1:
"401 Unauthorized errors occur when access tokens are invalid or expired."
[Embedding: [0.1, 0.2, ..., 0.9]]

Chunk 2:
"Refresh tokens should be used to obtain new access tokens."
[Embedding: [0.15, 0.22, ..., 0.88]]

Chunk 3:
"API keys can be regenerated from the developer portal."
[Embedding: [0.12, 0.25, ..., 0.85]]
```

## Data Flow Example

### User: "I'm getting 401 errors"

**Step 1: Persona Detection**
```
Input: "I'm getting 401 errors"
↓
NVIDIA LLM Classification
↓
Output: Technical Expert (92% confidence)
```

**Step 2: KB Retrieval**
```
Query Embedding: [0.15, 0.22, ..., 0.88] (384-dim)
↓
FAISS Search (L2 distance)
↓
Retrieved:
1. "401 Unauthorized errors occur when access tokens are invalid"
2. "Check token expiration with debugging tools"
3. "API key regeneration from developer portal"
```

**Step 3: Response Generation**
```
Prompt Template (Technical Expert):
"Use technical terminology. Assume troubleshooting done.
Focus on root causes and debugging."

Input: Query + KB Context + Template
↓
NVIDIA LLM
↓
Output: "A 401 response indicates authentication failure.
Verify token expiration, refresh-token flow configuration..."
```

**Step 4: Escalation Check**
```
persona_confidence: 0.92 ✓ (>0.4)
retrieval_confidence: 0.87 ✓ (>0.5)
kb_results: 3 ✓ (>0)
escalation_keywords: none ✓
↓
Result: NO ESCALATION NEEDED
```

## Performance Characteristics

### Latency Breakdown
```
Persona Detection:    2-3 seconds (NVIDIA API)
KB Retrieval:         50-100ms (FAISS)
Response Generation:  5-10 seconds (NVIDIA API)
Escalation Check:     <10ms (Local)
──────────────────────────────────
Total:                8-15 seconds per query
```

### Storage
```
FAISS Index:          2-5 MB (45 chunks)
Embeddings:           384 dimensions
Metadata:             ~100 KB
Total:                ~2-5 MB per 1000 chunks
```

### Throughput
```
Single Instance:      ~4-6 queries/minute
Bottleneck:           NVIDIA API rate limits
Solution:             Add load balancer, queue system
```

## Security Considerations

1. **API Keys**
   - NVIDIA key in .env (never commit)
   - Use environment variables
   - Rotate keys regularly

2. **CORS**
   - Currently open (*)
   - In production: specific origins only

3. **Rate Limiting**
   - Implement per-IP/user limits
   - Prevent abuse
   - Queue long requests

4. **Data Privacy**
   - KB content review
   - No PII in queries
   - GDPR compliance

5. **Inference Limits**
   - Token limits enforced by NVIDIA API
   - Response truncation if needed
   - Timeout handling

## Extensibility

### Add New KB Documents
```
1. Create file: backend/knowledge_base/new_topic.txt
2. Restart backend (FAISS rebuilds)
3. System automatically chunks and indexes
```

### Add New Persona
```
1. Update PERSONAS in persona.py
2. Update classification prompt
3. Add response template in response_generator.py
4. Test classification accuracy
```

### Customize Escalation Rules
```
1. Edit check_escalation() in escalation.py
2. Adjust thresholds and triggers
3. Add new keywords to ESCALATION_KEYWORDS
```

## Production Deployment

### Kubernetes Manifest
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: support-agent
spec:
  replicas: 3
  template:
    spec:
      containers:
      - name: backend
        image: support-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: NVIDIA_API_KEY
          valueFrom:
            secretKeyRef:
              name: nvidia-secrets
              key: api-key
```

### Load Balancer Setup
```
Client Requests
    ↓
[nginx/AWS ALB]
    ↓
├─ Backend Instance 1 (8000)
├─ Backend Instance 2 (8001)
└─ Backend Instance 3 (8002)
    ↓
[Redis Queue] (optional)
```

### Monitoring
- Request latency
- Error rates
- Escalation rates
- KB hit rates
- NVIDIA API quota usage

## Testing Strategy

### Unit Tests
```python
test_persona_detection()
test_kb_retrieval()
test_escalation_logic()
test_response_generation()
```

### Integration Tests
```python
test_full_pipeline()
test_escalation_flow()
test_multiple_personas()
```

### Load Tests
```
Concurrent requests: 100
Duration: 5 minutes
Assertions: <5% error rate
```

---

**This architecture is designed to be:**
- Scalable: Multiple backend instances
- Extensible: Easy to add KB, personas, rules
- Maintainable: Clean separation of concerns
- Performant: Optimized retrieval and generation
- Secure: API key management and CORS control
