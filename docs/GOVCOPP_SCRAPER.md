

# GOVCOPP Scraper Documentation

## Overview

The GOVCOPP Scraper is a comprehensive system for:
1. Scraping researcher information from the GOVCOPP website (https://govcopp.ua.pt/index.php/members)
2. Storing researcher data in a PostgreSQL database
3. Retrieving publication data from Scopus API
4. Managing relationships between researchers, publications, and co-authors

## Architecture

### Components

```
┌─────────────────────────────────────────────────────────────┐
│                    GOVCOPP Scraper System                   │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Website    │    │   Scopus     │    │  PostgreSQL  │
│   Scraper    │    │   API Client │    │   Database   │
└──────────────┘    └──────────────┘    └──────────────┘
        │                     │                     │
        └─────────────────────┴─────────────────────┘
                              │
                      ┌───────▼────────┐
                      │  Data Service  │
                      └────────────────┘
                              │
                      ┌───────▼────────┐
                      │   Workflow     │
                      │  Orchestrator  │
                      └────────────────┘
```

### Key Features

- **Two-level scraping**: Parses both the members list page and individual profile pages
- **Multiple identifier support**: Ciencia ID, ORCID, Scopus, Google Scholar, ResearchGate
- **Robust error handling**: Retry logic, rate limiting, and comprehensive logging
- **Caching**: API responses are cached to minimize redundant requests
- **Publication management**: Full publication metadata from Scopus
- **Co-author tracking**: Stores all authors, not just GOVCOPP members

## Installation

### Prerequisites

- Python 3.9 or higher
- PostgreSQL 12 or higher
- Scopus API key (required)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd 202511-GovCoPP
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start PostgreSQL database**
   ```bash
   docker-compose up -d database
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your Scopus API key
   ```

5. **Setup database**
   ```bash
   python main.py --setup-db
   ```

## Configuration

Edit `.env` file with your settings:

```bash
# Database
DATABASE_URL=postgresql://govcopp_user:changeme@localhost:5432/govcopp_dev

# Scopus API (REQUIRED)
SCOPUS_API_KEY=your_scopus_api_key_here

# Optional: OpenAI for AI-enhanced parsing
OPENAI_API_KEY=your_openai_api_key_here

# Scraping Configuration
GOVCOPP_BASE_URL=https://govcopp.ua.pt
SCRAPER_DELAY=2  # Seconds between requests
SCRAPER_MAX_RETRIES=3
SCRAPER_TIMEOUT=30

# Rate Limiting
SCOPUS_REQUESTS_PER_SECOND=2
```

## Usage

### Command Line Interface

```bash
# Show help
python main.py --help

# Show current configuration
python main.py --config

# Setup database
python main.py --setup-db

# Run full workflow (recommended)
python main.py --full

# Show database statistics
python main.py --stats
```

### Individual Steps

#### 1. Scrape Researchers Only

```bash
python main.py --scrape-researchers
```

This will:
- Scrape the GOVCOPP members page
- Extract profile links
- Visit each profile page
- Extract researcher information and identifiers
- Save to database

#### 2. Fetch Publications Only

```bash
# For all researchers
python main.py --fetch-publications

# For specific researcher
python main.py --fetch-publications --researcher-id 1
```

This will:
- Query Scopus API for publications
- Parse publication data
- Store publications and link to researchers
- Track co-authors

## Workflow Details

### Step 1: Scraping Researchers

The scraper uses multiple strategies to extract information:

**Level 1 - Members List**
- Identifies researcher links on the main page
- Extracts names and profile URLs
- Handles various HTML structures

**Level 2 - Individual Profiles**
- Visits each researcher's profile page
- Extracts:
  - Full name
  - Email address
  - Academic identifiers (ORCID, Scopus, etc.)
  - Affiliation and position

**Identifier Extraction**

The scraper looks for identifiers in:
- Direct links to academic profiles
- Text patterns (e.g., "ORCID: 0000-0000-0000-0000")
- Metadata tags

Supported identifiers:
- **Ciencia ID**: Portuguese researcher identifier
- **ORCID**: Open Researcher and Contributor ID
- **Scopus ID**: Elsevier's author identifier
- **Google Scholar**: Google Scholar profile ID
- **ResearchGate**: ResearchGate profile ID

### Step 2: Storing Data

Data is stored in normalized database tables:

**researchers**
- Basic information (name, email)
- All academic identifiers
- Affiliation and position
- Scraping metadata

**publications**
- Publication details (title, abstract, year)
- Journal information
- Citation counts
- DOI and other identifiers

**researcher_publications**
- Links researchers to their publications
- Author position and role

**authors** & **publication_authors**
- Co-authors (non-GOVCOPP members)
- Author order and affiliations

### Step 3: Fetching Publications

For each researcher with a Scopus ID:

1. **Query Scopus API**
   - Search by author ID
   - Retrieve up to 200 publications
   - Sort by publication year (descending)

2. **Parse Publication Data**
   - Extract metadata (title, year, journal, etc.)
   - Parse author list
   - Get citation counts
   - Extract subject areas and keywords

3. **Store Publications**
   - Save or update publication records
   - Link to researcher
   - Store co-author information
   - Cache API responses

## Database Schema

### Key Tables

**researchers**
```sql
- id (primary key)
- full_name
- email
- ciencia_id (unique)
- orcid (unique)
- scopus_id (unique)
- google_scholar_id
- researchgate_id
- affiliation, department, position
- last_scraped_at, scrape_status
```

**publications**
```sql
- id (primary key)
- title, abstract
- doi (unique), scopus_eid (unique)
- publication_year, publication_date
- journal_name, volume, issue, pages
- citation_count
- subject_areas, keywords
- raw_data (JSONB)
```

**researcher_publications** (many-to-many)
```sql
- researcher_id (foreign key)
- publication_id (foreign key)
- author_position
- is_corresponding_author
```

### Views

**researcher_stats**
- Total publications per researcher
- Total citations
- Publication year range

**recent_publications**
- Latest publications
- GOVCOPP author count per publication

## API Integration

### Scopus API

**Endpoints Used:**
- Search API: `/content/search/scopus`
- Abstract Retrieval: `/content/abstract/eid/{eid}`

**Features:**
- Automatic rate limiting (2 requests/second)
- Response caching (7-90 days based on data type)
- Error handling and retries
- Institutional token support

**Data Retrieved:**
- Publication metadata
- Author information
- Citation counts
- Subject areas
- Abstracts
- Open access status

### Future API Integrations

The system is designed to support additional APIs:
- **ORCID API**: Retrieve publications from ORCID
- **OpenAlex**: Free alternative to Scopus
- **Crossref**: DOI metadata
- **PubMed**: Biomedical publications

## Logging

Logs are stored in the `logs/` directory:

**Log Files:**
- `govcopp_scraper_YYYY-MM-DD.log` - All logs
- `errors_YYYY-MM-DD.log` - Errors only

**Log Levels:**
- DEBUG: Detailed information
- INFO: General information
- WARNING: Warning messages
- ERROR: Error messages

**Scraping Logs Table:**
All scraping operations are logged in the database:
- Scrape type and target
- Status (success/failed/partial)
- Records processed/failed
- Duration and error details

## Error Handling

The system includes comprehensive error handling:

**Network Errors:**
- Automatic retries with exponential backoff
- Configurable max retries
- Timeout handling

**API Errors:**
- Rate limit handling (429)
- Not found handling (404)
- Authentication errors
- Response parsing errors

**Database Errors:**
- Transaction rollback
- Connection pooling
- Duplicate handling

## Performance Optimization

**Caching:**
- API responses cached in database
- Configurable expiration times
- Reduces redundant API calls

**Rate Limiting:**
- Respects Scopus API limits
- Configurable request rates
- Sleep and retry mechanism

**Database Optimization:**
- Indexes on frequently queried columns
- Connection pooling
- Batch operations where possible

## Monitoring and Maintenance

### Database Statistics

```bash
python main.py --stats
```

Shows:
- Total researchers
- Researchers with Scopus/ORCID
- Total publications
- Total authors

### Scraping Logs

Query the `scraping_logs` table:
```sql
SELECT * FROM scraping_logs
ORDER BY started_at DESC
LIMIT 10;
```

### Cache Management

Clear expired cache entries:
```sql
DELETE FROM api_cache
WHERE expires_at < NOW();
```

## Troubleshooting

### Website returned 503 error

The GOVCOPP website may be temporarily unavailable. The scraper will:
- Retry automatically
- Log the error
- Continue with other tasks

### Scopus API rate limit exceeded

If you exceed the rate limit:
- Scraper will automatically wait and retry
- Reduce `SCOPUS_REQUESTS_PER_SECOND` in config
- Consider upgrading Scopus API plan

### No researchers found

Check:
- Website structure may have changed
- Adjust HTML parsing selectors in `govcopp_scraper.py`
- Check logs for specific errors

### Publications not being retrieved

Verify:
- Scopus API key is valid
- Researchers have valid Scopus IDs
- API quota not exceeded

## Advanced Usage

### Python API

```python
from govcopp_scraper.workflow import GovCOPPWorkflow
from govcopp_scraper.scrapers.govcopp_scraper import GOVCOPPScraper
from govcopp_scraper.api.scopus_client import ScopusClient
from govcopp_scraper.services.data_service import DataService

# Initialize components
workflow = GovCOPPWorkflow()
scraper = GOVCOPPScraper()
scopus = ScopusClient()
data_service = DataService()

# Scrape specific researcher
profile_data = scraper.scrape_member_profile("https://govcopp.ua.pt/...")

# Get publications from Scopus
pubs = scopus.get_author_publications("scopus_id_here")

# Save to database
researcher = data_service.save_researcher(profile_data)
for pub_raw in pubs:
    pub_data = scopus.parse_publication(pub_raw)
    data_service.save_publication(pub_data, researcher_id=researcher.id)

# Query database
researchers = data_service.get_researchers()
pubs = data_service.get_researcher_publications(researcher.id)
```

### Custom Workflows

Create custom scripts in `scripts/` directory:

```python
# scripts/export_publications.py
from govcopp_scraper.services.data_service import DataService
import pandas as pd

data_service = DataService()
researchers = data_service.get_researchers()

data = []
for researcher in researchers:
    pubs = data_service.get_researcher_publications(researcher.id)
    for pub in pubs:
        data.append({
            'researcher': researcher.full_name,
            'title': pub.title,
            'year': pub.publication_year,
            'journal': pub.journal_name,
            'citations': pub.citation_count
        })

df = pd.DataFrame(data)
df.to_csv('publications_export.csv', index=False)
```

## Security Considerations

**API Keys:**
- Never commit `.env` file
- Store API keys securely
- Use environment variables in production

**Database:**
- Use strong passwords
- Enable SSL for production
- Regular backups
- Access control

**Web Scraping:**
- Respect robots.txt
- Add delays between requests
- Use appropriate User-Agent
- Don't overload servers

## Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines.

## License

[Specify License]

## Support

For issues and questions:
- Check logs in `logs/` directory
- Review database `scraping_logs` table
- Create GitHub issue
- Contact maintainers

## References

- [Scopus API Documentation](https://dev.elsevier.com/)
- [ORCID API](https://orcid.org/organizations/integrators/API)
- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
