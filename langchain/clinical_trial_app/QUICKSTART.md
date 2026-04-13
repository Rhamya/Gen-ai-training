# Quick Start Guide

Get the Clinical Trial AI System running in 5 minutes.

## Prerequisites

- Docker & Docker Compose (recommended) 
  OR Python 3.11+ & PostgreSQL locally
- OpenAI API key (for GPT-4O)
- Anthropic API key (for Claude)

## Option 1: Docker (Easiest - 2 minutes)

```bash
# 1. Create environment file
cp .env.example .env

# 2. Add your API keys to .env
nano .env
# Update:
#   OPENAI_API_KEY=sk-...
#   ANTHROPIC_API_KEY=sk-ant-...

# 3. Start everything
docker-compose up -d

# 4. Wait for services to start (30 seconds)
sleep 30

# 5. Initialize database with sample data
docker exec clinical-trial-app python init_db.py

# 6. Test it!
curl http://localhost:8000/health
```

**That's it!** App is running at http://localhost:8000

## Option 2: Local Development (5 minutes)

```bash
# 1. Setup Python environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start PostgreSQL & Redis
# Using Docker:
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres:15
docker run -d -p 6379:6379 redis:7

# 4. Create .env
cp .env.example .env
# Edit .env with your database and API keys

# 5. Initialize database
python init_db.py

# 6. Run the app
python -m uvicorn main:app --reload
```

App is running at http://localhost:8000

## Quick API Test

### 1. Get Dashboard
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Clinical Trial AI System",
  "version": "1.0.0"
}
```

### 2. Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "coordinator@site1.com",
    "password": "password123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Save this token:** `TOKEN="<access_token_value>"`

### 3. Create a Trial
```bash
curl -X POST http://localhost:8000/trials \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "trial_number": "TRIAL-2026-DEMO",
    "protocol_title": "Diabetes Study Demo",
    "sponsor": "Demo Pharma",
    "protocol_text": "Protocol content here..."
  }'
```

**Response:**
```json
{
  "status": "success",
  "trial_id": "abc-123-uuid",
  "trial_number": "TRIAL-2026-DEMO"
}
```

**Save this:** `TRIAL_ID="<trial_id>"`

### 4. Screen a Patient
```bash
curl -X POST http://localhost:8000/screenings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "trial_id": "'$TRIAL_ID'",
    "patient_id": "PAT-123456",
    "screened_by": "coordinator@site1.com"
  }'
```

**Response:**
```json
{
  "status": "success",
  "eligibility_score": 87,
  "recommendation": "ELIGIBLE",
  "confidence": 0.94,
  "criteria_evaluation": [
    {
      "criterion": "Age 18-75",
      "met": true,
      "evidence": "Patient age: 68",
      "confidence": 0.99
    }
  ]
}
```

## Access the UI

### Swagger API Documentation
```
http://localhost:8000/docs
```

### ReDoc Alternative
```
http://localhost:8000/redoc
```

## Useful Commands

### View Logs
```bash
# Docker
docker-compose logs -f app

# Local
tail -f logs/app.log
```

### Reset Database
```bash
# Docker
docker-compose down -v

# Local
dropdb clinical_trial_db
createdb clinical_trial_db
python init_db.py
```

### Stop Services
```bash
# Docker
docker-compose down

# Local
Ctrl+C in terminal
```

## Test Accounts

| Role | Username | Password |
|------|----------|----------|
| Coordinator | coordinator@site1.com | password123 |
| Physician | physician@hospital.com | password123 |
| Sponsor | sponsor@pharma.com | password123 |
| Admin | admin@system.com | password123 |

## Sample Trial

Pre-loaded with: **TRIAL-2026-001**
- Phase 3 Type 2 Diabetes Management Study
- 4 inclusion criteria  
- 3 exclusion criteria
- Ready for patient screening

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill it
kill -9 <PID>
```

### LLM API Errors
Check your API keys in `.env`:
- OpenAI: https://platform.openai.com/account/api-keys
- Anthropic: https://console.anthropic.com/

### Database Connection Error
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Restart it
docker-compose restart postgres
```

## Next Steps

1. ✅ App is running
2. 📚 Read: [README.md](README.md) for detailed documentation
3. 🏗️ Review: [Architecture Blueprint](../CLINICAL_TRIAL_LANGCHAIN_BLUEPRINT.md)
4. 🔧 Explore: [API Docs](http://localhost:8000/docs) 
5. 🧪 Run: `pytest tests_agents.py`
6. 📊 Check: Audit logs at `/audit-logs` endpoint

---

**Happy screening!** 🎯

For issues, see [Troubleshooting](README.md#-troubleshooting) section.
