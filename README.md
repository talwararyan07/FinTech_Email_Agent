# Fortress: AI-Driven Invoice Collection System

Fortress is a production-grade, multi-agent AI system designed to automate the invoice collection process. It features a deterministic escalation engine, robust human-in-the-loop safety caps, and a real-time analytics dashboard.

## System Architecture Overview

The system is fully containerized and consists of four core services:
1. **Next.js Frontend:** A Single Page Application (SPA) dashboard for real-time monitoring and manual intervention.
2. **FastAPI Backend:** The main server handling API requests, trigger endpoints, and database interactions.
3. **Redis Cache:** The message broker handling asynchronous task queues.
4. **Celery Worker:** The background processor that orchestrates the AutoGen AI agents to draft compliance-checked emails.

### Single Source of Truth
The platform utilizes a unified **SQLite Database** (`app.db`) configured with Write-Ahead Logging (WAL) to support concurrent read/writes. This database acts as the single source of truth for the entire platform, tracking the `status` and `tone_stage` of every invoice.

---

## Technical Stack & Decision Log

### 1. LLM Chosen
* **Model Name:** `llama-3.3-70b-versatile`
* **Provider:** Groq
* **Version/Tier:** On-Demand

**Justification:**
While the initial plan considered GPT-4o, the system was migrated to Groq's `llama-3.3-70b-versatile` for several critical reasons:
1. **Ultra-Low Latency:** Groq's LPU inference engine provides near-instantaneous token generation. Because this system relies on a multi-agent "GroupChat" where 3 distinct AI agents must converse and negotiate a draft *before* a Celery background task can resolve, low latency is critical to prevent the task queue from bottlenecking.
2. **Prompt Adherence:** The 70B parameter Llama 3.3 model exhibits excellent prompt adherence and instruction following, which is absolutely mandatory when scaling the "Tone Stage" from 1 (polite) to 4 (firm legal warning).
3. **Cost Efficiency:** Processing thousands of invoices daily via a multi-agent framework requires significant token consumption. Llama-3.3 on Groq provides a highly cost-effective alternative to GPT-4o without sacrificing the reasoning capabilities required for compliance checks.

### 2. Agent Framework
* **Framework:** Microsoft AutoGen (`pyautogen`)
* **Version:** `0.2.35`

**Explanation of Architecture:**
To completely eliminate the risk of LLM hallucinations and ensure strict legal compliance in collection emails, the system uses a Multi-Agent architecture orchestrated by AutoGen's `GroupChatManager`. 

Instead of a single zero-shot prompt, the task is divided among specialized personas:
- **SystemProxy:** Injects the raw, validated invoice data.
- **DataAnalyst:** Summarizes the debt context.
- **CollectionsSpecialist:** Drafts the email based on the deterministic Tone Stage.
- **ComplianceReviewer:** Acts as a hard guardrail—if the draft is too aggressive or makes unauthorized threats, the Reviewer rejects it and forces the Specialist to rewrite it. The pipeline only terminates when the Reviewer issues an `APPROVED:` token.

**Agent Flow Diagram:**
```mermaid
graph TD;
    A[FastAPI / Celery Worker] -->|Triggers| B(SystemProxy)
    B -->|Injects Invoice Data| C{GroupChat Manager}
    
    C <-->|1. Summarize| D[Data Analyst Agent]
    C <-->|2. Draft Email via Tone Stage| E[Collections Specialist Agent]
    C <-->|3. Audit & Approve| F[Compliance Reviewer Agent]
    
    F -->|If Failed| E
    F -->|If APPROVED| G[Extract Final Email]
    G --> H[Resend API / JSON Logger]
```

### 3. Prompt Design & Guardrails

The system relies on strict persona-based system prompts to enforce behavior.

**Key System Prompts:**
1. **Data Analyst:** *"You are a meticulous data analyst. You review invoice details and summarize the debt situation clearly. Do not write the email yourself."*
2. **Collections Specialist:** *"You are a Collections Specialist. Your job is to draft a collection email. The escalation tone stage is {invoice.tone_stage} (1=Polite, 2=Firm, 3=Urgent, 4=Final Notice). Always be professional. Ensure the exact amount due and due date are included."*
3. **Compliance Reviewer (The Guardrail):** *"You are a Compliance Reviewer. You check the drafted email to ensure: 1. It is legally compliant and does not make unauthorized threats. 2. It matches the required tone stage accurately. If approved, respond strictly with 'APPROVED: <email content>'. If not, ask for a rewrite."*

**Guardrails Applied:**
1. **Pre-LLM Data Validation (Pydantic):** Before the LLM is invoked, raw Parquet data is parsed through strict Pydantic models. This ensures `amount_due` is a float, dates are valid, and `tone_stage` is deterministically calculated using Python math, preventing the LLM from hallucinating debt amounts.
2. **Escalation Cap (Hardcoded Override):** If an invoice is >30 days overdue, Python intercepts the logic and assigns it Tone Stage 5. It bypasses the AutoGen framework entirely, logs `MANUAL REVIEW FLAGGED`, and refuses to generate an email.
3. **Adversarial Review:** The `ComplianceReviewer` acts as an adversarial agent within the chat loop. It is explicitly prompted to search for unauthorized threats, ensuring human-like oversight over the drafting process.
4. **Regex Termination:** The AutoGen chat loop is configured to only terminate when the exact string `APPROVED:` is detected, ensuring no draft escapes the pipeline without explicit sign-off from the Reviewer agent.

## Security Measures

The Finance Credit Follow-Up Email Agent includes multiple security measures to ensure safe and reliable operation:

* **Prompt Injection Prevention:** All user inputs are sanitized and validated using structured Pydantic schemas before being processed by the LLM.
* **Data Privacy:** Since invoice and email data may contain sensitive personal information, the system follows strict data privacy practices such as local data processing, masking sensitive information in logs, and avoiding unnecessary sharing of plaintext PII with external cloud models.
* **Credential Security:** API keys and credentials are secured using `.env` files and `python-dotenv`, while sensitive files are excluded from version control through `.gitignore` to avoid accidental exposure.
* **Hallucination Mitigation:** To reduce hallucination risks where the LLM may generate incorrect email content or invoice details, the application uses structured outputs, validation checks, confidence thresholds, and a mandatory compliance review agent, alongside optional human review for higher escalation stages.
* **Access Control:** Unauthorized access is mitigated through API authentication, OAuth protection, and rate limiting on exposed endpoints.
* **Email Safety:** Email spoofing risks are addressed using SPF, DKIM, and DMARC configurations along with verified sender domains and dry-run testing modes (`DRY_RUN=True`) to ensure safe email delivery during development and production.

---

## How to Run

1. Ensure Docker Desktop is running.
2. Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY=gsk_your_key_here
   RESEND_API_KEY=re_your_key_here
   DRY_RUN=True
   ```
3. Build and start the infrastructure:
   ```bash
   docker-compose up -d --build
   ```
4. Access the Dashboard at `http://localhost:3000`.