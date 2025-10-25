-- Create financial document tables

CREATE TABLE IF NOT EXISTS dataroom (
    id UUID PRIMARY KEY,
    name VARCHAR NOT NULL,
    description TEXT,
    report_id UUID REFERENCES report(id),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS financialdocument (
    id UUID PRIMARY KEY,
    filename VARCHAR NOT NULL,
    document_type TEXT NOT NULL,
    file_path TEXT NOT NULL,
    dataroom_id UUID NOT NULL REFERENCES dataroom(id) ON DELETE CASCADE,
    markdown_content TEXT,
    extracted_data TEXT,
    processing_status TEXT NOT NULL DEFAULT 'pending',
    financial_health_score FLOAT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_financialdocument_id ON financialdocument(id);
CREATE INDEX IF NOT EXISTS ix_financialdocument_filename ON financialdocument(filename);

CREATE TABLE IF NOT EXISTS financialmetrics (
    id SERIAL PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES financialdocument(id) ON DELETE CASCADE,
    revenue FLOAT,
    ebitda FLOAT,
    net_income FLOAT,
    gross_profit FLOAT,
    total_debt FLOAT,
    shareholders_equity FLOAT,
    operating_cash_flow FLOAT,
    total_assets FLOAT,
    current_assets FLOAT,
    current_liabilities FLOAT,
    debt_to_equity_ratio FLOAT,
    net_margin FLOAT,
    roe FLOAT,
    debt_coverage_ratio FLOAT,
    current_ratio FLOAT,
    computed_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS documentchunk (
    id SERIAL PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES financialdocument(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    start_char INTEGER,
    end_char INTEGER,
    embedding TEXT
);

CREATE TABLE IF NOT EXISTS financialriskflag (
    id SERIAL PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES financialdocument(id) ON DELETE CASCADE,
    risk_type VARCHAR NOT NULL,
    severity TEXT NOT NULL,
    description TEXT NOT NULL,
    cited_source TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_financialriskflag_risk_type ON financialriskflag(risk_type);
CREATE INDEX IF NOT EXISTS ix_dataroom_id ON dataroom(id);
