# Clinical Trial AI System

Production-ready LangChain application for clinical trial protocol management and patient eligibility screening.

## 📋 Overview

This system automates three critical clinical trial workflows:

1. **Protocol Parser Agent**: Extracts structured inclusion/exclusion criteria from trial protocols
2. **Patient Matcher Agent**: Evaluates patient records for trial eligibility with confidence scoring
3. **Compliance Monitor Agent**: Tracks enrolled patients for protocol deviations in real-time

### Key Features

- ✅ HIPAA-compliant audit trails (immutable logging)
- ✅ PII masking and encryption
- ✅ Role-based access control (RBAC: Coordinator, Physician, Sponsor, Admin)
- ✅ LLM-powered reasoning with full chain-of-thought tracing
- ✅ Mock EHR integration (ready for real FHIR API)
- ✅ PostgreSQL + Pinecone vector store for scalability
- ✅ FastAPI with async support
- ✅ Docker containerization

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended for MVP)

```bash
# Clone/setup repository
cd clinical_trial_app

# Create .env from template
cp .env.example .env

# Update API keys in .env
# OPENAI_API_KEY=sk-...
# ANTHROPIC_API_KEY=sk-ant-...

# Start all services
docker-compose up -d

# Wait for services to be healthy
sleep 10

# Check health
curl http://localhost:8000/health
```

**Services Running:**
- App: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### Option 2: Local Development Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Start PostgreSQL and Redis (requires Docker or local installation)
docker-compose up postgres redis -d

# Run migrations (if using Alembic)
alembic upgrade head

# Start application
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 📚 API Documentation

Once running, visit: **http://localhost:8000/docs** (Swagger UI)

### Core Endpoints

#### 1. Authentication

```bash
# Login to get JWT token
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "coordinator@site1.com",
    "password": "password"
  }'

# Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### 2. Create Trial

```bash
curl -X POST http://localhost:8000/trials \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {token}" \
  -d '{
    "trial_number": "TRIAL-2026-001",
    "protocol_title": "Phase 3 Diabetes Management Study",
    "sponsor": "Clinical Research Inc.",
    "protocol_text": "Full protocol document text here..."
  }'
```

#### 3. Upload & Parse Protocol

```bash
curl -X POST http://localhost:8000/trials/{trial_id}/parse-protocol \
  -H "Authorization: Bearer {token}" \
  -F "file=@protocol.pdf"

# Response:
{
  "status": "success",
  "audit_id": "AUD-20260407-143522",
  "trial_id": "trial-uuid",
  "criteria_count": 12,
  "message": "Protocol successfully parsed"
}
```

#### 4. Screen Patient for Eligibility

```bash
curl -X POST http://localhost:8000/screenings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {token}" \
  -d '{
    "trial_id": "trial-uuid",
    "patient_id": "PATIENT-12345",
    "screened_by": "user-uuid"
  }'

# Response:
{
  "status": "success",
  "audit_id": "AUD-20260407-143545",
  "trial_id": "trial-uuid",
  "patient_id_hash": "sha256_hash",
  "eligibility_score": 87,
  "recommendation": "ELIGIBLE",
  "confidence": 0.94,
  "criteria_evaluation": [
    {
      "criterion": "Age 18-75",
      "met": true,
      "evidence": "Patient age: 68",
      "confidence": 0.99
    },
    ...
  ]
}
```

#### 5. Monitor Patient Compliance

```bash
curl -X POST http://localhost:8000/compliance/check \
  -H "Authorization: Bearer {token}" \
  -d '{
    "trial_id": "trial-uuid",
    "patient_id": "PATIENT-12345"
  }'

# Response:
{
  "status": "success",
  "audit_id": "AUD-20260407-143600",
  "report": {
    "deviations": [
      {
        "criterion": "eGFR > 30",
        "deviation": "eGFR dropped to 20 (severe renal impairment)",
        "severity": "HIGH",
        "evidence": "Lab result 2026-04-07"
      }
    ],
    "alerts": [
      {
        "type": "protocol_deviation",
        "message": "Patient no longer meets inclusion criteria",
        "escalate_to": "coordinator"
      }
    ],
    "overall_status": "non_compliant"
  }
}
```

#### 6. Retrieve Audit Logs (Admin/Sponsor only)

```bash
curl -X GET "http://localhost:8000/audit-logs?trial_id={trial_id}&limit=50" \
  -H "Authorization: Bearer {token}"
```

## 🏗️ Project Structure

```
clinical_trial_app/
├── main.py                 # FastAPI application (routes, endpoints)
├── agents.py               # LangChain agent implementations
├── models.py               # SQLAlchemy ORM models
├── database.py             # Database connection & setup
├── config.py               # Settings management
├── tools.py                # Tool implementations for agents
├── utils.py                # Utility functions (hashing, validation, etc.)
├── requirements.txt        # Python dependencies
├── .env.example             # Environment variables template
├── Dockerfile              # Container image
├── docker-compose.yml      # Local dev environment
└── README.md               # This file
```

## 🔐 HIPAA & Security

### PII Protection

- ✅ Patient IDs hashed with SHA256 (deterministic for audit consistency)
- ✅ No SSN/full DOB in logs; token-based encryption
- ✅ AES-256 encryption for database columns (with KMS in production)
- ✅ Automatic masking of emails, phone numbers, MRNs in audit trails

### Audit Trail

Every decision is logged immutably:

```json
{
  "audit_id": "AUD-20260407-143522",
  "timestamp": "2026-04-07T14:35:22Z",
  "user_id_hash": "sha256_hash",
  "user_role": "coordinator",
  "action": "patient_screened",
  "patient_id_hash": "sha256_hash",
  "trial_id": "trial-uuid",
  "decision": "eligible",
  "confidence": 0.94,
  "llm_model": "claude-3-5-sonnet",
  "reasoning_trace": "Full chain-of-thought for FDA inspection"
}
```

### Authentication

- JWT-based (HS256)
- 30-minute access token expiry
- Role-based access control (RBAC)
- Session management with idle timeout (in production)

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | postgresql://... | PostgreSQL connection string |
| `REDIS_URL` | redis://localhost | Redis cache connection |
| `OPENAI_API_KEY` | - | OpenAI API key for GPT-4O |
| `ANTHROPIC_API_KEY` | - | Anthropic API key for Claude |
| `DEFAULT_LLM_MODEL` | claude-3-5-sonnet | Primary LLM (claude-3-5-sonnet or gpt-4o) |
| `ENABLE_MOCK_EHR` | true | Use mock patient data (for MVP) |
| `ENABLE_AUDIT_LOGGING` | true | Enable immutable audit logs |
| `PII_MASKING_ENABLED` | true | Mask sensitive data in logs |
| `SECRET_KEY` | dev-key | JWT signing key (CHANGE IN PRODUCTION) |

### Agent Configuration

Modify LLM settings in `agents.py`:

```python
# Temperature (0.0 = deterministic, 1.0 = creative)
ProtocolParserAgent:      temperature=0.1  # Low: consistent extraction
PatientMatcherAgent:      temperature=0.3  # Moderate: reasoning flexibility
ComplianceMonitorAgent:   temperature=0.1  # Low: strict rules adherence
```

## 🧪 Testing

### Run Tests

```bash
# Unit tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=. --cov-report=html

# Load testing (1000 concurrent patients)
locust -f tests/locustfile.py --host=http://localhost:8000
```

### Mock Data

The system includes mock EHR data for MVP testing:

```python
# Enable in config
ENABLE_MOCK_EHR=true

# Patient mock: Age 68, Type 2 Diabetes, eGFR=45
# Available labs: HbA1c (6.8%), Creatinine (1.2 mg/dL), eGFR (45 mL/min)
```

## 📊 Database Schema

### Key Tables

- `trials`: Protocol metadata, inclusion/exclusion criteria
- `patient_screenings`: Screening results, eligibility scores, recommendations
- `patient_records`: Cached patient clinical data (read-only from EHR)
- `compliance_events`: Protocol deviations and alerts
- `audit_logs`: Immutable transaction history (HIPAA requirement)
- `users`: System users with roles

All timestamps are in UTC with timezone info. Audit logs are append-only (no updates/deletes).

## 🔍 Monitoring & Logging

Structured logging with `structlog`:

```python
logger.info(
    "patient_screening_completed",
    audit_id="AUD-...",
    trial_id="TRIAL-...",
    patient_id_hash="sha256_...",
    recommendation="ELIGIBLE",
    score=87,
)
```

Log files (development): `logs/app.log`

Production: Configure log aggregation with ELK Stack or Datadog.

## 📈 Scalability

### Current (MVP)

- Single-instance FastAPI
- PostgreSQL (16GB RAM recommended)
- Redis for caching
- In-memory LLM connections

### Production Deployment (Week 12-14)

- 🐳 Multi-instance ECS Fargate
- 📦 Auto-scaling based on queue depth
- 🗄️ RDS PostgreSQL (Multi-AZ, 100+ IOPS)
- 📌 Pinecone managed vector search
- 🚀 CloudFront CDN for uploads
- 📊 CloudWatch + Datadog monitoring

## 🛠️ Troubleshooting

### Issue: "LLM connection timeout"

**Solution:** Check API keys in `.env`:

```bash
# Verify OpenAI key
curl https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY"

# Verify Anthropic key
curl https://api.anthropic.com/v1/models -H "x-api-key: $ANTHROPIC_API_KEY"
```

### Issue: "Database connection refused"

**Solution:** Ensure PostgreSQL is running:

```bash
docker-compose ps
docker-compose logs postgres
```

### Issue: "Patient screening always returns REVIEW"

**Solution:** Mock EHR data is limited. Enable real EHR integration:

```env
ENABLE_MOCK_EHR=false
EHR_API_URL=https://your-ehr-api.example.com/fhir
```

## 📚 Additional Resources

- **Setup Guide**: See `CLINICAL_TRIAL_LANGCHAIN_BLUEPRINT.md` for architecture details
- **LangChain Docs**: https://python.langchain.com/docs/
- **FastAPI**: https://fastapi.tiangolo.com/
- **FHIR Standard**: https://www.hl7.org/fhir/

## 📝 Development Roadmap

- [ ] Phase 1 (Weeks 1-4): Protocol Parser MVP + testing
- [ ] Phase 2 (Weeks 5-8): All three agents + integration
- [ ] Phase 3 (Weeks 9-11): Security hardening + HIPAA compliance
- [ ] Phase 4 (Weeks 12-14): Real EHR integration + pilot deployment

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/description`
2. Commit changes: `git commit -m "Description"`
3. Push to branch: `git push origin feature/description`
4. Open a pull request for review

## 📄 License

Proprietary - Clinical Research Systems

## 👥 Support

- **Technical Issues**: Create GitHub issue
- **Security Concerns**: Email security@example.com (DO NOT create public issues)
- **Feature Requests**: Submit to product@example.com

---

**Last Updated:** April 2026  
**Status:** MVP Ready  
**Next Checkpoint:** Phase 1 Completion (Week 4)
