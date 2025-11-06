-- GOVCOPP Database - Example Queries
-- =====================================

-- 1. List all researchers with their identifiers
-- ------------------------------------------------
SELECT
    full_name,
    email,
    scopus_id,
    orcid,
    google_scholar_id,
    ciencia_id,
    affiliation,
    position
FROM researchers
ORDER BY full_name;


-- 2. Researcher publication statistics
-- -------------------------------------
SELECT
    r.full_name,
    COUNT(DISTINCT rp.publication_id) as total_publications,
    SUM(p.citation_count) as total_citations,
    MAX(p.publication_year) as latest_publication,
    MIN(p.publication_year) as earliest_publication
FROM researchers r
LEFT JOIN researcher_publications rp ON r.id = rp.researcher_id
LEFT JOIN publications p ON rp.publication_id = p.id
GROUP BY r.id, r.full_name
ORDER BY total_publications DESC;


-- 3. Top 20 most cited publications
-- -----------------------------------
SELECT
    p.title,
    p.publication_year,
    p.journal_name,
    p.citation_count,
    p.doi,
    STRING_AGG(DISTINCT r.full_name, ', ') as govcopp_authors
FROM publications p
LEFT JOIN researcher_publications rp ON p.id = rp.publication_id
LEFT JOIN researchers r ON rp.researcher_id = r.id
GROUP BY p.id, p.title, p.publication_year, p.journal_name, p.citation_count, p.doi
ORDER BY p.citation_count DESC
LIMIT 20;


-- 4. Publications by year
-- ------------------------
SELECT
    publication_year,
    COUNT(*) as num_publications,
    SUM(citation_count) as total_citations,
    ROUND(AVG(citation_count), 2) as avg_citations
FROM publications
WHERE publication_year IS NOT NULL
GROUP BY publication_year
ORDER BY publication_year DESC;


-- 5. Most productive researchers (last 5 years)
-- ----------------------------------------------
SELECT
    r.full_name,
    r.scopus_id,
    COUNT(DISTINCT p.id) as recent_publications,
    SUM(p.citation_count) as recent_citations
FROM researchers r
JOIN researcher_publications rp ON r.id = rp.researcher_id
JOIN publications p ON rp.publication_id = p.id
WHERE p.publication_year >= EXTRACT(YEAR FROM CURRENT_DATE) - 5
GROUP BY r.id, r.full_name, r.scopus_id
ORDER BY recent_publications DESC
LIMIT 20;


-- 6. Top journals for GOVCOPP publications
-- -----------------------------------------
SELECT
    journal_name,
    COUNT(*) as num_publications,
    SUM(citation_count) as total_citations,
    ROUND(AVG(citation_count), 2) as avg_citations
FROM publications
WHERE journal_name IS NOT NULL
GROUP BY journal_name
ORDER BY num_publications DESC
LIMIT 20;


-- 7. Collaboration network (co-authorship)
-- -----------------------------------------
SELECT
    r1.full_name as researcher_1,
    r2.full_name as researcher_2,
    COUNT(DISTINCT p.id) as shared_publications
FROM researcher_publications rp1
JOIN researcher_publications rp2 ON rp1.publication_id = rp2.publication_id
    AND rp1.researcher_id < rp2.researcher_id
JOIN researchers r1 ON rp1.researcher_id = r1.id
JOIN researchers r2 ON rp2.researcher_id = r2.id
JOIN publications p ON rp1.publication_id = p.id
GROUP BY r1.full_name, r2.full_name
HAVING COUNT(DISTINCT p.id) >= 3
ORDER BY shared_publications DESC;


-- 8. Publications without GOVCOPP authors (external collaborations)
-- -----------------------------------------------------------------
SELECT
    p.title,
    p.publication_year,
    p.journal_name,
    STRING_AGG(a.full_name, ', ') as authors
FROM publications p
LEFT JOIN researcher_publications rp ON p.id = rp.publication_id
JOIN publication_authors pa ON p.id = pa.publication_id
JOIN authors a ON pa.author_id = a.id
WHERE rp.id IS NULL
GROUP BY p.id, p.title, p.publication_year, p.journal_name
ORDER BY p.publication_year DESC
LIMIT 20;


-- 9. Subject area distribution
-- -----------------------------
SELECT
    UNNEST(subject_areas) as subject_area,
    COUNT(*) as num_publications
FROM publications
WHERE subject_areas IS NOT NULL
GROUP BY subject_area
ORDER BY num_publications DESC
LIMIT 20;


-- 10. Open access publications
-- -----------------------------
SELECT
    publication_year,
    COUNT(*) as total_publications,
    SUM(CASE WHEN open_access THEN 1 ELSE 0 END) as open_access_count,
    ROUND(100.0 * SUM(CASE WHEN open_access THEN 1 ELSE 0 END) / COUNT(*), 2) as open_access_percentage
FROM publications
WHERE publication_year >= EXTRACT(YEAR FROM CURRENT_DATE) - 10
GROUP BY publication_year
ORDER BY publication_year DESC;


-- 11. First author publications
-- ------------------------------
SELECT
    r.full_name,
    COUNT(*) as first_author_publications
FROM researchers r
JOIN researcher_publications rp ON r.id = rp.researcher_id
WHERE rp.author_position = 1
GROUP BY r.id, r.full_name
ORDER BY first_author_publications DESC;


-- 12. Researchers without publications (may need Scopus ID)
-- ----------------------------------------------------------
SELECT
    r.full_name,
    r.email,
    r.scopus_id,
    r.orcid,
    r.profile_url
FROM researchers r
LEFT JOIN researcher_publications rp ON r.id = rp.researcher_id
WHERE rp.id IS NULL
ORDER BY r.full_name;


-- 13. Most frequent co-authors (external)
-- ----------------------------------------
SELECT
    a.full_name,
    a.affiliation,
    COUNT(DISTINCT pa.publication_id) as collaboration_count
FROM authors a
JOIN publication_authors pa ON a.id = pa.author_id
JOIN researcher_publications rp ON pa.publication_id = rp.publication_id
GROUP BY a.id, a.full_name, a.affiliation
ORDER BY collaboration_count DESC
LIMIT 20;


-- 14. Publication timeline for specific researcher
-- -------------------------------------------------
-- Replace 1 with actual researcher ID
SELECT
    p.publication_year,
    p.title,
    p.journal_name,
    p.citation_count,
    p.doi
FROM publications p
JOIN researcher_publications rp ON p.id = rp.publication_id
WHERE rp.researcher_id = 1
ORDER BY p.publication_year DESC, p.citation_count DESC;


-- 15. Scraping operation logs
-- ----------------------------
SELECT
    scrape_type,
    status,
    records_processed,
    records_failed,
    duration_seconds,
    started_at,
    completed_at,
    error_message
FROM scraping_logs
ORDER BY started_at DESC
LIMIT 20;


-- 16. Citations per year (h-index approximation)
-- -----------------------------------------------
WITH researcher_citations AS (
    SELECT
        r.id,
        r.full_name,
        p.citation_count
    FROM researchers r
    JOIN researcher_publications rp ON r.id = rp.researcher_id
    JOIN publications p ON rp.publication_id = p.id
    WHERE p.citation_count > 0
),
ranked_citations AS (
    SELECT
        id,
        full_name,
        citation_count,
        ROW_NUMBER() OVER (PARTITION BY id ORDER BY citation_count DESC) as rank
    FROM researcher_citations
)
SELECT
    full_name,
    MAX(CASE WHEN rank <= citation_count THEN rank ELSE 0 END) as h_index_approx,
    SUM(citation_count) as total_citations
FROM ranked_citations
GROUP BY id, full_name
ORDER BY h_index_approx DESC, total_citations DESC;


-- 17. Recent high-impact publications
-- ------------------------------------
SELECT
    p.title,
    p.publication_year,
    p.journal_name,
    p.citation_count,
    STRING_AGG(DISTINCT r.full_name, ', ') as govcopp_authors
FROM publications p
JOIN researcher_publications rp ON p.id = rp.publication_id
JOIN researchers r ON rp.researcher_id = r.id
WHERE p.publication_year >= EXTRACT(YEAR FROM CURRENT_DATE) - 3
    AND p.citation_count >= 10
GROUP BY p.id, p.title, p.publication_year, p.journal_name, p.citation_count
ORDER BY p.citation_count DESC;


-- 18. Data quality check
-- -----------------------
SELECT
    'Total Researchers' as metric,
    COUNT(*)::text as value
FROM researchers
UNION ALL
SELECT
    'Researchers with Scopus ID',
    COUNT(*)::text
FROM researchers WHERE scopus_id IS NOT NULL
UNION ALL
SELECT
    'Researchers with ORCID',
    COUNT(*)::text
FROM researchers WHERE orcid IS NOT NULL
UNION ALL
SELECT
    'Researchers with Email',
    COUNT(*)::text
FROM researchers WHERE email IS NOT NULL
UNION ALL
SELECT
    'Total Publications',
    COUNT(*)::text
FROM publications
UNION ALL
SELECT
    'Publications with DOI',
    COUNT(*)::text
FROM publications WHERE doi IS NOT NULL
UNION ALL
SELECT
    'Publications with Abstract',
    COUNT(*)::text
FROM publications WHERE abstract IS NOT NULL
UNION ALL
SELECT
    'Total Citation Count',
    SUM(citation_count)::text
FROM publications;


-- 19. Export researcher summary (CSV-friendly)
-- ---------------------------------------------
SELECT
    r.full_name as "Name",
    r.email as "Email",
    r.scopus_id as "Scopus ID",
    r.orcid as "ORCID",
    r.position as "Position",
    COUNT(DISTINCT rp.publication_id) as "Publications",
    COALESCE(SUM(p.citation_count), 0) as "Citations",
    MAX(p.publication_year) as "Latest Publication"
FROM researchers r
LEFT JOIN researcher_publications rp ON r.id = rp.researcher_id
LEFT JOIN publications p ON rp.publication_id = p.id
GROUP BY r.id, r.full_name, r.email, r.scopus_id, r.orcid, r.position
ORDER BY "Publications" DESC;


-- 20. API cache statistics
-- -------------------------
SELECT
    api_provider,
    COUNT(*) as cached_responses,
    COUNT(CASE WHEN expires_at > NOW() THEN 1 END) as valid_cache,
    COUNT(CASE WHEN expires_at <= NOW() THEN 1 END) as expired_cache
FROM api_cache
GROUP BY api_provider;
