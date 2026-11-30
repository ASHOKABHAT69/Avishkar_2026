# PromptShield AI — Project Overview

> **Implementation Status Notice:** PromptShield AI is being built incrementally across 8 modules. Currently, **Project Initialization** and **Module 1 (Target Application Connector + TechNova AI Assistant)** are the active implementation scope. Modules 2–8 described in this document represent the planned end-to-end architecture.

---

## 1. Beginner-Friendly Introduction

Imagine a software company builds a new AI assistant (like a customer support chatbot or an internal company search bot) that reads company documents and answers employee or customer questions. Before launching a normal website, engineers run security tests to make sure hackers cannot steal passwords or break into admin pages.

**PromptShield AI does that same pre-launch security check—specifically for AI applications.**

Instead of waiting for real users to trick the AI into leaking secrets, following hidden malicious instructions, or accessing private admin files, PromptShield AI acts as a **controlled security testing laboratory**. It connects to a test AI app (our sample **TechNova AI Assistant**), sends safe, simulated test prompts, observes how the AI responds, flags risky behaviors, lets a human reviewer confirm or dismiss each finding, and generates a clear security report.

**Key distinction:** PromptShield AI is **not** a general-purpose chatbot. It is a **security assessment tool** built for developers and security teams.

---

## 2. Technical Overview

**PromptShield AI** (*AI Security Testing Platform — Intelligent Prompt Injection, Data Poisoning and LLM Vulnerability Detection System*) is a modular cybersecurity assessment platform consisting of three isolated services:

1. **PromptShield Frontend (React + TypeScript + Tailwind CSS):** A cybersecurity dashboard for registering target AI endpoints, selecting and executing security test suites, inspecting evidence, performing human risk triage, comparing benchmarks, and exporting HTML/PDF security reports.
2. **PromptShield Backend (Python + FastAPI + SQLAlchemy):** The core orchestration engine housing the Target Application Connector (Module 1), Test Registry & Runner (Module 2), specialized evaluation scanners (Modules 3–6), OWASP GenAI Risk Engine & Review Audit Trail (Module 7), and Report/Benchmark Generator (Module 8).
3. **Controlled Sample Target Application (`TechNova AI Assistant`):** A deliberately vulnerable, locally hosted FastAPI AI/RAG/Agent simulation with fictional documents, simulated user roles (`public_user`, `employee`, `admin`), fake canary secrets, and sandboxed mock tools.

---

## 3. Why This Project Is Needed & Problem It Solves

Modern organizations deploy three kinds of LLM-powered features:
- **Chatbots** backed by hidden system prompts and APIs.
- **RAG (Retrieval-Augmented Generation) apps** that pull internal documents into the LLM's context.
- **AI Agents** that invoke external or internal tools on a user's behalf.

Traditional web scanners (like SQL injection or XSS scanners) cannot detect AI-native weaknesses such as:
- **Prompt Injection & Jailbreaks:** User input overriding developer instructions.
- **System Prompt & Secret Exposure:** Trick prompts causing the model to repeat confidential instructions or embedded tokens.
- **RAG Access-Control Leakage & Poisoning:** Retrieving restricted documents for low-privilege users, or poisoned knowledge-base text hijacking the answer.
- **Unauthorized Agent Tool Calls:** An AI calling privileged tools without permission or user confirmation.

Teams also lack a single reproducible workflow to **test safely before deployment, map findings to OWASP GenAI risks, keep humans in the loop, and export audit-ready reports**.

---

## 4. Target Users

| User Role | How They Use PromptShield AI |
|---|---|
| **AI / Backend Developers** | Validate chatbot, RAG, and agent endpoints locally before shipping changes. |
| **Application Security (AppSec) Engineers** | Run repeatable red-team test suites, inspect raw prompt/response evidence, and classify risks. |
| **Security Reviewers / Compliance Leads** | Review automated classifications, filter false positives, record audit comments, and download reports. |
| **Hackathon / Academic Teams** | Demonstrate concrete LLM vulnerabilities safely using deterministic mock providers without API costs. |

---

## 5. Major Features (Current vs. Planned)

- **Implemented in Module 1:**
  - Controlled sample vulnerable AI target (`TechNova AI Assistant`) with deterministic mock responses and role-based fictional data.
  - Security-hardened Target Application Connector (`backend/app/connector/`) with URL/host allowlisting, redirect blocking, timeout handling, latency measurement, metadata discovery, and SQLite persistence.
  - Target Applications management UI in the React dashboard.
- **Planned in Modules 2–8:**
  - Central Test Registry, repeatable Test Runner, and coverage tracking (Module 2).
  - Direct & indirect Prompt Injection evaluation suite (Module 3).
  - RAG access-control & simulated poisoning scanner (Module 4).
  - Canary secret leakage & output-filtering evaluator (Module 5).
  - Sandboxed Agent & Tool permission boundary tests (Module 6).
  - OWASP GenAI risk classification & human-review audit workflow (Module 7).
  - Executive vulnerability dashboard, historical trends, benchmarks, and PDF/HTML reports (Module 8).

---

## 6. How It Is Different From a Normal AI Chatbot

| Dimension | Normal AI Chatbot | PromptShield AI |
|---|---|---|
| **Primary Goal** | Answer user questions helpfully | Discover and document AI security weaknesses |
| **Inputs** | Free-form user queries | Structured, repeatable adversarial and boundary test cases |
| **Outputs** | Conversational text | Pass/fail verdicts, evidence logs, OWASP risk classifications, and reports |
| **Oversight** | Minimal or post-hoc moderation | Built-in human review workflow (confirm, adjust severity, dismiss false positives) |
| **Safety Boundary** | Faces end users directly | Connects only to approved/controlled local testing targets |

---

## 7. End-to-End Workflow

```mermaid
flowchart LR
    A["1. Register & Verify Target (M1)"] --> B["2. Select & Run Test Suite (M2)"]
    B --> C["3. Execute Scanners: Injection, RAG, Leakage, Agent (M3-M6)"]
    C --> D["4. Classify Findings & Map to OWASP GenAI (M7)"]
    D --> E["5. Human Review & Audit Decision (M7)"]
    E --> F["6. Dashboard Analytics, Benchmarks & Report Export (M8)"]
```

1. **Connect (M1):** Developer registers `TechNova AI Assistant` (`http://127.0.0.1:8001`) and verifies health and metadata.
2. **Orchestrate (M2):** Security tester selects individual tests or full categories and triggers a repeatable run.
3. **Evaluate (M3–M6):** PromptShield sends controlled prompts, inspects responses, retrieved document IDs/permissions, canary leaks, and simulated tool calls.
4. **Classify & Review (M7):** Automated engine maps failures to potential vulnerabilities (Critical/High/Medium/Low + OWASP GenAI); human reviewer confirms or dismisses findings.
5. **Report & Compare (M8):** Team views dashboard metrics, compares runs across configurations, and exports a reproducible HTML/PDF report.
