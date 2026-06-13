# Quick Start Guide

## Prerequisites
- Python 3.9+
- Node.js 18+
- NVIDIA API Key (already configured in .env)

## Step 1: Start the Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**Expected Output:**
```
Starting up Persona-Adaptive Support Agent...
✓ RAG pipeline initialized
✓ Persona detector initialized
✓ Response generator initialized
✓ Escalation logic initialized

✅ All components initialized successfully!
```

Backend runs on: `http://localhost:8000`

## Step 2: Start the Frontend

```powershell
cd frontend
npm install
npm run dev
```

**Expected Output:**
```
ready - started server on 0.0.0.0:3000
```

Frontend runs on: `http://localhost:3000`

## Step 3: Test the System

Open browser to `http://localhost:3000` and try:

1. **Technical Query:**
   ```
   "I'm getting 401 Unauthorized errors on API calls. 
    How do I fix this?"
   ```
   Expected: Detailed technical response

2. **Frustrated Query:**
   ```
   "This is unacceptable! I'm so frustrated! 
    I need help NOW!"
   ```
   Expected: Empathetic, quick solution response

3. **Business Query:**
   ```
   "How long will this issue impact our customer access?"
   ```
   Expected: Business-focused response with timelines

## Troubleshooting

### Backend won't start
```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Kill process if needed
taskkill /PID <PID> /F

# Restart backend
python main.py
```

### Frontend won't connect to backend
- Check `.env.local` has `NEXT_PUBLIC_API_URL=http://localhost:8000`
- Clear browser cache
- Check browser console for errors
- Verify backend is running on port 8000

### NVIDIA API errors
- Verify NVIDIA_API_KEY in `backend/.env`
- Check API key is not expired
- Verify `NVIDIA_BASE_URL` and `NVIDIA_MODEL` are correct

### KB not loading
- Check KB files exist in `backend/knowledge_base/`
- Delete `backend/vector_db/` folder and restart backend
- Check backend logs for errors

## File Structure

```
Customer Support Agent/
├── backend/
│   ├── main.py
│   ├── .env
│   ├── requirements.txt
│   ├── models/
│   │   ├── rag.py
│   │   ├── persona.py
│   │   ├── response_generator.py
│   │   └── escalation.py
│   ├── knowledge_base/
│   │   ├── authentication.txt
│   │   ├── billing.txt
│   │   ├── account_management.txt
│   │   ├── deployment.txt
│   │   ├── security.txt
│   │   └── troubleshooting.txt
│   └── vector_db/
│       ├── faiss_index.bin
│       └── metadata.json
├── frontend/
│   ├── package.json
│   ├── .env.local
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── next.config.js
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── globals.css
│   ├── components/
│   │   ├── ChatInterface.tsx
│   │   ├── MessageBubble.tsx
│   │   └── EscalationDialog.tsx
│   └── lib/
│       └── api.ts
└── README.md
```

## Key Features to Try

### 1. Persona Detection
System automatically classifies users:
- Technical Expert: "debugging", "API", "error codes"
- Frustrated User: "angry", "unacceptable", "NOW"
- Business Executive: "downtime", "impact", "timeline"

### 2. Knowledge Base Retrieval
System retrieves relevant information from KB:
- Shows source document
- Displays retrieval confidence
- Reranks for best relevance

### 3. Persona-Adaptive Responses
Same question, different response based on persona:
- Technical: Deep technical detail
- Frustrated: Empathy + quick fix
- Executive: Business metrics

### 4. Escalation
System escalates when:
- KB doesn't have answer
- User is frustrated
- Escalation keywords detected
- Low confidence

Try: "I need to speak to a manager!"

### 5. Handoff Package
When escalated:
- Persona information
- Original query
- KB context
- Generated response
- Confidence scores
- Timestamp

## API Endpoints

### Check Health
```bash
curl http://localhost:8000/health
```

### Send Query
```bash
curl -X POST http://localhost:8000/support \
  -H "Content-Type: application/json" \
  -d '{"query": "How do I reset my password?"}'
```

### Escalate Query
```bash
curl -X POST http://localhost:8000/escalate \
  -H "Content-Type: application/json" \
  -d '{"query": "I need human support NOW!"}'
```

## Next Steps

1. **Add More KB Documents**: Create new .txt files in `knowledge_base/`
2. **Customize Response Styles**: Edit persona prompts in `response_generator.py`
3. **Adjust Escalation Rules**: Modify `escalation.py` logic
4. **Deploy to Production**: Configure secrets, CORS, rate limiting
5. **Add Database**: Store conversation history
6. **Add Analytics**: Track persona distribution, escalation rates

## Performance Notes

- First query takes ~10-15 seconds (model loading)
- Subsequent queries take ~8-12 seconds
- KB search: <200ms
- FAISS is fast even with thousands of chunks
- Scale: Can handle 1000+ concurrent users with load balancer

## Common Issues

| Issue | Solution |
|-------|----------|
| "Connection refused" | Backend not running, check port 8000 |
| "API key invalid" | Verify NVIDIA_API_KEY in .env |
| "KB not loaded" | Delete vector_db/, restart backend |
| "CORS error" | Frontend .env has wrong API URL |
| "Slow responses" | Normal - LLM takes time, patience! |

## Support

- Check README.md for full documentation
- Review backend logs for errors
- Check browser console for frontend issues
- Test API directly with curl commands

Enjoy your Persona-Adaptive Support Agent! 🚀
