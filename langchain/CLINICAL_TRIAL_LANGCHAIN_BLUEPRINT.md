# LangChain Clinical Trial Application Blueprint
## A Production-Ready System Architecture for Trial Operations

**Version:** 1.0  
**Date:** April 2026  
**Status:** Architecture Approved for MVP Development

---

## Executive Summary

This blueprint defines a **Protocol Compliance & Patient Matching Engine** — a LangChain-based system that automates critical clinical trial operations. The system processes trial protocols, EHR data, and eligibility criteria to enable rapid patient matching, protocol deviation detection, and regulatory documentation.

**Core Value Proposition:** Reduce trial enrollment time by 40%, improve protocol compliance by 95%, and eliminate manual screening bottlenecks.

**MVP Scope:** 3 integrated agents handling protocol parsing, patient eligibility matching, and compliance monitoring.

---

## 1. Use Case Definition

### 1.1 Specific Problem Statement

Clinical trials face three critical operational challenges:

1. **Patient Recruitment Bottleneck**: Screening hundreds of patient records against complex inclusion/exclusion criteria takes 2-4 weeks manually
2. **Protocol Interpretation Errors**: Healthcare staff misinterpret complex inclusion/exclusion criteria, leading to ineligible enrollments
3. **Compliance Gap Detection**: Real-time monitoring of protocol deviations during ongoing trials is manual and incomplete

### 1.2 Selected Use Case: Protocol-Driven Patient Matching & Compliance Engine

**Scope:** Build an AI system that:
- Ingests trial protocols (PDFs, text)
- Extracts structured eligibility criteria
- Evaluates patient EHR records against criteria
- Flags protocol deviations in real-time
- Generates audit trails for regulatory submission

**Why This Use Case:**
- High-impact: Directly affects trial enrollment velocity
- Compliance-critical: Requires HIPAA/GDPR adherence
- Data-rich: Ideal for LLM reasoning over structured + unstructured data
- MVP-viable: Can deliver value with 3 agents in 8-12 weeks

### 1.3 Success Metrics

| Metric | Target |
|--------|--------|
| Protocol parsing accuracy | >95% |
| Patient matching precision | >92% |
| Screening time per patient | <2 minutes |
| Compliance flag detection | 100% of documented deviations |
| Audit trail completeness | 100% (every decision logged) |
| System availability | 99.5% uptime |

---

## 2. System Architecture

### 2.1 High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         DATA INGESTION LAYER                            │
├──────────────────┬──────────────────┬──────────────────┬────────────────┤
│  Trial Protocols │  Patient EHR     │  Adverse Events  │  Lab Results   │
│  (PDF/Text)      │  (HL7/FHIR JSON) │  (Unstructured)  │  (Structured)  │
└──────────────────┴──────────────────┴──────────────────┴────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│              DOCUMENT PROCESSING & PARSING LAYER                         │
├────────────────────────────────────────────────────────────────────────┤
│  • PDF Extraction (PyPDF2, Unstructured.io)                            │
│  • Clinical NLP Preprocessing (spaCy)                                  │
│  • Protocol Compliance Extraction (Regex + LLM)                        │
│  • FHIR Validation & Normalization                                    │
└────────────────────────────────────────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│            VECTOR STORE & KNOWLEDGE MANAGEMENT LAYER                     │
├────────────────────────────────────────────────────────────────────────┤
│  • Pinecone/Weaviate: Protocol embeddings for semantic search          │
│  • PostgreSQL (pgvector): Patient records + compliance history         │
│  • Redis: Real-time session cache for active screening                 │
│  • Metadata: Audit trails, versioning, compliance tags                 │
└────────────────────────────────────────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                    LANGCHAIN AGENT ORCHESTRATION LAYER                   │
├──────────────────┬────────────────────┬─────────────────────────────────┤
│   Agent 1         │     Agent 2        │         Agent 3                │
│  Protocol Parser  │  Patient Matcher   │  Compliance Monitor            │
│                   │                    │                                │
│ • Extract criteria│ • Score eligibility│ • Track deviations            │
│ • Validate logic  │ • Match to records │ • Generate alerts             │
│ • Store embeddings│ • Rank candidates  │ • Audit compliance            │
└──────────────────┴────────────────────┴─────────────────────────────────┘
          │                    │                        │
          └────────┬───────────┴────────────┬───────────┘
                   ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                    TOOL EXECUTION & MEMORY LAYER                         │
├────────────────────────────────────────────────────────────────────────┤
│  • Clinical Literature Search (PubMed API)                             │
│  • Patient Record Lookup (EHR API - FHIR)                              │
│  • Compliance Rule Engine (Custom tools)                               │
│  • Conversation Memory (Buffer + Entity-based)                         │
│  • Persistent Long-term Memory (Postgres)                              │
└────────────────────────────────────────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                         OUTPUT & AUDIT LAYER                             │
├────────────────────────────────────────────────────────────────────────┤
│  • Eligibility Report (JSON/PDF)          | Audit Trail (Immutable)   │
│  • Patient Ranking (Candidates)           | Compliance Dashboard      │
│  • Deviation Alerts (Real-time)           | Regulatory Submission     │
│  • Recommendations (Clinical Team)        | Approval: MD/Sponsor      │
└────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Component Definitions

#### **Agent 1: Protocol Parser Agent**
- **Responsibility**: Extract structured eligibility criteria from trial protocols
- **Inputs**: Protocol PDF/text, trial metadata
- **Outputs**: Structured JSON schema (inclusion/exclusion criteria, contraindications)
- **Tools**: PDF parser, regex extraction, LLM for interpretation validation
- **Memory**: Protocol version history, extraction confidence scores

#### **Agent 2: Patient Matcher Agent**
- **Responsibility**: Match patient records against eligibility criteria
- **Inputs**: Patient EHR (FHIR format), structured criteria from Agent 1
- **Outputs**: Match score (0-100), candidacy recommendation, missing data flags
- **Tools**: Patient record lookup, criteria evaluation, risk scoring
- **Memory**: Patient eligibility history, screening status, previous matches

#### **Agent 3: Compliance Monitor Agent**
- **Responsibility**: Track protocol adherence and flag deviations in real-time
- **Inputs**: Patient data snapshots, protocol requirements, enrollment status
- **Outputs**: Deviation alerts, compliance reports, corrective action recommendations
- **Tools**: Data validation, rule engine, alert notifications
- **Memory**: Event history, deviation patterns, escalation logs

#### **Supervisor/Orchestrator**
- Coordinates Agent 1 → Agent 2 → Agent 3 workflow
- Handles error recovery and human escalation
- Manages memory sharing between agents
- Ensures audit trail completeness

---

## 3. Data Pipeline & Inputs

### 3.1 Data Sources & Format Specifications

| Data Type | Format | Source | Update Frequency | Volume |
|-----------|--------|--------|------------------|--------|
| **Trial Protocol** | PDF, DOCX, JSON | Sponsor/CRO | Quarterly | 1-5 per trial |
| **Patient Demographics** | HL7 v2.x / FHIR R4 | EHR System | Real-time | 100-10K per trial |
| **Lab Results** | FHIR Observation | EHR/LIS | Real-time | 1-100 per patient |
| **Vital Signs** | FHIR Observation | EHR/Monitoring devices | Real-time | 10-1K per patient |
| **Medications** | FHIR Medication + MedicationStatement | EHR | Real-time | 5-50 per patient |
| **Inclusion/Exclusion** | Structured criteria (custom JSON) | Parsed from protocol | Version-controlled | ~50-200 per trial |
| **Compliance Rules** | Custom DSL (JSON/YAML) | Manual specification | Per protocol version | 10-100 per trial |

### 3.2 Data Processing Pipeline

```
Protocol Ingestion:
  PDF → PDF Extraction (PyPDF2) → Raw Text → 
  Cleaning & Normalization → LLM Parsing → 
  Structured JSON (Criteria) → Vector Embedding → 
  Store in Pinecone

Patient Record Ingestion:
  EHR (HL7/FHIR) → FHIR Validation → 
  PII Masking (Token-based) → 
  PostgreSQL storage → 
  Real-time sync to cache (Redis)

Eligibility Evaluation:
  Patient Record + Parsed Criteria → 
  Agent 2 Reasoning → 
  Match Scoring → 
  Persistence in PostgreSQL → 
  Cache update for UI

Compliance Monitoring:
  Active Patient Data (streaming) → 
  Deviation Detection Logic → 
  Alert Generation → 
  Postgres Audit Table → 
  Dashboard refresh
```

### 3.3 Data Cleaning & Normalization Rules

**Clinical Data Normalization:**
- Lab values: Convert to standard units (e.g., mg/dL)
- Dates: ISO 8601 format, handle partial dates (missing day → 01)
- Categorical values: SNOMED CT or ICD-10 codes
- Free-text fields: Spell-check, medication name standardization via RxNorm

**PII Handling:**
- Never log full SSN, full DOB, or patient names in audit trails
- Use deterministic tokens (SHA256 hash of SSN)
- Mask in all logs and debug outputs
- Full data only in encrypted PostgreSQL columns

---

## 4. LangChain Components Deep Dive

### 4.1 Agent Architecture (ReAct Pattern)

Each agent follows LangChain's ReAct (Reasoning + Acting) pattern:

```
Agent Loop:
  1. Thought: Agent reasons about current state
  2. Action: Select tool and parameters
  3. Observation: Receive tool result
  4. Repeat until done or max iterations (5 max)
  5. Final Answer: Structured output

Example (Patient Matcher Agent):
  Thought: Patient has Type 2 diabetes. Protocol requires HbA1c < 7.5%.
           Need to look up latest HbA1c lab value.
  Action: tool_name=lookup_recent_lab, params={patient_id: "P123", test: "HbA1c"}
  Observation: HbA1c = 6.8% (from 2026-03-15)
  Thought: 6.8% < 7.5%, so meets criteria. Continue checking others.
  ...
  Final Answer: {
    "patient_id": "P123",
    "match_score": 87,
    "status": "eligible",
    "meeting_criteria": [...],
    "failing_criteria": [],
    "confidence": 0.94
  }
```

### 4.2 Chain Configuration

**Protocol Parser Chain:**
```python
# Pseudocode
parser_chain = PromptTemplate(
    template="Extract inclusion/exclusion criteria from: {protocol_text}",
    input_variables=["protocol_text"]
) | llm | JsonOutputParser()
```

**Patient Matcher Chain:**
```python
matcher_chain = (
    PromptTemplate(
        template="""
        Evaluate if patient meets trial criteria:
        Patient: {patient_data}
        Criteria: {criteria_json}
        For each criterion, state met/not_met/conditional with evidence.
        """
    ) | llm | OutputParser()
)
```

**Compliance Monitor Chain:**
```python
compliance_chain = (
    PromptTemplate(
        template="""
        Check protocol compliance:
        Protocol: {protocol}
        Enrolled Patient: {patient}
        Recent Events: {events}
        Report any deviations with severity level.
        """
    ) | llm | OutputParser()
)
```

### 4.3 Memory Management Strategy

**Memory Layers:**

| Memory Type | LangChain Class | Purpose | Persistence |
|-------------|-----------------|---------|-------------|
| **Conversation** | ConversationBufferMemory | Short-term context (current session) | Redis (24h TTL) |
| **Long-term Patient** | EntityMemory (custom) | Patient profile, history, decisions | PostgreSQL |
| **Trial Context** | VectorStoreRetrieverMemory | Protocol versions, historical criteria | Pinecone |
| **Audit Trail** | Custom callback handler | Immutable log of all decisions | PostgreSQL (append-only) |

**Implementation Example:**
```python
memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True,
    buffer_limit=10  # Keep last 10 exchanges
)

# Persistent memory for trial context
trial_memory = VectorStoreRetrieverMemory(
    vectorstore=pinecone_store,
    input_key="protocol_version"
)

agent = initialize_agent(
    tools=[...],
    llm=llm,
    memory=memory,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
    max_iterations=5,
    early_stopping_method="generate"
)
```

### 4.4 Tool Definitions

**Required Tools (mvp):**

| Tool Name | Purpose | Input | Output | External Dependency |
|-----------|---------|-------|--------|---------------------|
| `extract_protocol_pdf` | Parse protocol document | file_path | protocol_text | PyPDF2, Unstructured.io |
| `lookup_patient_record` | Fetch EHR data | patient_id | FHIR JSON | EHR API (REST) |
| `query_lab_results` | Get lab test results | patient_id, test_name, days_back | list[{date, value, unit, ref_range}] | LIS/EHR API |
| `evaluate_criterion` | Check if patient meets criterion | patient_id, criterion_json | {met: bool, evidence: str, confidence: 0-1} | Domain logic |
| `store_screening_result` | Persist screening outcome | result_json | {record_id, timestamp} | PostgreSQL |
| `search_protocols` | Vector search past protocols | query_text | list[{protocol_id, similarity_score}] | Pinecone |
| `get_compliance_rules` | Fetch contraindication rules | trial_id | rules_json | PostgreSQL |
| `alert_escalation` | Send deviation alerts | patient_id, deviation_description, severity | {ticket_id, routed_to} | Alert system |

---

## 5. Model & Embeddings Selection

### 5.1 LLM Selection Rationale

**Selected Model: GPT-4O or Claude-3.5-Sonnet**

| Criteria | Rationale |
|----------|-----------|
| **Medical Knowledge** | Both trained on biomedical literature; GPT-4O has broader clinical training |
| **Reasoning Capability** | Multi-step reasoning needed for complex eligibility logic |
| **JSON Output** | Both support structured output via tool_use/function_calling |
| **Cost-Efficiency** | Claude-3.5-Sonnet cheaper for high-volume screening; GPT-4O better for complex protocols |
| **Compliance Audit** | Both support request/response logging required for HIPAA audit trails |
| **Context Window** | GPT-4O (128K) sufficient for full protocols + patient records |

**Recommendation:** 
- Use **Claude-3.5-Sonnet** as default (faster, cheaper)
- Fall back to **GPT-4O** for complex protocols (>50 criteria) or multi-protocol reasoning
- Implement model fallback in agent initialization

### 5.2 Embedding Model Selection

**Selected Model: `text-embedding-3-small` (OpenAI) or `voyage-large-2` (Voyage AI)**

| Use Case | Embedding Model | Reason |
|----------|----------------|--------|
| **Protocol semantic search** | text-embedding-3-small (384D) | Sufficient for legal/clinical text; cost-effective |
| **Patient record similarity** | voyage-large-2 (1024D) | Better for fine-grained clinical distinctions |
| **Compliance rule matching** | text-embedding-3-small | Regulatory language requires precise matching |

**Configuration:**
```python
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Pinecone

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = Pinecone(
    index_name="clinical-trials",
    embedding_function=embeddings
)
```

### 5.3 Model Parameters (Recommended)

| Parameter | Protocol Parser | Patient Matcher | Compliance Monitor |
|-----------|-----------------|-----------------|-------------------|
| **temperature** | 0.1 (deterministic) | 0.3 (moderate reasoning) | 0.1 (strict rules) |
| **max_tokens** | 1500 | 2000 | 1000 |
| **top_p** | 0.9 | 0.95 | 0.85 |
| **frequency_penalty** | 0.2 | 0.1 | 0.3 (avoid repetition) |
| **presence_penalty** | 0.1 | 0.1 | 0.1 |

**Rationale:** Higher temperature for patient matching (complex reasoning), lower for protocol parsing (consistency).

---

## 6. Compliance & Security Architecture

### 6.1 HIPAA Compliance Requirements

| Requirement | Implementation | Responsibility |
|-------------|-----------------|-----------------|
| **Access Control** | Role-based access (RBAC): Coordinator, Physician, Sponsor | Backend auth layer |
| **Encryption at Rest** | AES-256 for patient data; encrypt DB & file storage | DevOps/AWS KMS |
| **Encryption in Transit** | TLS 1.3 for all API calls; VPN for EHR integrations | Infrastructure |
| **Audit Logging** | Every decision logged with user_id, timestamp, IP, action | Custom callback handler |
| **Data Retention** | Delete patient data after 6 years post-trial; comply with IRB | Background job |
| **Breach Notification** | Automated detection of unauthorized access; alert within 60 days | Security monitoring |
| **Minimum Necessary** | Never export full SSN/DOB; use deterministic tokens | Data masking layer |
| **De-identification** | HIPAA Safe Harbor (18 identifiers removed) for reports | Anonymization function |

### 6.2 GDPR Compliance Requirements (EU Patients)

| Requirement | Implementation |
|-------------|-----------------|
| **Data Subject Rights** | Export button for patient data access (DSAR) |
| **Right to be Forgotten** | Automated deletion script (patient_id deletion triggers cascading deletes) |
| **Data Processing Agreement** | DPA signed with LLM provider (OpenAI, Anthropic) |
| **Privacy by Design** | PII pseudo-anonymization; never send full patient data to LLM in prompts |
| **Lawful Basis** | Consent form + legitimate interest (trial enrollment) |
| **Data Transfer** | Standard Contractual Clauses (SCC) for US-based cloud |

### 6.3 Auditability & Compliance Logging

**Audit Trail Structure (Required for FDA/EMA inspection):**

```json
{
  "audit_id": "AUD-20260407-00123",
  "timestamp": "2026-04-07T14:23:45Z",
  "actor": {
    "user_id": "USR-9834",
    "role": "trial_coordinator",
    "organization": "Site 42"
  },
  "action": {
    "type": "patient_screening",
    "trial_id": "TRIAL-2025-001",
    "patient_id_hash": "sha256_token_xxx",
    "decision": "eligible",
    "confidence": 0.94
  },
  "system": {
    "agent": "PatientMatcherAgent",
    "llm_model": "gpt-4o",
    "tools_used": ["lookup_patient_record", "query_lab_results"],
    "reasoning_trace": "Full chain-of-thought output"
  },
  "result": {
    "match_score": 87,
    "evidence_items": 12,
    "edge_cases": ["HbA1c borderline"]
  },
  "ip_address": "10.0.1.15",
  "request_id": "req-7890"
}
```

**Logging Implementation:**
```python
from langchain.callbacks import StdOutCallbackHandler

class HIPAAComplianceCallback(StdOutCallbackHandler):
    def on_agent_finish(self, finish, **kwargs):
        # Log with PII masking
        audit_entry = {
            "timestamp": datetime.now(),
            "action": "agent_decision",
            "agent_name": kwargs.get("agent_name"),
            "patient_id_hash": hash_pii(kwargs.get("patient_id")),
            "decision": finish.output,
            "reasoning": finish.reasoning  # Full trace for FDA
        }
        store_in_audit_table(audit_entry)
        
agent.callbacks = [HIPAAComplianceCallback()]
```

### 6.4 Security Best Practices

- **Secret Management**: Use AWS Secrets Manager for API keys (OpenAI, EHR endpoints)
- **Network Isolation**: VPC with bastion host; no direct internet for patient data
- **API Rate Limiting**: 100 requests/min per user; 1000/min per trial
- **Input Validation**: Sanitize all patient IDs (UUID format check); reject SQL-like patterns
- **LLM Prompt Injection Prevention**: Never interpolate PII directly; use parameterized prompts

---

## 7. MVP Feature Set

### 7.1 Feature Prioritization (MoSCoW)

#### **MUST Have (MVP Release)**

1. **Protocol Upload & Parsing**
   - Upload trial protocol (PDF)
   - Auto-extract inclusion/exclusion criteria
   - Validate logical consistency (no contradictions)
   - Store in vector DB for semantic search

2. **Patient Eligibility Screening**
   - Input: Patient ID or upload EHR JSON
   - Output: Eligibility score (0-100), recommendation (eligible/ineligible/review)
   - Evidence list: Which criteria met/failed
   - Confidence score for each criterion

3. **Compliance Deviation Tracking**
   - Real-time monitoring of enrolled patient data
   - Flag when patient violates protocol post-enrollment
   - Automatic alerts to study coordinator
   - Audit trail for each deviation

4. **Audit Trail & Regulatory Export**
   - Immutable log of all screening decisions
   - Export to CSV/JSON for regulatory submission
   - Compliance report generation (FDA Form 1571)

5. **User Authentication & RBAC**
   - Role-based access: Coordinator, Physician, Sponsor
   - Login with SSO (SAML 2.0)
   - Session management with 30-min idle timeout

#### **SHOULD Have (Post-MVP, Q3 2026)**

- Multi-trial dashboard
- Adverse event summarization
- Comparative eligibility across sites
- Clinical literature integration (PubMed search)

#### **COULD Have (Future Backlog)**

- Predictive protocol optimization
- Patient recruitment forecasting
- ML-based protocol deviation pattern detection
- Integration with patient recruitment registries

#### **OUT OF SCOPE (Not for MVP)**

- Electronic consent management
- EDC (Electronic Data Capture) system integration
- Real-time ECG/ECG waveform interpretation
- Multi-language support
- Patient-facing mobile app

### 7.2 MVP User Stories

| User Story | Acceptance Criteria | Priority |
|------------|-------------------|----------|
| As a trial coordinator, I can upload a protocol PDF and extract eligibility criteria automatically | Criteria extracted >95% accuracy; stored in 5 sec; searchable | P0 |
| As a research nurse, I can screen a new patient by entering their patient ID | Score generated in <2 min; confidence >90%; evidence shown | P0 |
| As a sponsor, I can see a dashboard with compliance violations flagged in real-time | Real-time alerts; audit trail linked; export to PDF | P0 |
| As an auditor, I can download full audit trail for FDA inspection | All decisions logged; PII masked; deterministic ordering; CSV export | P0 |
| As a site coordinator, I can authenticate and access only my site's trials | RBAC enforced; login logs captured; idle timeout enforced | P0 |

---

## 8. Technology Stack

### 8.1 Backend Stack

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Language** | Python 3.11+ | LangChain ecosystem; clinical libraries (ClinicalBERT, med-PaLM) |
| **Web Framework** | FastAPI | Async support; auto API docs; ASGI for scalability |
| **LangChain** | langchain>=0.1.0 | Agents, chains, memory, RAG orchestration |
| **LLM Orchestration** | LangSmith (optional) | Monitor agent performance, debug traces |
| **Vector DB** | Pinecone (managed) | Semantic search; auto-scaling; zero maintenance |
| **Relational DB** | PostgreSQL 15 | JSONB support; pgvector extension; HIPAA-compliant backups |
| **Caching** | Redis (managed: AWS ElastiCache) | Session cache; real-time patient data |
| **PDF Processing** | PyPDF2 + Unstructured.io | Parse complex layouts; table extraction |
| **Clinical NLP** | spaCy + clinical model | Entity extraction (medications, labs, diagnoses) |
| **Task Queue** | Celery + Redis | Async screening jobs; compliance monitoring |
| **Logging** | Structlog + ELK Stack | Structured audit logs; HIPAA-compliant retention |
| **API Gateway** | Kong or AWS API Gateway | Rate limiting; request logging; SSL termination |

### 8.2 Frontend Stack

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Framework** | React 18 | Component reusability; strong ecosystem |
| **State Management** | TanStack Query (React Query) | Server state; caching; background sync |
| **UI Library** | shadcn/ui + Tailwind | Accessible, hospital-grade UI components |
| **Data Viz** | Recharts | Real-time compliance dashboard |
| **Forms** | React Hook Form | Lightweight; HIPAA audit integration |
| **Authentication** | NextAuth.js + SAML | SSO support; session management |
| **Deployment** | Docker containers on AWS ECS | Immutable deployments; easy rollback |

**Note:** Frontend not in MVP scope; focus on API-first design. Admin dashboard via simple HTML + React.

### 8.3 Infrastructure & Deployment

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Cloud Platform** | AWS (HIPAA eligible) | BAA available; VPC, KMS, CloudTrail for compliance |
| **Compute** | ECS Fargate (serverless) | No container management; pay-per-use; auto-scaling |
| **Load Balancer** | AWS ALB | SSL termination; path-based routing |
| **Storage** | S3 + encrypted KMS | Protocol PDFs; exported reports; versioning |
| **Database** | AWS RDS PostgreSQL | Automated backups; encryption; point-in-time recovery |
| **Vector DB** | Pinecone (SaaS) | Managed; SOC 2 compliant; no ops burden |
| **Secrets** | AWS Secrets Manager | Rotate API keys; audit access |
| **Monitoring** | CloudWatch + Datadog | Real-time alerts; HIPAA audit logs |
| **CI/CD** | GitHub Actions | On each commit: lint, test, security scan, deploy to staging |
| **Container Registry** | AWS ECR | Private registry; image scanning for vulnerabilities |
| **Networking** | VPC with 3-tier architecture | Public (ALB) → Private (ECS) → Private (RDS) |

### 8.4 Development & Testing Tools

| Tool | Purpose |
|------|---------|
| **pytest** | Unit + integration testing |
| **Testcontainers** | Spin up PostgreSQL/Redis in CI |
| **Pydantic** | Input validation; FHIR schema enforcement |
| **python-jose** | JWT token generation for auth |
| **httpx** | Async HTTP client for EHR API tests |
| **Black + Ruff** | Code formatting; linting |
| **Bandit** | Security vulnerability scanning |
| **OWASP ZAP** | Penetration testing before production |
| **locust** | Load testing; protocol screening at scale |

---

## 9. MVP Workflow Explanation (Text Diagram)

### 9.1 Simplified End-to-End Flow

```
START
  │
  ├─→ [Trial Coordinator uploads Protocol PDF]
  │    │
  │    └─→ PROTOCOL PARSER AGENT
  │         │
  │         ├─ Action: Read PDF → Extract text
  │         ├─ Thought: Identify inclusion/exclusion criteria
  │         ├─ Tool: extract_protocol_pdf()
  │         ├─ Observation: Raw criteria list
  │         ├─ Thought: Validate criteria for contradictions
  │         ├─ Action: Structured reasoning over criteria
  │         │
  │         └─→ OUTPUT: 
  │              {
  │                "trial_id": "TRIAL-2025-001",
  │                "criteria": {
  │                  "inclusion": [
  │                    {"criterion": "Age 18-75", "type": "demographic"},
  │                    {"criterion": "Type 2 Diabetes", "type": "diagnosis"}
  │                  ],
  │                  "exclusion": [
  │                    {"criterion": "Severe renal impairment", "type": "lab_based"}
  │                  ]
  │                },
  │                "version": "1.0",
  │                "parsed_at": "2026-04-07T10:00:00Z"
  │              }
  │              
  │    [Store in Pinecone + PostgreSQL]
  │
  ├─→ [Research Nurse enters Patient ID]
  │    │
  │    └─→ PATIENT MATCHER AGENT
  │         │
  │         ├─ Thought: Compare patient to trial inclusion/exclusion
  │         ├─ Tool: lookup_patient_record(patient_id="P123")
  │         ├─ Observation: Get patient EHR (age, diagnoses, labs)
  │         │
  │         ├─ Thought: Patient age = 68, within 18-75. Met.
  │         ├─ Tool: query_lab_results(patient_id="P123", test="eGFR")
  │         ├─ Observation: eGFR = 45 mL/min (moderate renal impairment)
  │         │
  │         ├─ Thought: eGFR 45 does not meet "severe" threshold. Met.
  │         ├─ Tool: query_lab_results(patient_id="P123", test="HbA1c")
  │         ├─ Observation: HbA1c = 6.8% ✓
  │         │
  │         ├─ Action: Verify diabetes diagnosis in EHR
  │         ├─ Tool: lookup_diagnosis(patient_id="P123")
  │         ├─ Observation: ICD-10 E11 (Type 2 Diabetes) documented
  │         │
  │         ├─ Final Analysis: 4/4 criteria met
  │         │
  │         └─→ OUTPUT:
  │              {
  │                "patient_id_hash": "sha256_xxx",
  │                "trial_id": "TRIAL-2025-001",
  │                "eligibility_score": 92,
  │                "recommendation": "ELIGIBLE",
  │                "criteria_evaluation": {
  │                  "Age 18-75": {"status": "met", "value": 68},
  │                  "Type 2 Diabetes": {"status": "met", "evidence": "E11 diagnosis"},
  │                  "Severe renal impairment": {"status": "not_met", "value": "eGFR 45"}
  │                },
  │                "confidence": 0.96,
  │                "screened_at": "2026-04-07T11:30:00Z"
  │              }
  │              
  │    [Store result in PostgreSQL + Cache in Redis]
  │
  ├─→ [Coordinator approves screening result]
  │    │
  │    └─→ Patient enrolled in trial
  │         [Compliance Monitor Agent activated]
  │
  ├─→ [2 weeks later: Patient lab results updated]
  │    │
  │    └─→ COMPLIANCE MONITOR AGENT (Continuous)
  │         │
  │         ├─ Scheduled job runs every 6 hours
  │         ├─ Tool: fetch_patient_updates(patient_id_hash)
  │         ├─ Observation: New lab from 2026-04-20: eGFR = 20 (Severe!)
  │         │
  │         ├─ Thought: eGFR 20 triggers exclusion criterion!
  │         ├─ Action: Generate compliance alert
  │         ├─ Tool: alert_escalation({
  │         │    patient_id_hash,
  │         │    deviation: "Severe renal impairment (eGFR 20)",
  │         │    severity: "HIGH",
  │         │    action_required: "Physician review + potential early termination"
  │         │  })
  │         │
  │         └─→ OUTPUT:
  │              Alert routed to Trial Coordinator + Physician
  │              Logged in audit table with timestamp
  │              
  │    [Clinical team notified; patient withdrawn from trial]
  │
  ├─→ [At study end: FDA inspection]
  │    │
  │    └─→ Sponsor exports audit trail
  │         │
  │         └─→ REGULATORY EXPORT
  │              Tool: export_audit_trail({
  │                trial_id,
  │                format: "FDA_1571",
  │                include: ["screening_decisions", "deviation_alerts", "access_logs"],
  │                pii_handling: "SAFE_HARBOR"
  │              })
  │              
  │              Output: PDF + CSV with:
  │              - Every decision + reasoning
  │              - Who accessed patient data (timestamps, roles)
  │              - All protocol deviations flagged + actions taken
  │              - Patient IDs de-identified per HIPAA
  │
  └─→ [FDA review: APPROVED with notes on AI controls]
      │
      └─ Compliance chain complete ✓
```

### 9.2 Agent Interaction Diagram (Text)

```
┌──────────────────────────────────────────────────────────────────────────┐
│                        SUPERVISOR ORCHESTRATOR                           │
│  (Manages workflow, error handling, memory sharing)                      │
└──────────────────────────────────────────────────────────────────────────┘
       │
       │ [Step 1: Protocol Phase]
       ▼
┌──────────────────────────────────────────────────────────────────────────┐
│ PROTOCOL PARSER AGENT                                                    │
│                                                                          │
│  Input: {protocol_text, trial_metadata}                                │
│                                                                          │
│  Reasoning:                                                              │
│    Thought → Extract criteria sections                                  │
│    Action → Call LLM for structured parsing                            │
│    Observation → Structured JSON output                                │
│                                                                          │
│  Tools: [extract_protocol_pdf, search_protocols, store_protocol]       │
│  Memory: Protocol versions, extraction confidence scores               │
│                                                                          │
│  Output: {
│    criteria_json: { inclusion: [...], exclusion: [...] },
│    version: "1.0",
│    embedding: [float × 384]  ← Stored in Pinecone
│  }
└──────────────────────────────────────────────────────────────────────────┘
       │
       │ [Step 2: Screening Phase]
       ▼
┌──────────────────────────────────────────────────────────────────────────┐
│ PATIENT MATCHER AGENT                                                    │
│                                                                          │
│  Input: {patient_id, criteria_json from Agent 1}                       │
│                                                                          │
│  Reasoning Loop:                                                         │
│    Thought 1: "Need to evaluate criterion: Age 18-75"                  │
│    Action 1: lookup_patient_record(patient_id)                         │
│    Observation 1: {age: 68, ...}                                       │
│                                                                          │
│    Thought 2: "68 is in range. Check next: Type 2 Diabetes"           │
│    Action 2: lookup_diagnosis(patient_id)                              │
│    Observation 2: ICD-10 E11 found ✓                                   │
│                                                                          │
│    Thought 3: "Continue to renal function criterion..."                │
│    Action 3: query_lab_results(patient_id)                             │
│    Observation 3: eGFR = 45 (borderline, not severe)                   │
│                                                                          │
│    Thought N: "All criteria evaluated. Calculate score."               │
│    Action N: evaluate_criterion(all_results)                           │
│                                                                          │
│  Tools: [lookup_patient_record, query_lab_results, evaluate_criterion] │
│  Memory: Patient eligibility history, previous screening results      │
│                                                                          │
│  Output: {
│    patient_id_hash: "sha256_xxx",
│    eligibility_score: 92,
│    recommendation: "ELIGIBLE",
│    evidence: {...},
│    confidence: 0.96
│  }
└──────────────────────────────────────────────────────────────────────────┘
       │
       │ [Step 3: Enrollment Confirmation]
       ├─ Coordinator approves screening result
       │
       │ [Step 4: Continuous Monitoring]
       ▼
┌──────────────────────────────────────────────────────────────────────────┐
│ COMPLIANCE MONITOR AGENT (Continuous, every 6 hours)                    │
│                                                                          │
│  Input: {enrolled_patient_id_hash, protocol, monitoring_interval: 6h}  │
│                                                                          │
│  Reasoning:                                                              │
│    Thought: "Check for any protocol deviations since last check"       │
│    Action: fetch_patient_updates(patient_id_hash)                      │
│    Observation: {new_labs, new_medications, vital_signs}               │
│                                                                          │
│    Thought: "Re-evaluate against original criteria"                    │
│    Action: evaluate_criterion(patient_updates)                         │
│    Observation: "eGFR dropped from 45 to 20 → SEVERE"                 │
│                                                                          │
│    Thought: "This violates exclusion criterion!"                       │
│    Action: alert_escalation({                                          │
│      severity: "HIGH",                                                  │
│      deviation: "Severe renal impairment",                             │
│      action: "Review for withdrawal"                                   │
│    })                                                                    │
│                                                                          │
│  Tools: [fetch_patient_updates, evaluate_criterion, alert_escalation]  │
│  Memory: Event history, deviation patterns, escalation logs            │
│                                                                          │
│  Output: {
│    deviations: [{criterion: "...", severity: "HIGH", ...}],
│    alerts: [{routed_to: "coordinator", timestamp: ...}],
│    audit_id: "AUD-20260420-00234"
│  }
└──────────────────────────────────────────────────────────────────────────┘
       │
       └─→ All outputs logged to PostgreSQL audit table (immutable)
           │
           ├─ Timestamped
           ├─ User-attributed
           ├─ Encrypted for PII
           └─ Exportable as FDA Form 1571
```

---

## 10. Development Roadmap

### **Phase 1: Foundation (Weeks 1-4) — Prototype Validation**
- [ ] Set up AWS infrastructure (VPC, RDS, S3, Secrets Manager)
- [ ] Implement Protocol Parser Agent (LLM + tool setup)
- [ ] Create mock EHR API (simulate FHIR responses)
- [ ] Build basic audit logging
- [ ] Deploy to staging; internal testing

**Output:** Working agent that parses 3-5 sample trial protocols with >90% accuracy

### **Phase 2: Core Agents (Weeks 5-8) — MVP Integration**
- [ ] Build Patient Matcher Agent (integrate with mock EHR)
- [ ] Implement Compliance Monitor Agent
- [ ] Set up PostgreSQL audit tables + indexes
- [ ] Create RBAC + authentication (SSO setup)
- [ ] Build simple React dashboard (screening results view)

**Output:** Full screening workflow for single trial; 10 test patients scanned

### **Phase 3: Security & Compliance (Weeks 9-11) — HIPAA Hardening**
- [ ] PII masking in all logs
- [ ] Encryption at rest (KMS)
- [ ] Conduct security audit (OWASP ZAP penetration testing)
- [ ] Document HIPAA compliance (BAA with AWS, logging proof)
- [ ] Load testing (1000 patient screenings simultaneous)

**Output:** HIPAA compliance proof; zero security findings

### **Phase 4: Beta & Handoff (Weeks 12-14) — Go-Live Prep**
- [ ] Real EHR integration (test with sample site)
- [ ] Regulatory documentation (FDA submission docs template)
- [ ] Training materials for coordinators + physicians
- [ ] 24/7 monitoring setup (on-call rotation)
- [ ] Go-live to pilot site (1 trial, 2-3 sites)

**Output:** Production deployment; monitoring in place

---

## 11. Risk Mitigation & Contingencies

### 11.1 Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|-----------|
| **LLM hallucination on criteria extraction** | Medium | High | Implement human-in-the-loop review for first 20 protocols; set confidence threshold (>95%) |
| **EHR API downtime affects patient lookup** | Low | High | Cache last known patient data (48h); queue requests for retry; alert coordinator |
| **Vector DB (Pinecone) outage** | Low | Medium | Fall back to keyword search (Postgres LIKE); manual protocol lookup |
| **False negatives in compliance monitoring** | Medium | High | Dual-validation: re-check deviations with 2nd LLM call; physician review on HIGH alerts |
| **Data loss / audit trail corruption** | Very Low | Critical | Daily encrypted backups to S3; point-in-time recovery tested monthly |

### 11.2 Operational Risks

| Risk | Mitigation |
|------|-----------|
| **Coordinator doesn't trust AI recommendations** | Define "review thresholds": auto-enroll only if confidence >95%; manual review 85-95% |
| **Patient privacy breach** | Security training mandatory; audit logs reviewed quarterly; incident response plan (48h notification) |
| **Slow patient screening (>5 min vs. 2 min target)** | Profile LLM calls; optimize prompt templates; consider smaller model for simple cases |
| **Difficult protocol edge cases (complex nested logic)** | Fallback to physician review; escalate to sponsor; log as "unclear protocol" |

### 11.3 Regulatory Risks

| Risk | Mitigation |
|------|-----------|
| **FDA questions AI decision logic** | Maintain full reasoning trace; document all assumptions; test on published trial data |
| **GDPR right-to-be-forgotten for EU patients** | Build automated deletion cascade; test on staging monthly; document data residency |
| **Audit findings post-inspection** | Proactive compliance checklist; legal review of templates; 3rd-party security audit |

---

## 12. Success Criteria & Metrics

### 12.1 Business Metrics (OKRs)

| Objective | Key Result | Target | Timeline |
|-----------|-----------|--------|----------|
| **Accelerate patient recruitment** | Screening time per patient | <2 min (vs. 20 min manual) | End of Q3 2026 |
| **Improve protocol compliance** | Deviation detection | 100% of documented deviations | Ongoing |
| **Build trust in AI** | Coordinator override rate | <10% (high confidence scores) | End of Q2 2026 |
| **Regulatory readiness** | Audit trail completeness | 100% decision logging | Go-live |

### 12.2 Technical Metrics (SLAs)

| Metric | Target | How Measured |
|--------|--------|--------------|
| Protocol parsing accuracy | >95% | Manual review of extracted criteria |
| Patient matching precision | >92% | Confusion matrix (TP/FP/TN/FN) |
| Screening latency | <2 min p95 | APM (Datadog) |
| System availability | 99.5% | CloudWatch uptime |
| Audit trail lag | <1 sec | Database INSERT latency |

---

## 13. Assumptions & Constraints

### 13.1 Key Assumptions

1. **EHR API availability**: Assume partner EHR system has REST API (FHIR R4) available 24/7
2. **Protocol consistency**: Protocols follow standard format (standard sections, clear criteria)
3. **Data quality**: Patient records in EHR are reasonably complete (>80% required fields populated)
4. **LLM performance**: GPT-4O / Claude-3.5-Sonnet perform consistently on clinical reasoning (assumption validated in POC)
5. **Regulatory acceptance**: FDA/EMA will accept AI screening tool with proper documentation and audit trail

### 13.2 Out-of-Scope Constraints

- Mobile app for patients
- Real-time ECG/waveform analysis
- Integration with patient recruitment platforms (yet)
- Multi-language support (English only, MVP)
- Historical patient record migration

---

## 14. Implementation Checklist

- [ ] **Weeks 1-2**: AWS setup + Protocol Parser MVP
- [ ] **Week 3-4**: Patient Matcher Agent + EHR mock API
- [ ] **Week 5-6**: Compliance Monitor Agent + Audit infrastructure
- [ ] **Week 7-8**: RBAC + Dashboard + Integration testing
- [ ] **Week 9-10**: Security audit + HIPAA documentation
- [ ] **Week 11-12**: Performance testing + Regulatory docs
- [ ] **Week 13-14**: Pilot site deployment + Training

---

## 15. Appendix: Glossary & Acronyms

| Term | Definition |
|------|-----------|
| **HIPAA** | Health Insurance Portability & Accountability Act (US privacy law) |
| **GDPR** | General Data Protection Regulation (EU privacy law) |
| **FHIR** | Fast Healthcare Interoperability Resources (health data standard) |
| **EHR** | Electronic Health Record |
| **RAG** | Retrieval-Augmented Generation (LLM + vector search) |
| **PII** | Personally Identifiable Information |
| **IAM** | Identity & Access Management |
| **SLA** | Service Level Agreement |
| **VPC** | Virtual Private Cloud (AWS networking) |
| **KMS** | Key Management Service (AWS encryption) |
| **ECS** | Elastic Container Service (AWS compute) |
| **ALB** | Application Load Balancer |
| **FDA** | Food & Drug Administration (US regulator) |
| **EMA** | European Medicines Agency (EU regulator) |
| **REDCap** | Research Electronic Data Capture (common trial software) |

---

## 16. Next Steps

1. **Week 1 Action Items:**
   - Schedule kickoff meeting with stakeholders (Sponsor, IT, Legal)
   - Provision AWS account + configure VPC
   - Begin Protocol Parser Agent design in LangChain
   - Set up GitHub repo with CI/CD pipeline

2. **Risk Management:**
   - Assign technical lead (LangChain expert)
   - Establish weekly sync (architects + dev leads)
   - Create incident response playbook

3. **Validation:**
   - Collect 3-5 real trial protocols for testing
   - Perform POC with sample site's EHR API
   - Legal review of HIPAA compliance plan

---

**Version History:**
- v1.0 (2026-04-07): Initial blueprint; approved for MVP planning

**Author:** Senior AI Solutions Architect (LangChain, Life Sciences)  
**Review:** Legal (Compliance), IT (Security), Clinical Operations (Usability)

---

