DROP TABLE IF EXISTS evaluation_metrics CASCADE;
DROP TABLE IF EXISTS analysis_logs CASCADE;
DROP TABLE IF EXISTS extracted_metrics CASCADE;
DROP TABLE IF EXISTS financial_reports CASCADE;
DROP TABLE IF EXISTS company_metadata CASCADE;
DROP TYPE IF EXISTS report_type_enum CASCADE;
DROP TYPE IF EXISTS processing_status_enum CASCADE;

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE TYPE report_type_enum AS ENUM ('ESG', 'ANNUAL');
CREATE TYPE processing_status_enum AS ENUM ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED');

CREATE TABLE company_metadata (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ticker_symbol VARCHAR(10) UNIQUE NOT NULL,
    company_name TEXT NOT NULL,
    industry_sector TEXT,
    fiscal_year_end DATE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE financial_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_name TEXT NOT NULL,
    report_year INT NOT NULL,
    report_type report_type_enum NOT NULL,
    raw_pdf_url TEXT NOT NULL,
    processing_state JSONB DEFAULT '{}',
    status processing_status_enum DEFAULT 'PENDING',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE extracted_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_id UUID REFERENCES financial_reports(id) ON DELETE CASCADE,
    metric_name TEXT NOT NULL,
    metric_value JSONB NOT NULL,
    context_snippet TEXT,
    confidence_score FLOAT,
    reasoning_path TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE evaluation_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_id UUID REFERENCES financial_reports(id) ON DELETE CASCADE,
    question TEXT,
    expected_value TEXT,
    actual_value TEXT,
    is_match BOOLEAN,
    semantic_similarity FLOAT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE system_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    service_name VARCHAR(50),
    log_level VARCHAR(10),
    message TEXT,
    trace_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_report_status ON financial_reports(status);
CREATE INDEX idx_metric_report_id ON extracted_metrics(report_id);
CREATE INDEX idx_eval_report_id ON evaluation_metrics(report_id);
CREATE INDEX idx_company_ticker ON company_metadata(ticker_symbol);