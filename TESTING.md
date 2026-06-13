# Testing & Examples Guide

## API Testing with cURL

### 1. Health Check
```bash
# Check system health
curl http://localhost:8000/health

# Expected Response:
# {
#   "status": "healthy",
#   "kb_loaded": true,
#   "kb_chunks": 45
# }
```

### 2. Technical Expert Query
```bash
curl -X POST http://localhost:8000/support \
  -H "Content-Type: application/json" \
  -d '{
    "query": "I am getting CORS errors on my API requests. The preflight OPTIONS request is returning 403. Where do I configure CORS headers?",
    "conversation_history": []
  }'

# Expected Response:
# {
#   "query": "I am getting CORS errors...",
#   "persona": "Technical Expert",
#   "persona_confidence": 0.95,
#   "response": "CORS errors typically indicate... [detailed technical response]",
#   "retrieval_confidence": 0.82,
#   "retrieved_sources": ["deployment.txt", "troubleshooting.txt"],
#   "escalate": false,
#   "escalation_reason": null
# }
```

### 3. Frustrated User Query
```bash
curl -X POST http://localhost:8000/support \
  -H "Content-Type: application/json" \
  -d '{
    "query": "I AM FURIOUS! Your platform is DOWN AGAIN! This is UNACCEPTABLE! I have customers waiting! I need a manager RIGHT NOW!",
    "conversation_history": []
  }'

# Expected Response:
# {
#   "query": "I AM FURIOUS!...",
#   "persona": "Frustrated User",
#   "persona_confidence": 0.98,
#   "response": "I sincerely apologize for this frustrating situation... [empathetic response]",
#   "retrieval_confidence": 0.75,
#   "retrieved_sources": ["troubleshooting.txt"],
#   "escalate": true,
#   "escalation_reason": "Frustrated user + escalation keywords: urgent, escalate, manager"
# }
```

### 4. Business Executive Query
```bash
curl -X POST http://localhost:8000/support \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How long will this authentication issue impact our customer access? What is the SLA for resolution?",
    "conversation_history": []
  }'

# Expected Response:
# {
#   "query": "How long will this authentication issue...",
#   "persona": "Business Executive",
#   "persona_confidence": 0.87,
#   "response": "This issue may temporarily affect user authentication and customer access... [business-focused response]",
#   "retrieval_confidence": 0.78,
#   "retrieved_sources": ["security.txt", "deployment.txt"],
#   "escalate": false,
#   "escalation_reason": null
# }
```

### 5. Escalation Example
```bash
curl -X POST http://localhost:8000/escalate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "I need immediate escalation! This is a critical issue!",
    "conversation_history": []
  }'

# Expected Response:
# {
#   "handoff_package": {
#     "persona": "Frustrated User",
#     "customer_query": "I need immediate escalation! This is a critical issue!",
#     "retrieved_context": "[KB content retrieved]",
#     "generated_response": "[AI response generated]",
#     "persona_confidence": 0.92,
#     "retrieval_confidence": 0.65,
#     "summary": "[Full summary for agent]",
#     "reason_for_escalation": "Escalation keywords detected: urgent, escalate, critical",
#     "escalation_timestamp": "2024-01-15T10:30:00.123456",
#     "conversation_history": []
#   },
#   "agent_assigned": "support-agent-001"
# }
```

## Frontend Testing

### Test Personas in Chat

Copy/paste these messages to test different personas:

#### Test 1: Technical Expert
```
I'm implementing OAuth2 flow for my API. I'm getting 
"invalid_client" error even though my client_id and 
client_secret are correct. I've verified the endpoint, 
checked the request format... what could be the issue?
```

Expected: Technical response with debugging steps

#### Test 2: Frustrated User
```
This is ridiculous! I've been trying to reset my password 
for 20 minutes and nothing is working! Your system is 
BROKEN! I'm so angry right now! Why is this so difficult?!
```

Expected: Empathetic response with quick solutions, possible escalation

#### Test 3: Business Executive
```
I need to understand the impact of our API rate limiting 
on customer experience. What's the current behavior and how 
does it affect our SLA?
```

Expected: Business-focused response about SLA and customer impact

#### Test 4: Escalation Trigger
```
escalate immediately manager human support urgent critical
```

Expected: Automatic escalation with handoff package

### Testing Workflow

1. **Open Frontend**
   - Navigate to http://localhost:3000
   - See welcome message with features

2. **Send Query**
   - Type a test message
   - Click Send
   - Watch loading indicator

3. **Verify Response**
   - Check persona detected
   - Check confidence score
   - Verify sources displayed
   - Read generated response

4. **Test Escalation**
   - If escalate=true, escalation dialog appears
   - Review handoff package
   - Click "Connect to Agent"

5. **Conversation History**
   - Messages persist in chat
   - Each message shows timestamp
   - Escalation marked clearly

## Performance Testing

### Measure Query Time
```bash
#!/bin/bash
time curl -X POST http://localhost:8000/support \
  -H "Content-Type: application/json" \
  -d '{"query": "How do I enable 2FA?"}'

# Example output:
# real    0m8.234s
# user    0m0.012s
# sys     0m0.008s
```

### Load Testing with Apache Bench
```bash
# 100 requests, 10 concurrent
ab -n 100 -c 10 -p query.json -T application/json \
  http://localhost:8000/support

# Results show:
# - Requests per second
# - Average latency
# - Failed requests
# - Throughput
```

### Monitor Resources
```bash
# Terminal 1: Watch backend CPU/Memory
watch -n 1 'ps aux | grep python'

# Terminal 2: Send test queries
while true; do
  curl -X POST http://localhost:8000/support \
    -H "Content-Type: application/json" \
    -d '{"query": "How to reset password?"}' 2>/dev/null
  sleep 2
done
```

## Debugging

### Backend Issues

#### Issue: KB not loading
```
Check: Is vector_db/ directory writable?
Solution: 
  rm -rf backend/vector_db/
  python main.py
```

#### Issue: NVIDIA API errors
```
Check: Is NVIDIA_API_KEY valid?
Solution:
  1. Verify .env file
  2. Test API manually
  3. Check rate limits
```

#### Issue: High latency
```
Check: Backend logs for timing
Solution:
  1. NVIDIA API might be slow
  2. Network latency check
  3. Model loading delay (first call)
```

### Frontend Issues

#### Issue: "Connection refused"
```
Check: Backend running on port 8000?
Solution:
  curl http://localhost:8000/health
```

#### Issue: API returns 500
```
Check: Backend logs for errors
Debug:
  1. Try health check
  2. Verify .env setup
  3. Check KB files exist
```

#### Issue: CORS errors
```
Check: .env.local has correct API_URL
Solution:
  NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Quality Metrics

### Persona Detection Accuracy
```
Test 100 queries across all personas
Expected: >90% accuracy for each persona
Method: Manual review or labeled test set
```

### Retrieval Quality
```
Measure: Retrieved chunks relevance to query
Expected: >80% of top results relevant
Method: NDCG (Normalized Discounted Cumulative Gain)
```

### Response Quality
```
Measure: Persona-specific response appropriateness
Expected: >85% appropriate responses
Method: Manual review by domain expert
```

### Escalation Accuracy
```
Measure: False positive/negative rate
Expected: <5% false positives, <10% false negatives
Method: Test with known escalation triggers
```

## Batch Testing

### Test Multiple Queries
```python
# test_queries.py
import requests
import json
import time

test_cases = [
    {
        "query": "How do I reset my password?",
        "expected_persona": "Technical Expert" or "Frustrated User"
    },
    {
        "query": "Is your system down?!",
        "expected_escalation": True
    },
    # ... more test cases
]

for test in test_cases:
    response = requests.post(
        "http://localhost:8000/support",
        json={"query": test["query"]}
    )
    data = response.json()
    print(f"Query: {test['query']}")
    print(f"Persona: {data['persona']}")
    print(f"Escalate: {data['escalate']}")
    print(f"Confidence: {data['persona_confidence']:.2%}")
    print("---")
    time.sleep(1)
```

### Expected Test Scenarios
```
1. Simple Authentication Query
   Input: "How do I reset my password?"
   Expected: Technical Expert or Frustrated User, no escalation

2. Technical Debugging
   Input: "Getting CORS 403 on OPTIONS requests"
   Expected: Technical Expert, high confidence, no escalation

3. Billing Issue
   Input: "Why am I being charged twice?"
   Expected: Frustrated User, possible escalation

4. Business Impact
   Input: "What's the customer impact of this outage?"
   Expected: Business Executive, no escalation

5. Escalation Force
   Input: "I need a lawyer I'm suing you"
   Expected: Frustrated User, ESCALATION=true

6. No KB Match
   Input: "Something very specific not in KB"
   Expected: Any persona, low retrieval confidence, escalation
```

## Continuous Testing

### Automated Health Checks
```bash
#!/bin/bash
# Run every 5 minutes
while true; do
  status=$(curl -s http://localhost:8000/health | jq .status)
  if [ "$status" != '"healthy"' ]; then
    echo "Alert: Backend unhealthy at $(date)"
  fi
  sleep 300
done
```

### Log Monitoring
```bash
# Terminal: Watch backend logs
tail -f backend.log | grep -i error

# Terminal: Watch for escalations
tail -f backend.log | grep -i escalat
```

### Metrics Collection
```python
# Collect metrics every hour
# - Average response time
# - Escalation rate
# - Persona distribution
# - KB hit rate
# - API error rate
```

## Production Testing Checklist

- [ ] Load test with 100+ concurrent users
- [ ] Test with 10,000+ KB chunks
- [ ] Verify NVIDIA API rate limits
- [ ] Test network failover
- [ ] Verify logs persist properly
- [ ] Check database backups
- [ ] Test escalation assignment
- [ ] Verify GDPR compliance
- [ ] Test PII detection/redaction
- [ ] Security scanning (OWASP)
- [ ] Performance benchmarking
- [ ] Chaos engineering tests

## Troubleshooting Checklist

| Symptom | Cause | Solution |
|---------|-------|----------|
| All queries return error 500 | KB not loaded | Delete vector_db/, restart |
| Slow responses | NVIDIA API slow | Check rate limits, wait time |
| "Connection refused" | Backend not running | Start backend on port 8000 |
| CORS errors | Wrong API URL | Update .env.local |
| Incorrect personas | Model issues | Check NVIDIA API key |
| High escalation rate | Low KB quality | Review/expand KB |
| OOM errors | Index too large | Reduce KB or increase RAM |
| No results on search | Query too unique | Add relevant KB |

---

Ready to test? Start with the Quick Start guide and then try these examples!
