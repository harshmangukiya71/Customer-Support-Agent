# Project Directory Structure

```
Customer Support Agent/
│
├── 📄 README.md                          (10.6 KB) - Main documentation
├── 📄 QUICKSTART.md                      (5.7 KB) - 5-minute setup guide
├── 📄 ARCHITECTURE.md                    (14.5 KB) - System design
├── 📄 TESTING.md                         (11.1 KB) - Testing guide
├── 📄 IMPLEMENTATION_SUMMARY.md          (12.2 KB) - Project summary
├── 📄 DEPLOYMENT_CHECKLIST.md            (9.8 KB) - Launch checklist
├── 📄 .gitignore                         (561 B) - Git exclusions
│
│
├── 📂 backend/                           (FastAPI Application)
│   │
│   ├── 📄 main.py                        (9.5 KB)
│   │   └── FastAPI application
│   │   ├── Startup/shutdown events
│   │   ├── Health check endpoint
│   │   ├── Support query endpoint (/support)
│   │   ├── Escalation endpoint (/escalate)
│   │   └── KB initialization endpoint
│   │
│   ├── 📄 .env                           (406 B)
│   │   ├── NVIDIA_API_KEY
│   │   ├── NVIDIA_BASE_URL
│   │   ├── NVIDIA_MODEL
│   │   ├── EMBEDDING_MODEL
│   │   └── Configuration parameters
│   │
│   ├── 📄 requirements.txt                (283 B)
│   │   ├── fastapi==0.104.1
│   │   ├── sentence-transformers==2.2.2
│   │   ├── faiss-cpu==1.7.4
│   │   ├── numpy==1.24.3
│   │   └── Other dependencies
│   │
│   ├── 📂 models/                        (Core Logic)
│   │   │
│   │   ├── 📄 __init__.py               (18 B)
│   │   │   └── Package marker
│   │   │
│   │   ├── 📄 rag.py                    (7.8 KB)
│   │   │   ├── RAGPipeline class
│   │   │   ├── Semantic chunking
│   │   │   │   ├── _semantic_chunking()
│   │   │   │   └── Embedding similarity based splitting
│   │   │   ├── Knowledge base loading
│   │   │   │   ├── load_kb()
│   │   │   │   └── FAISS index building
│   │   │   ├── Retrieval
│   │   │   │   ├── retrieve()
│   │   │   │   └── L2 distance to similarity conversion
│   │   │   ├── Reranking
│   │   │   │   └── rerank()
│   │   │   └── Global instance initialization
│   │   │
│   │   ├── 📄 persona.py                (4.4 KB)
│   │   │   ├── PersonaResult model
│   │   │   ├── PersonaDetector class
│   │   │   │   ├── NVIDIA LLM classification
│   │   │   │   ├── Structured prompt engineering
│   │   │   │   └── JSON response parsing
│   │   │   ├── Three personas classification
│   │   │   │   ├── Technical Expert
│   │   │   │   ├── Frustrated User
│   │   │   │   └── Business Executive
│   │   │   └── Async detection with httpx
│   │   │
│   │   ├── 📄 response_generator.py     (4.2 KB)
│   │   │   ├── GeneratedResponse model
│   │   │   ├── ResponseGenerator class
│   │   │   │   ├── Persona-specific system prompts
│   │   │   │   ├── NVIDIA LLM response generation
│   │   │   │   └── get_system_prompt()
│   │   │   ├── Three response templates
│   │   │   │   ├── Technical Expert template
│   │   │   │   ├── Frustrated User template
│   │   │   │   └── Business Executive template
│   │   │   └── Async generation with httpx
│   │   │
│   │   └── 📄 escalation.py             (6.1 KB)
│   │       ├── EscalationCheck model
│   │       ├── HandoffPackage model
│   │       ├── EscalationLogic class
│   │       │   ├── check_escalation()
│   │       │   │   ├── Low confidence triggers
│   │       │   │   ├── Low retrieval confidence
│   │       │   │   ├── Frustration detection
│   │       │   │   ├── Keyword matching
│   │       │   │   └── Severity scoring
│   │       │   ├── _detect_escalation_keywords()
│   │       │   ├── create_handoff_package()
│   │       │   └── Global instance initialization
│   │       └── Handoff package for human agents
│   │
│   ├── 📂 knowledge_base/                (6 Documents, 12 KB)
│   │   │
│   │   ├── 📄 authentication.txt         (1.7 KB)
│   │   │   ├── HTTP Status Codes (401, 403, 400)
│   │   │   ├── Token Management
│   │   │   ├── Authentication Flow
│   │   │   ├── API Key Authentication
│   │   │   ├── Common Issues and Solutions
│   │   │   └── Security Best Practices
│   │   │
│   │   ├── 📄 billing.txt                (1.6 KB)
│   │   │   ├── Billing Cycles
│   │   │   ├── Payment Methods
│   │   │   ├── Subscription Plans
│   │   │   ├── Invoice and Billing Issues
│   │   │   ├── Usage and Overages
│   │   │   └── Downgrade/Upgrade
│   │   │
│   │   ├── 📄 account_management.txt     (2.1 KB)
│   │   │   ├── Account Setup
│   │   │   ├── Profile Management
│   │   │   ├── Organization Management
│   │   │   ├── API Keys and Credentials
│   │   │   ├── Two-Factor Authentication (2FA)
│   │   │   └── Account Deletion
│   │   │
│   │   ├── 📄 deployment.txt             (2.1 KB)
│   │   │   ├── Deployment Environments
│   │   │   ├── Deployment Process
│   │   │   ├── Docker Deployment
│   │   │   ├── Kubernetes Deployment
│   │   │   ├── Database Migration
│   │   │   └── Monitoring and Rollback
│   │   │
│   │   ├── 📄 security.txt               (2.1 KB)
│   │   │   ├── Security Best Practices
│   │   │   ├── Vulnerability Management
│   │   │   ├── Access Control
│   │   │   ├── API Security
│   │   │   ├── Compliance Standards
│   │   │   └── Incident Response
│   │   │
│   │   └── 📄 troubleshooting.txt        (2.7 KB)
│   │       ├── API Connection Issues
│   │       ├── Authentication Problems
│   │       ├── Rate Limiting
│   │       ├── Performance Issues
│   │       ├── Data Consistency
│   │       └── Common Error Codes
│   │
│   └── 📂 vector_db/                     (Generated on Startup)
│       ├── faiss_index.bin               (FAISS Vector Index)
│       └── metadata.json                 (Chunk Metadata)
│
│
├── 📂 frontend/                          (Next.js Application)
│   │
│   ├── 📄 package.json                   (713 B)
│   │   ├── Dependencies
│   │   │   ├── next
│   │   │   ├── react
│   │   │   ├── axios
│   │   │   ├── lucide-react
│   │   │   └── tailwindcss
│   │   └── Scripts (dev, build, start, lint)
│   │
│   ├── 📄 .env.local                     (43 B)
│   │   └── NEXT_PUBLIC_API_URL=http://localhost:8000
│   │
│   ├── 📄 tsconfig.json                  (672 B)
│   │   ├── TypeScript configuration
│   │   ├── Path aliases (@/*)
│   │   └── React JSX support
│   │
│   ├── 📄 tailwind.config.js             (225 B)
│   │   ├── Content paths
│   │   └── Theme extension
│   │
│   ├── 📄 postcss.config.js              (168 B)
│   │   ├── Tailwind CSS
│   │   └── Autoprefixer
│   │
│   ├── 📄 next.config.js                 (146 B)
│   │   ├── React strict mode
│   │   └── SWC minification
│   │
│   ├── 📂 app/                           (Next.js Pages)
│   │   │
│   │   ├── 📄 layout.tsx                 (530 B)
│   │   │   ├── RootLayout component
│   │   │   ├── Metadata configuration
│   │   │   └── Inter font import
│   │   │
│   │   ├── 📄 page.tsx                   (168 B)
│   │   │   ├── Home page component
│   │   │   └── ChatInterface integration
│   │   │
│   │   └── 📄 globals.css                (447 B)
│   │       ├── Tailwind directives
│   │       ├── Global styles
│   │       ├── Scrollbar styling
│   │       └── HTML/body configuration
│   │
│   ├── 📂 components/                    (React Components)
│   │   │
│   │   ├── 📄 ChatInterface.tsx          (7.6 KB)
│   │   │   ├── Main chat component
│   │   │   ├── State management
│   │   │   │   ├── messages
│   │   │   │   ├── input
│   │   │   │   ├── loading
│   │   │   │   ├── error
│   │   │   │   ├── escalation modal
│   │   │   │   └── system health
│   │   │   ├── Event handlers
│   │   │   │   ├── handleSendMessage()
│   │   │   │   └── handleEscalation()
│   │   │   ├── Effects
│   │   │   │   ├── Health check on mount
│   │   │   │   └── Auto-scroll to bottom
│   │   │   ├── Welcome message
│   │   │   ├── Input area with send button
│   │   │   ├── Loading indicator
│   │   │   ├── Error display
│   │   │   └── Message list
│   │   │
│   │   ├── 📄 MessageBubble.tsx          (2.6 KB)
│   │   │   ├── Message display component
│   │   │   ├── Message types
│   │   │   │   ├── User (blue, right)
│   │   │   │   └── Agent (gray, left)
│   │   │   ├── Persona information
│   │   │   │   ├── Persona badge
│   │   │   │   ├── Confidence display
│   │   │   │   └── Color coding
│   │   │   ├── Retrieved sources display
│   │   │   ├── Escalation indicator
│   │   │   ├── Timestamp display
│   │   │   └── Styling and layout
│   │   │
│   │   └── 📄 EscalationDialog.tsx       (6.5 KB)
│   │       ├── Escalation modal component
│   │       ├── Modal header
│   │       │   ├── AlertTriangle icon
│   │       │   └── Title
│   │       ├── Content sections
│   │       │   ├── Agent assignment
│   │       │   ├── Escalation reason
│   │       │   ├── Persona information
│   │       │   ├── Retrieval confidence
│   │       │   ├── Customer query
│   │       │   ├── Generated response
│   │       │   ├── KB context
│   │       │   └── Timestamp
│   │       ├── Actions
│   │       │   ├── Copy to clipboard
│   │       │   ├── Download as file
│   │       │   └── Connect to agent button
│   │       └── Accessibility features
│   │
│   └── 📂 lib/                           (Utilities)
│       │
│       └── 📄 api.ts                     (2.4 KB)
│           ├── Axios instance setup
│           ├── SupportQueryResponse type
│           ├── HandoffPackage type
│           ├── EscalationResponse type
│           ├── SupportAPI class
│           │   ├── sendQuery()
│           │   ├── escalateQuery()
│           │   └── checkHealth()
│           └── Global instance export
│
│
└── 📂 .git/                              (Version Control)
    └── (Git repository - auto-created)

```

## File Statistics

### By Type
- Python Files: 5 (.py)
- TypeScript Files: 6 (.tsx, .ts)
- Configuration Files: 7
- Documentation Files: 6 (.md)
- Knowledge Base: 6 (.txt)
- CSS Files: 1 (.css)
- JSON Files: 1 (package.json)

### By Size
- Backend Code: ~32 KB
- Frontend Code: ~19 KB
- Knowledge Base: ~12 KB
- Configuration: ~3 KB
- Documentation: ~72 KB
- **Total: ~138 KB** (without node_modules, vector_db)

### By Component
- API Endpoints: 3
- React Components: 3
- Python Modules: 5
- Knowledge Base Docs: 6
- Configuration Files: 7
- Documentation Files: 6

## Key Files to Modify

### For KB Updates
- `backend/knowledge_base/*.txt` - Add/edit knowledge base content

### For Persona Customization
- `backend/models/persona.py` - Update persona detection prompts
- `backend/models/response_generator.py` - Customize response styles

### For Escalation Rules
- `backend/models/escalation.py` - Adjust escalation thresholds

### For Frontend Styling
- `frontend/app/globals.css` - Global CSS
- Component files - Component-specific styling

### For API Configuration
- `backend/.env` - NVIDIA API settings
- `frontend/.env.local` - Frontend API URL

## Dependencies

### Python Dependencies (13 packages)
- fastapi, uvicorn
- pydantic
- sentence-transformers
- faiss-cpu
- numpy
- requests, httpx
- python-dotenv
- langchain, langchain-community

### JavaScript Dependencies (5 packages)
- next, react, react-dom
- axios
- lucide-react, classnames

### Development Dependencies
- TypeScript
- Tailwind CSS, PostCSS, autoprefixer
- ESLint
- Node types

---

**Total Project Structure**: Well-organized, modular, and production-ready
**Scalability**: Easy to extend components and add new features
**Maintainability**: Clear separation of concerns, comprehensive documentation
**Deployment**: Ready for containerization and cloud deployment
