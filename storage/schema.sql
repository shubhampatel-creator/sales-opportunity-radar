CREATE TABLE companies (
    company_id TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    sec_cik TEXT UNIQUE,
    website_domain TEXT,
    industry TEXT,
    headquarters_country TEXT,
    parent_company_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_company_id)
        REFERENCES companies(company_id)
);

CREATE TABLE documents (
    document_id TEXT PRIMARY KEY,
    sec_cik TEXT,
    accession_number TEXT UNIQUE,
    filing_type TEXT,
    title TEXT,
    source_url TEXT NOT NULL,
    published_date DATE,
    document_text TEXT,
    content_hash TEXT UNIQUE,
    collected_at TIMESTAMP,
    run_id TEXT,
    company_id TEXT,
    FOREIGN KEY (company_id)
        REFERENCES companies(company_id)
);

CREATE TABLE signals (
    signal_id TEXT PRIMARY KEY,
    company_id TEXT,
    document_id TEXT NOT NULL,
    signal_type TEXT NOT NULL,
    signal_date DATE,
    company_name_raw TEXT,
    evidence_sentence TEXT NOT NULL,
    confidence REAL,
    extracted_at TIMESTAMP,
    run_id TEXT,
    FOREIGN KEY (company_id)
        REFERENCES companies(company_id),
    FOREIGN KEY (document_id)
        REFERENCES documents(document_id)
);

CREATE TABLE scores (
    score_id TEXT PRIMARY KEY,
    company_id TEXT NOT NULL,
    total_score REAL,
    score_breakdown TEXT,
    calculated_at TIMESTAMP,
    run_id TEXT
);

CREATE TABLE feedback (
    feedback_id TEXT PRIMARY KEY,
    company_id TEXT NOT NULL,
    feedback_type TEXT,
    note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE pipeline_runs (
    run_id TEXT PRIMARY KEY,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    status TEXT,
    documents_collected INTEGER DEFAULT 0,
    signals_extracted INTEGER DEFAULT 0,
    companies_identified INTEGER DEFAULT 0,
    estimated_cost REAL,
    error_message TEXT
);
