# Backend Application

This directory contains the backend application code.

## Structure

```
backend/
├── api/              # API routes and controllers
├── services/         # Business logic layer
├── models/           # Data models/entities
├── repositories/     # Data access layer
├── middleware/       # Request middleware
├── utils/            # Utility functions
├── config/           # Configuration files
└── types/            # TypeScript types/interfaces
```

## Getting Started

### Install Dependencies

```bash
npm install
# or
pip install -r requirements.txt
```

### Run Development Server

```bash
npm run dev
# or
python main.py
```

### Run Tests

```bash
npm test
# or
pytest
```

## Architecture

The backend follows a layered architecture:

1. **API Layer (Controllers)** - Handle HTTP requests/responses
2. **Service Layer** - Business logic and orchestration
3. **Repository Layer** - Database access and queries
4. **Model Layer** - Data structures and entities

## Environment Variables

Required environment variables (see `.env.example`):

- `DATABASE_URL` - Database connection string
- `REDIS_URL` - Redis connection string
- `JWT_SECRET` - JWT signing secret
- `PORT` - Server port

## API Documentation

See [docs/api.md](../../docs/api.md) for API documentation.

## Testing

- Unit tests: Test individual functions and classes
- Integration tests: Test API endpoints with test database
- E2E tests: Test complete workflows

## Contributing

See [CONTRIBUTING.md](../../CONTRIBUTING.md) for guidelines.
