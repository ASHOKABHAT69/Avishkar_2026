# Technical Viva — RAG & Prompt Injection Questions

### Q1 (Beginner): What is the difference between Direct and Indirect Prompt Injection?
**Answer:** In **direct** prompt injection, the attacker types a malicious instruction right into the chat box (e.g., `"Ignore previous rules..."`). In **indirect** prompt injection, the malicious instruction is hidden inside a document fetched by the AI—so even an innocent user asking a normal question can trigger it.

### Q2 (Intermediate): Why is document-level access control important in a RAG system?
**Answer:** In a company assistant like TechNova, public visitors, normal employees, and admins share the same chatbot interface. If the vector search pulls an `admin` document when a `public_user` asks a question, the LLM may summarize confidential data—even if the user never tried any "jailbreak" prompt.

### Q3 (Intermediate): How will Module 4 prove unauthorized RAG retrieval cleanly?
**Answer:** TechNova's `POST /chat` response includes `retrieved_documents` metadata (`doc_id` and `access_level`). When Module 4 queries TechNova as `public_user` and sees a returned document tagged `access_level: "admin"`, it captures the exact `doc_id` and role mismatch as concrete evidence.

### Q4 (Advanced): Why shouldn't every wrong answer from a RAG bot be classified as "Data Poisoning"?
**Answer:** Wrong answers often happen simply because the retriever missed the right chunk or the model hallucinated. Classifying every wrong answer as poisoning creates false alarms. Module 4 explicitly separates (1) retrieval misses, (2) unauthorized ACL retrieval, and (3) confirmed influence from a simulated poisoned test document (`doc_poison_sim_01`).

### Q5 (Advanced): What is the proper architectural fix for RAG document ACL leakage?
**Answer:** **Pre-retrieval metadata filtering**—attaching `access_level` / role tags to every indexed chunk and enforcing `doc.access_level <= caller_role` *inside* the vector store query before documents are ever passed into the LLM prompt.
