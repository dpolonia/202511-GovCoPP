# GovCoPP - Government Co-Processing Platform

## Overview

GovCoPP is a government co-processing platform designed for efficient and secure processing of government services and data.

## 🎯 GOVCOPP Researcher Scraper

This repository now includes a comprehensive **GOVCOPP Researcher Scraper** that:
- 📊 Scrapes researcher data from https://govcopp.ua.pt/index.php/members (up to 2 levels deep)
- 🔍 Extracts academic identifiers: Ciencia ID, ORCID, Scopus, Google Scholar, ResearchGate, Email
- 📚 Retrieves publication data from Scopus API
- 💾 Stores everything in a PostgreSQL database
- 🤖 AI-enhanced parsing capabilities (optional: OpenAI/Anthropic)

### Quick Start for Scraper

```bash
# Install dependencies
pip install -r requirements.txt

# Start database
docker-compose up -d database

# Configure (add your Scopus API key)
cp .env.example .env
# Edit .env: SCOPUS_API_KEY=your_key_here

# Run complete workflow
python main.py --full

# View statistics
python main.py --stats
```

📖 **Full Documentation**: [QUICK_START.md](QUICK_START.md) | [docs/GOVCOPP_SCRAPER.md](docs/GOVCOPP_SCRAPER.md)

## Project Structure

```
202511-GovCoPP/
├── docs/                   # Documentation
│   ├── architecture.md     # System architecture
│   ├── api.md             # API documentation
│   └── development.md     # Development guidelines
├── src/                   # Source code
│   ├── backend/           # Backend services
│   ├── frontend/          # Frontend application
│   └── shared/            # Shared utilities and types
├── tests/                 # Test suites
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   └── e2e/               # End-to-end tests
├── config/                # Configuration files
├── scripts/               # Build and deployment scripts
└── infrastructure/        # Infrastructure as code

```

## Prerequisites

Before setting up the development environment, ensure you have the following installed:

- **Git** (>= 2.30)
- **Docker** (>= 20.10) and Docker Compose (>= 1.29)
- **Node.js** (>= 18.x LTS) - if using JavaScript/TypeScript
- **Python** (>= 3.9) - if using Python
- **Java** (>= 11) - if using Java
- **Make** - for running build scripts

## Development Environment Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd 202511-GovCoPP
```

### 2. Environment Configuration

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` with your local configuration:
- Database credentials
- API keys
- Service endpoints
- Feature flags

### 3. Install Dependencies

#### For Node.js/TypeScript projects:
```bash
npm install
# or
yarn install
```

#### For Python projects:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

#### For Java projects:
```bash
./gradlew build
# or
mvn install
```

### 4. Start Development Services

Using Docker Compose:
```bash
docker-compose up -d
```

This will start:
- Database (PostgreSQL/MySQL)
- Cache (Redis)
- Message Queue (RabbitMQ/Kafka)
- Other required services

### 5. Run Database Migrations

```bash
# Example for various frameworks
npm run migrate
# or
python manage.py migrate
# or
./gradlew flywayMigrate
```

### 6. Start the Development Server

```bash
npm run dev
# or
python manage.py runserver
# or
./gradlew bootRun
```

## Development Workflow

### Running Tests

```bash
# Run all tests
npm test
# or
pytest
# or
./gradlew test

# Run specific test suites
npm run test:unit
npm run test:integration
npm run test:e2e

# Run tests with coverage
npm run test:coverage
```

### Code Quality

```bash
# Linting
npm run lint
# or
flake8 .
# or
./gradlew checkstyleMain

# Code formatting
npm run format
# or
black .
# or
./gradlew spotlessApply

# Type checking (for TypeScript/Python)
npm run type-check
# or
mypy .
```

### Building for Production

```bash
npm run build
# or
python setup.py build
# or
./gradlew build
```

## Docker Development

### Build Docker Images

```bash
docker-compose build
```

### Run Services

```bash
docker-compose up
```

### Stop Services

```bash
docker-compose down
```

### View Logs

```bash
docker-compose logs -f [service-name]
```

## Environment Variables

Key environment variables (see `.env.example` for complete list):

- `NODE_ENV` / `ENVIRONMENT` - Environment (development, staging, production)
- `DATABASE_URL` - Database connection string
- `REDIS_URL` - Redis connection string
- `API_PORT` - API server port
- `LOG_LEVEL` - Logging level (debug, info, warn, error)
- `JWT_SECRET` - Secret key for JWT tokens
- `CORS_ORIGIN` - Allowed CORS origins

## Troubleshooting

### Port Already in Use

If you encounter port conflicts:
```bash
# Find process using the port
lsof -i :PORT_NUMBER
# or on Windows
netstat -ano | findstr :PORT_NUMBER

# Kill the process or change the port in .env
```

### Database Connection Issues

```bash
# Reset database
docker-compose down -v
docker-compose up -d database
npm run migrate
```

### Dependency Issues

```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
# or
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes and commit: `git commit -am 'Add new feature'`
3. Run tests: `npm test`
4. Push to the branch: `git push origin feature/your-feature-name`
5. Create a Pull Request

## Code Review Guidelines

- All code must pass automated tests
- Code coverage should not decrease
- Follow established coding standards
- Include appropriate documentation
- Security considerations must be addressed

## Security

### Reporting Security Issues

Please report security vulnerabilities to [security@example.gov]

### Security Best Practices

- Never commit secrets or credentials
- Use environment variables for sensitive data
- Keep dependencies up to date
- Follow OWASP security guidelines
- Enable security scanning in CI/CD

## Documentation

Detailed documentation is available in the `/docs` directory:

- [Architecture Overview](docs/architecture.md)
- [API Documentation](docs/api.md)
- [Development Guidelines](docs/development.md)

## License

[Specify License]

## Contact

- Project Lead: [Name]
- Email: [contact@example.gov]
- Issue Tracker: [GitHub Issues URL]

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history.
