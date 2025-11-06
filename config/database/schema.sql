-- GOVCOPP Research Database Schema
-- Database for storing researcher information and publications

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Set timezone
SET timezone = 'UTC';

-- ==========================================
-- RESEARCHERS TABLE
-- ==========================================
CREATE TABLE IF NOT EXISTS researchers (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,

    -- Basic Information
    full_name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    profile_url TEXT,

    -- Academic Identifiers
    ciencia_id VARCHAR(50) UNIQUE,
    orcid VARCHAR(19) UNIQUE, -- Format: 0000-0000-0000-0000
    scopus_id VARCHAR(50) UNIQUE,
    google_scholar_id VARCHAR(50),
    researchgate_id VARCHAR(100),

    -- Contact
    email VARCHAR(255),

    -- Metadata
    affiliation TEXT,
    department TEXT,
    position VARCHAR(100),
    research_interests TEXT[],

    -- Scraping Metadata
    last_scraped_at TIMESTAMP,
    scrape_status VARCHAR(50) DEFAULT 'pending', -- pending, success, failed, partial
    scrape_error TEXT,

    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for researchers
CREATE INDEX idx_researchers_ciencia_id ON researchers(ciencia_id);
CREATE INDEX idx_researchers_orcid ON researchers(orcid);
CREATE INDEX idx_researchers_scopus_id ON researchers(scopus_id);
CREATE INDEX idx_researchers_email ON researchers(email);
CREATE INDEX idx_researchers_scrape_status ON researchers(scrape_status);
CREATE INDEX idx_researchers_full_name ON researchers(full_name);

-- ==========================================
-- PUBLICATIONS TABLE
-- ==========================================
CREATE TABLE IF NOT EXISTS publications (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,

    -- Identifiers
    doi VARCHAR(255) UNIQUE,
    scopus_eid VARCHAR(100) UNIQUE,
    pubmed_id VARCHAR(50),

    -- Basic Information
    title TEXT NOT NULL,
    abstract TEXT,
    publication_year INTEGER,
    publication_date DATE,

    -- Publication Details
    journal_name VARCHAR(500),
    journal_issn VARCHAR(20),
    volume VARCHAR(50),
    issue VARCHAR(50),
    pages VARCHAR(50),

    -- Type and Status
    publication_type VARCHAR(100), -- article, conference, book chapter, etc.
    document_type VARCHAR(100),
    publication_stage VARCHAR(100), -- final, article in press, etc.

    -- Metrics
    citation_count INTEGER DEFAULT 0,
    cited_by_count INTEGER DEFAULT 0,

    -- Publisher Information
    publisher VARCHAR(255),

    -- Subject Areas
    subject_areas TEXT[],
    keywords TEXT[],

    -- Open Access
    open_access BOOLEAN DEFAULT FALSE,
    open_access_type VARCHAR(50),

    -- External Links
    scopus_url TEXT,
    publisher_url TEXT,
    pdf_url TEXT,

    -- Raw Data
    raw_data JSONB,

    -- Scraping Metadata
    source VARCHAR(50) DEFAULT 'scopus', -- scopus, crossref, pubmed, etc.
    last_updated_at TIMESTAMP,

    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for publications
CREATE INDEX idx_publications_doi ON publications(doi);
CREATE INDEX idx_publications_scopus_eid ON publications(scopus_eid);
CREATE INDEX idx_publications_title ON publications USING gin(to_tsvector('english', title));
CREATE INDEX idx_publications_year ON publications(publication_year);
CREATE INDEX idx_publications_journal ON publications(journal_name);
CREATE INDEX idx_publications_type ON publications(publication_type);
CREATE INDEX idx_publications_citation_count ON publications(citation_count DESC);

-- ==========================================
-- RESEARCHER_PUBLICATIONS (Many-to-Many)
-- ==========================================
CREATE TABLE IF NOT EXISTS researcher_publications (
    id SERIAL PRIMARY KEY,
    researcher_id INTEGER NOT NULL REFERENCES researchers(id) ON DELETE CASCADE,
    publication_id INTEGER NOT NULL REFERENCES publications(id) ON DELETE CASCADE,

    -- Authorship Details
    author_position INTEGER, -- 1 = first author, etc.
    is_corresponding_author BOOLEAN DEFAULT FALSE,
    affiliation_at_publication TEXT,

    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(researcher_id, publication_id)
);

-- Indexes for researcher_publications
CREATE INDEX idx_researcher_publications_researcher ON researcher_publications(researcher_id);
CREATE INDEX idx_researcher_publications_publication ON researcher_publications(publication_id);
CREATE INDEX idx_researcher_publications_position ON researcher_publications(author_position);

-- ==========================================
-- AUTHORS TABLE (for non-GOVCOPP authors)
-- ==========================================
CREATE TABLE IF NOT EXISTS authors (
    id SERIAL PRIMARY KEY,
    uuid UUID DEFAULT uuid_generate_v4() UNIQUE NOT NULL,

    full_name VARCHAR(255) NOT NULL,
    scopus_author_id VARCHAR(50),
    orcid VARCHAR(19),

    affiliation TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(full_name, scopus_author_id)
);

CREATE INDEX idx_authors_scopus_id ON authors(scopus_author_id);
CREATE INDEX idx_authors_orcid ON authors(orcid);

-- ==========================================
-- PUBLICATION_AUTHORS (Many-to-Many)
-- ==========================================
CREATE TABLE IF NOT EXISTS publication_authors (
    id SERIAL PRIMARY KEY,
    publication_id INTEGER NOT NULL REFERENCES publications(id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL REFERENCES authors(id) ON DELETE CASCADE,

    author_position INTEGER,
    is_corresponding_author BOOLEAN DEFAULT FALSE,
    affiliation_at_publication TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(publication_id, author_id)
);

CREATE INDEX idx_publication_authors_publication ON publication_authors(publication_id);
CREATE INDEX idx_publication_authors_author ON publication_authors(author_id);

-- ==========================================
-- SCRAPING LOGS
-- ==========================================
CREATE TABLE IF NOT EXISTS scraping_logs (
    id SERIAL PRIMARY KEY,

    scrape_type VARCHAR(50) NOT NULL, -- member_list, member_detail, scopus_publications
    target_url TEXT,
    target_id VARCHAR(100),

    status VARCHAR(50) NOT NULL, -- success, failed, partial
    records_processed INTEGER DEFAULT 0,
    records_failed INTEGER DEFAULT 0,

    error_message TEXT,
    error_details JSONB,

    duration_seconds NUMERIC(10, 2),

    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,

    metadata JSONB
);

CREATE INDEX idx_scraping_logs_type ON scraping_logs(scrape_type);
CREATE INDEX idx_scraping_logs_status ON scraping_logs(status);
CREATE INDEX idx_scraping_logs_started ON scraping_logs(started_at DESC);

-- ==========================================
-- API REQUEST CACHE
-- ==========================================
CREATE TABLE IF NOT EXISTS api_cache (
    id SERIAL PRIMARY KEY,

    cache_key VARCHAR(255) UNIQUE NOT NULL,
    api_provider VARCHAR(50) NOT NULL, -- scopus, crossref, etc.

    request_url TEXT,
    request_params JSONB,

    response_data JSONB NOT NULL,
    response_status INTEGER,

    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_api_cache_key ON api_cache(cache_key);
CREATE INDEX idx_api_cache_provider ON api_cache(api_provider);
CREATE INDEX idx_api_cache_expires ON api_cache(expires_at);

-- ==========================================
-- TRIGGERS FOR UPDATED_AT
-- ==========================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for researchers
CREATE TRIGGER update_researchers_updated_at
    BEFORE UPDATE ON researchers
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for publications
CREATE TRIGGER update_publications_updated_at
    BEFORE UPDATE ON publications
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for authors
CREATE TRIGGER update_authors_updated_at
    BEFORE UPDATE ON authors
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ==========================================
-- VIEWS FOR COMMON QUERIES
-- ==========================================

-- View: Researcher publication statistics
CREATE OR REPLACE VIEW researcher_stats AS
SELECT
    r.id,
    r.full_name,
    r.scopus_id,
    r.orcid,
    COUNT(DISTINCT rp.publication_id) as total_publications,
    SUM(p.citation_count) as total_citations,
    MAX(p.publication_year) as latest_publication_year,
    MIN(p.publication_year) as earliest_publication_year
FROM researchers r
LEFT JOIN researcher_publications rp ON r.id = rp.researcher_id
LEFT JOIN publications p ON rp.publication_id = p.id
GROUP BY r.id, r.full_name, r.scopus_id, r.orcid;

-- View: Recent publications
CREATE OR REPLACE VIEW recent_publications AS
SELECT
    p.*,
    COUNT(rp.researcher_id) as govcopp_author_count
FROM publications p
LEFT JOIN researcher_publications rp ON p.id = rp.publication_id
GROUP BY p.id
ORDER BY p.publication_year DESC, p.created_at DESC;

-- ==========================================
-- COMMENTS
-- ==========================================

COMMENT ON TABLE researchers IS 'GOVCOPP research center members';
COMMENT ON TABLE publications IS 'Academic publications from Scopus and other sources';
COMMENT ON TABLE researcher_publications IS 'Links researchers to their publications';
COMMENT ON TABLE authors IS 'Co-authors who are not GOVCOPP members';
COMMENT ON TABLE scraping_logs IS 'Logs of all scraping operations';
COMMENT ON TABLE api_cache IS 'Cache for external API responses';

-- Grant permissions to application user
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO govcopp_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO govcopp_user;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO govcopp_user;
