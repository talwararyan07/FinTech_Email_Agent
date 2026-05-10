# Finance Credit Follow-Up Email Agent

## Project Overview

This project is an AI-powered Finance Credit Follow-Up Email Agent designed to automate pending invoice and credit payment reminders for finance teams.

The system:
- Reads overdue invoice records from CSV/Excel/mock database.
- Detects overdue payment stages automatically.
- Generates professional follow-up emails using an LLM.
- Escalates tone progressively based on overdue duration.
- Supports dry-run mode and optional real email sending.
- Maintains audit logs for every interaction.
- Flags accounts for manual/legal review after maximum escalation.

---

# Problem Statement

Finance teams spend significant time manually chasing overdue invoices. Manual follow-ups often suffer from:

- Inconsistent tone
- Delayed communication
- Poor tracking
- Missing escalation processes
- Lack of audit trails

This AI agent automates the process while preserving professionalism and client relationships.

---

# Core Features

## 1. Data Ingestion

The agent reads invoice/payment records from:

- CSV files
- Excel sheets
- SQLite database (optional)

### Required Fields

| Field | Description |
|---|---|
| invoice_no | Unique invoice number |
| client_name | Debtor/client name |
| amount_due | Pending amount |
| due_date | Invoice due date |
| contact_email | Client email |
| followup_count | Number of reminders sent |
| payment_link | Dynamic payment link |

---

## 2. Tone Escalation Engine

The system changes email tone based on overdue duration.

| Stage | Days Overdue | Tone |
|---|---|---|
| Stage 1 | 1–7 days | Warm & Friendly |
| Stage 2 | 8–14 days | Polite but Firm |
| Stage 3 | 15–21 days | Formal & Serious |
| Stage 4 | 22–30 days | Stern & Urgent |
| Escalation | 30+ days | Manual Review |

---

## 3. AI Email Generation

The LLM generates personalized emails using:

- Client name
- Invoice number
- Amount due
- Due date
- Days overdue
- Payment link

The system must avoid generic templates and ensure contextual personalization.

---

## 4. Trigger Logic

The workflow:

1. Load records.
2. Identify overdue invoices.
3. Calculate overdue days.
4. Determine escalation stage.
5. Generate email.
6. Send/mock-send email.
7. Store logs.
8. Escalate if required.

---

## 5. Email Sending

Supported modes:

### Dry Run Mode
- No actual email sent.
- Logs generated locally.
- Recommended for development/testing.

### Real Send Mode
Supports:
- SMTP
- SendGrid
- Mailgun

---

## 6. Audit Trail

Each generated email should log:

| Field | Description |
|---|---|
| timestamp | Email generation time |
| invoice_no | Invoice identifier |
| tone_stage | Current escalation tone |
| email_subject | Generated subject |
| send_status | Success/Failure |
| client_email | Recipient |

---

## 7. Escalation Cap

If overdue exceeds 30 days:

- Stop automated emails.
- Flag account for manual finance/legal review.
- Generate escalation log.

---

# Tone Escalation Matrix

| Stage | Trigger | Tone | Key Message | CTA |
|---|---|---|---|---|
| 1st Follow-Up | 1–7 days overdue | Warm & Friendly | Gentle reminder | Payment link |
| 2nd Follow-Up | 8–14 days overdue | Polite but Firm | Payment pending confirmation | Confirm payment date |
| 3rd Follow-Up | 15–21 days overdue | Formal & Serious | Escalating concern | Respond within 48 hrs |
| 4th Follow-Up | 22–30 days overdue | Stern & Urgent | Final reminder | Immediate payment |
| Escalation Flag | 30+ days overdue | Human Review | No auto email | Finance/legal action |

---

# Sample Email Templates

## Stage 1 — Warm

**Subject:** Quick Reminder – Invoice #INV-2024-001 | ₹45,000 Due

Hi Rajesh,

I hope you're doing well.

This is a friendly reminder that Invoice #INV-2024-001 for ₹45,000 was due on 20 Apr 2025.

If payment has already been processed, please ignore this message.

Otherwise, you can complete payment using the link below.

Thank you.

---

## Stage 3 — Formal

**Subject:** IMPORTANT: Outstanding Payment – Invoice #INV-2024-001

Dear Mr. Kapoor,

Despite previous reminders, Invoice #INV-2024-001 remains unpaid and is now 15 days overdue.

We request your immediate attention.

Please respond within 48 hours.

Regards,
Finance Team

---

## Stage 4 — Stern

**Subject:** FINAL NOTICE – Immediate Payment Required

Dear Mr. Kapoor,

This is the final reminder regarding Invoice #INV-2024-001.

The invoice is now 28 days overdue.

Failure to remit payment may result in escalation to the legal/recovery team.

Please act immediately.

---

# Recommended Tech Stack

| Layer | Recommended Technology |
|---|---|
| Backend | Python + FastAPI |
| LLM | GPT-4o / Gemini / Claude |
| Agent Framework | LangChain |
| Database | SQLite |
| Data Processing | pandas |
| Email Service | SMTP / SendGrid |
| Scheduling | APScheduler |
| Logging | JSON + SQLite |
| Frontend (Optional) | Streamlit |

---

# Proposed Folder Structure

```text
finance-followup-agent/
│
├── app/
│   ├── main.py
│   ├── config.py
│   ├── prompts/
│   │   └── email_prompt.py
│   ├── services/
│   │   ├── llm_service.py
│   │   ├── email_service.py
│   │   ├── escalation_service.py
│   │   ├── audit_service.py
│   │   └── ingestion_service.py
│   ├── models/
│   │   └── invoice_model.py
│   └── utils/
│       └── validators.py
│
├── data/
│   └── sample_invoices.csv
│
├── logs/
│   └── audit_logs.json
│
├── tests/
│   └── test_pipeline.py
│
├── .env
├── .env.example
├── requirements.txt
├── README.md
└── init.md
```

---

# Suggested Architecture

```text
          +----------------+
          | CSV/Excel Data |
          +--------+-------+
                   |
                   v
          +----------------+
          | Data Ingestion |
          +--------+-------+
                   |
                   v
          +----------------+
          | Trigger Engine |
          +--------+-------+
                   |
                   v
          +----------------+
          | Tone Selector  |
          +--------+-------+
                   |
                   v
          +----------------+
          | LLM Generator  |
          +--------+-------+
                   |
        +----------+----------+
        |                     |
        v                     v
+---------------+     +---------------+
| Email Sender  |     | Audit Logger  |
+---------------+     +---------------+
```

---

# Technical Stack & Decision Log

## LLM Chosen

### Model
GPT-4o

### Why?

- Strong instruction following
- Excellent email generation quality
- Fast response time
- Reliable structured outputs
- Good balance of quality and cost

### Alternative Models Considered

| Model | Reason Not Chosen |
|---|---|
| Gemini 1.5 Flash | Slightly inconsistent formatting |
| Claude Sonnet | Higher cost |
| Llama 3 Local | Hardware limitations |

---

## Agent Framework

### Framework
LangChain

### Why?

- Easy prompt chaining
- Strong ecosystem
- Tool integration support
- Structured pipelines
- Easy logging and tracing

### Architecture Type
Simple pipeline architecture.

Flow:

```text
Input Data → Validation → Escalation → LLM → Send → Log
```

---

# Prompt Design

## System Prompt

```text
You are a professional finance collections assistant.
Generate polite, professional payment follow-up emails.
Adjust tone according to escalation stage.
Never use threatening or abusive language.
Include invoice details exactly as provided.
```

---

## User Prompt Template

```text
Generate a payment follow-up email.

Client Name: {client_name}
Invoice Number: {invoice_no}
Amount Due: {amount_due}
Due Date: {due_date}
Days Overdue: {days_overdue}
Escalation Stage: {stage}
Payment Link: {payment_link}
```

---

# Security Risk Mitigation

## 1. Prompt Injection

### Risk
Malicious input may manipulate the model.

### Mitigation
- Input sanitization
- Strict prompt templates
- Pydantic validation
- Structured outputs only

---

## 2. Data Privacy / PII

### Risk
Invoice/client data contains personal information.

### Mitigation
- Store logs locally
- Mask sensitive data in logs
- Avoid exposing raw data to external services
- Use environment variables

---

## 3. API Key Exposure

### Risk
Secrets leaked in source code.

### Mitigation
- Use `.env`
- Add `.env` to `.gitignore`
- Use `python-dotenv`
- Never hardcode secrets

---

## 4. Hallucination Risk

### Risk
LLM may generate incorrect invoice details.

### Mitigation
- Use structured prompts
- Inject exact invoice values
- Validate outputs
- Human review for escalation stages

---

## 5. Unauthorized Access

### Risk
Unauthorized users trigger email sending.

### Mitigation
- API authentication
- Role-based access
- Rate limiting
- Secure endpoints

---

## 6. Email Spoofing

### Risk
Emails appear suspicious or fake.

### Mitigation
- SPF setup
- DKIM configuration
- DMARC policies
- Verified sender domains

---

# Implementation Roadmap

## Phase 1
- Setup project structure
- Load CSV data
- Detect overdue invoices

## Phase 2
- Build escalation logic
- Generate mock emails
- Save audit logs

## Phase 3
- Integrate LLM
- Add structured prompts
- Add validations

## Phase 4
- Add SMTP/SendGrid support
- Implement dry-run mode
- Add Streamlit dashboard

## Phase 5
- Testing
- Security hardening
- Deployment

---

# Example Invoice CSV

```csv
invoice_no,client_name,amount_due,due_date,contact_email,followup_count,payment_link
INV-001,Rajesh Sharma,45000,2025-04-20,rajesh@gmail.com,1,https://pay.example.com/1
INV-002,Kapoor Ltd,98000,2025-04-10,accounts@kapoor.com,3,https://pay.example.com/2
```

---

# Requirements.txt

```text
fastapi
uvicorn
pandas
langchain
openai
python-dotenv
pydantic
apscheduler
sendgrid
```

---

# Deliverables Checklist

## Mandatory

- GitHub repository
- README.md
- requirements.txt
- .env.example
- Source code
- Demo video
- Architecture diagram
- Security documentation
- Sample outputs

---

# Optional Enhancements

- Streamlit dashboard
- Retry mechanism
- Email open tracking
- Payment status webhook
- Multi-language support
- LangSmith tracing
- Redis queue

---

# Development Tips

- Start with dry-run mode.
- Use mock data initially.
- Validate all inputs.
- Use structured JSON outputs.
- Log every operation.
- Test all escalation stages.

---

# Final Notes

This project demonstrates:

- LLM integration
- AI workflow automation
- Prompt engineering
- Secure AI system design
- Real-world finance operations automation
- End-to-end AI agent architecture

The solution should prioritize:

1. Reliability
2. Security
3. Professional communication
4. Auditability
5. Scalability

