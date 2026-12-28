# Design Note v1 — SAP S/4HANA Opportunity Radar

**Data source:** SEC EDGAR  
**Initial scope:** US companies and public SEC filings from the previous 90 days.

### 1. Data source and access

The initial collector will use SEC EDGAR public data:

- Form D: Private-company fundraising activity.
- Form 8-K: Acquisitions, leadership changes and material corporate events.
- Form S-1: IPO preparation and relevant business disclosures.

Company submissions JSON, EDGAR filing indexes and filing documents will be used for discovery and retrieval.

SEC provides public API access without authentication. Automated collection will use a declared User-Agent with a contact email, respect the maximum rate of 10 requests per second, and download only required information. SEC privacy and security policies will be followed.

References: SEC Developer Resources and Accessing EDGAR Data.

### 2. Architecture

The implementation will follow a modular pipeline with a shared signal record and SQLite evidence store.

Python will handle collection, validation, company matching, scoring and orchestration. An LLM with structured Pydantic output will extract business signals and generate evidence-grounded opportunity summaries.

Scoring weights and target-segment filters will be configurable through YAML files.

### 3. Handling known challenges

- **Company matching:** Use SEC CIK as the primary identifier, normalised company names and manual overrides. Preserve subsidiary identities where distinguishable.
- **Unsupported claims:** Validate extracted evidence sentences against original filing text. Summaries will use only validated evidence.
- **Autonomous agents:** Use a deterministic pipeline. LLM usage will be restricted to signal extraction and summarisation.
- **Silent failures:** Maintain execution logs, detect zero-result collectors and trigger alerts.
- **Private companies:** Use Form D to identify fundraising activity. Acknowledge that SEC coverage is incomplete for private companies and that additional sources will be needed.

### 4. Scope exclusions

The initial implementation will not include LinkedIn, paid data sources, public-sector tenders, autonomous research agents, machine-learning scoring or external sales outreach. No personal data about individuals will be stored.

### 5. Initial milestone

Deliver one working SEC-based pipeline covering collection, signal extraction, evidence validation, company matching, rule-based scoring and evidence-backed summaries, with results published to Google Sheets.
