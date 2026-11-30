# Technical Viva — Database & Architecture Questions

### Q1 (Beginner): Why did you use SQLite now if production apps often use PostgreSQL?
**Answer:** SQLite is zero-configuration and lives in a single local file, making hackathon setup and offline demos effortless. Because we use SQLAlchemy ORM and `DATABASE_URL` in `.env`, migrating to PostgreSQL later requires no rewrite of business logic.

### Q2 (Intermediate): How are PromptShield's database models kept independent from API payloads?
**Answer:** SQLAlchemy ORM models (`backend/app/connector/models.py`) define database storage, while Pydantic schemas (`backend/app/connector/schemas.py`) validate HTTP requests and format JSON responses. This prevents internal database fields or future sensitive columns from leaking accidentally.

### Q3 (Intermediate): Why store `metadata_json` on the `TargetApplication` table during Module 1?
**Answer:** Caching TechNova's `/metadata` snapshot (supported roles, capabilities, simulated vulnerability profile) lets the UI and Module 2's test selector know what features the target supports without repeatedly re-polling `/metadata` on every page load.

### Q4 (Advanced): How does the folder structure support parallel team development across Modules 2–8?
**Answer:** Each module owns its own package (`testing_engine/`, `prompt_injection/`, `rag_scanner/`, `sensitive_data/`, `agent_safety/`, `risk_engine/`, `reporting/`) and shares only well-defined interfaces: `TargetApplication` from `connector/`, `SessionLocal` from `database/`, and `api_router` from `api/`. Two teammates can work on Module 3 and Module 4 simultaneously without merge conflicts.

### Q5 (Advanced): How does your human review audit trail preserve integrity?
**Answer:** In Module 7's database design, `automated_severity` on `findings` is never overwritten when a human reviewer changes status or severity; instead, `review_decisions` appends a new timestamped record with reviewer decision and comment, preserving full provenance.
