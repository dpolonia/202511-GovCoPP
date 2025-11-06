# GOVCOPP Scraper - Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Prerequisites

- Python 3.9+
- PostgreSQL database
- Scopus API key ([Get one here](https://dev.elsevier.com/))

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Start Database

```bash
docker-compose up -d database
```

Wait a few seconds for PostgreSQL to start.

### Step 3: Configure

```bash
cp .env.example .env
```

Edit `.env` and add your Scopus API key:
```bash
SCOPUS_API_KEY=your_actual_api_key_here
```

### Step 4: Run!

```bash
python main.py --full
```

That's it! The scraper will:
1. ✅ Setup the database
2. ✅ Scrape GOVCOPP researchers
3. ✅ Extract their identifiers (ORCID, Scopus, etc.)
4. ✅ Fetch publications from Scopus
5. ✅ Store everything in the database

## 📊 View Results

Check database statistics:
```bash
python main.py --stats
```

Or connect to the database:
```bash
# Connect using psql
psql postgresql://govcopp_user:changeme@localhost:5432/govcopp_dev

# Or use Adminer (web interface)
# Open: http://localhost:8081
```

## 🎯 Common Commands

```bash
# Full workflow (everything)
python main.py --full

# Just scrape researchers
python main.py --scrape-researchers

# Just fetch publications
python main.py --fetch-publications

# Fetch for specific researcher
python main.py --fetch-publications --researcher-id 1

# Show configuration
python main.py --config

# Show statistics
python main.py --stats

# Setup/reset database
python main.py --setup-db
```

## 📁 Output

After running, you'll have:

**Database Tables:**
- `researchers` - All GOVCOPP members
- `publications` - All publications
- `researcher_publications` - Links between them
- `authors` - Co-authors
- `scraping_logs` - Operation logs

**Log Files:**
- `logs/govcopp_scraper_YYYY-MM-DD.log`
- `logs/errors_YYYY-MM-DD.log`

## 🔍 Example Queries

Once data is loaded, try these SQL queries:

```sql
-- List all researchers with their Scopus IDs
SELECT full_name, scopus_id, orcid, email
FROM researchers
WHERE scopus_id IS NOT NULL;

-- Top 10 most cited publications
SELECT title, publication_year, journal_name, citation_count
FROM publications
ORDER BY citation_count DESC
LIMIT 10;

-- Researcher publication counts
SELECT r.full_name, COUNT(rp.publication_id) as pub_count
FROM researchers r
LEFT JOIN researcher_publications rp ON r.id = rp.researcher_id
GROUP BY r.id, r.full_name
ORDER BY pub_count DESC;

-- Recent publications (last 5 years)
SELECT p.title, p.publication_year, p.journal_name, r.full_name
FROM publications p
JOIN researcher_publications rp ON p.id = rp.publication_id
JOIN researchers r ON rp.researcher_id = r.id
WHERE p.publication_year >= 2019
ORDER BY p.publication_year DESC, p.citation_count DESC;

-- Researchers without Scopus ID
SELECT full_name, email, profile_url
FROM researchers
WHERE scopus_id IS NULL;
```

## 🎨 Web Interface (Adminer)

The Docker setup includes Adminer for easy database browsing:

1. Open: http://localhost:8081
2. Login with:
   - System: **PostgreSQL**
   - Server: **database**
   - Username: **govcopp_user**
   - Password: **changeme**
   - Database: **govcopp_dev**

## 🐛 Troubleshooting

**"Can't connect to database"**
```bash
# Check if database is running
docker-compose ps

# Restart database
docker-compose restart database

# View database logs
docker-compose logs database
```

**"Scopus API error"**
```bash
# Verify your API key is correct in .env
cat .env | grep SCOPUS_API_KEY

# Check Scopus API status
# Visit: https://dev.elsevier.com/
```

**"No researchers found"**
```bash
# The GOVCOPP website might be temporarily down
# Check manually: https://govcopp.ua.pt/index.php/members

# Try again later or check logs
tail -f logs/govcopp_scraper_*.log
```

**"Rate limit exceeded"**
```bash
# Scopus API has limits. Adjust in .env:
SCOPUS_REQUESTS_PER_SECOND=1  # Slower but safer

# Or wait and try again later
```

## 📚 Next Steps

- Read full documentation: [docs/GOVCOPP_SCRAPER.md](docs/GOVCOPP_SCRAPER.md)
- Explore the database schema: [config/database/schema.sql](config/database/schema.sql)
- Customize scraping: Edit `src/govcopp_scraper/scrapers/govcopp_scraper.py`
- Add AI enhancements: Configure OpenAI/Anthropic API keys in `.env`

## 🆘 Need Help?

- Check logs in `logs/` directory
- Review [docs/GOVCOPP_SCRAPER.md](docs/GOVCOPP_SCRAPER.md)
- Create a GitHub issue
- Contact the development team

## 🎉 Success!

If you see something like this, it worked:

```
====================================================================
 WORKFLOW COMPLETED SUCCESSFULLY
====================================================================

DATABASE STATISTICS
====================================================================
  Total Researchers: 45
  Researchers With Scopus: 38
  Researchers With Orcid: 42
  Total Publications: 1250
  Total Authors: 3500
====================================================================
```

Congratulations! You now have a complete database of GOVCOPP researchers and their publications! 🎊
