# Development Guidelines

## Overview

This guide provides detailed instructions and best practices for developing GovCoPP.

## Table of Contents

- [Development Environment](#development-environment)
- [Project Structure](#project-structure)
- [Coding Standards](#coding-standards)
- [Testing Strategy](#testing-strategy)
- [Database Management](#database-management)
- [API Development](#api-development)
- [Frontend Development](#frontend-development)
- [Debugging](#debugging)
- [Performance Optimization](#performance-optimization)

## Development Environment

### Required Tools

#### Core Tools
- **Git** (>= 2.30)
  ```bash
  git --version
  ```

- **Docker** (>= 20.10)
  ```bash
  docker --version
  docker-compose --version
  ```

#### Language-Specific Tools

**For Node.js/TypeScript:**
```bash
# Install Node.js via nvm (recommended)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 18
nvm use 18
npm install -g npm@latest
```

**For Python:**
```bash
# Install pyenv (recommended)
curl https://pyenv.run | bash
pyenv install 3.11
pyenv global 3.11
```

**For Java:**
```bash
# Install SDKMAN (recommended)
curl -s "https://get.sdkman.io" | bash
sdk install java 17.0.8-amzn
```

### IDE Setup

#### Visual Studio Code

Recommended extensions:
```json
{
  "recommendations": [
    "dbaeumer.vscode-eslint",
    "esbenp.prettier-vscode",
    "ms-python.python",
    "ms-azuretools.vscode-docker",
    "eamodio.gitlens",
    "usernamehw.errorlens",
    "christian-kohler.path-intellisense",
    "formulahendry.auto-rename-tag",
    "bradlc.vscode-tailwindcss"
  ]
}
```

Save as `.vscode/extensions.json`

#### IntelliJ IDEA / WebStorm

Recommended plugins:
- Docker
- Database Tools and SQL
- GitToolBox
- SonarLint
- Rainbow Brackets

## Project Structure

### Directory Organization

```
src/
├── backend/
│   ├── api/              # API routes and controllers
│   ├── services/         # Business logic
│   ├── models/           # Data models
│   ├── repositories/     # Database access layer
│   ├── middleware/       # Express/Framework middleware
│   ├── utils/            # Utility functions
│   ├── config/           # Configuration
│   └── types/            # TypeScript types/interfaces
├── frontend/
│   ├── components/       # React/Vue components
│   ├── pages/            # Page components
│   ├── services/         # API clients
│   ├── store/            # State management
│   ├── hooks/            # Custom hooks
│   ├── utils/            # Utility functions
│   ├── styles/           # Global styles
│   └── types/            # TypeScript types
└── shared/
    ├── types/            # Shared types
    ├── constants/        # Shared constants
    └── utils/            # Shared utilities
```

### File Naming Conventions

- **Components:** PascalCase (`UserProfile.tsx`)
- **Utilities:** camelCase (`formatDate.ts`)
- **Tests:** Same name with `.test` or `.spec` suffix (`UserProfile.test.tsx`)
- **Types:** PascalCase (`User.ts`, `types.ts`)
- **Constants:** UPPER_SNAKE_CASE file, UPPER_SNAKE_CASE exports (`API_ENDPOINTS.ts`)

## Coding Standards

### General Principles

1. **Write Self-Documenting Code**
   - Use descriptive names
   - Keep functions small and focused
   - Avoid magic numbers

2. **Follow SOLID Principles**
   - Single Responsibility
   - Open/Closed
   - Liskov Substitution
   - Interface Segregation
   - Dependency Inversion

3. **DRY (Don't Repeat Yourself)**
   - Extract common logic
   - Create reusable functions
   - Use inheritance/composition appropriately

### Code Style

#### TypeScript/JavaScript

```typescript
// Use interfaces for object shapes
interface User {
  id: number;
  name: string;
  email: string;
}

// Use type for unions and primitives
type Status = 'active' | 'inactive' | 'pending';

// Use async/await
async function fetchUser(id: number): Promise<User> {
  try {
    const response = await api.get(`/users/${id}`);
    return response.data;
  } catch (error) {
    logger.error('Error fetching user:', error);
    throw new UserNotFoundError(id);
  }
}

// Use optional chaining and nullish coalescing
const userName = user?.profile?.name ?? 'Unknown';

// Use array methods instead of loops
const activeUsers = users.filter(user => user.status === 'active');
const userNames = users.map(user => user.name);
```

#### Python

```python
from typing import Optional, List
from dataclasses import dataclass

@dataclass
class User:
    """User data class."""
    id: int
    name: str
    email: str
    status: str = 'active'

async def fetch_user(user_id: int) -> Optional[User]:
    """
    Fetch a user by ID.

    Args:
        user_id: The user's unique identifier

    Returns:
        User object if found, None otherwise

    Raises:
        DatabaseError: If database connection fails
    """
    try:
        result = await db.query(
            "SELECT * FROM users WHERE id = $1",
            user_id
        )
        return User(**result) if result else None
    except Exception as e:
        logger.error(f"Error fetching user {user_id}: {e}")
        raise DatabaseError(str(e))

# Use list comprehensions
active_users = [user for user in users if user.status == 'active']

# Use f-strings for formatting
message = f"User {user.name} has {user.points} points"
```

### Error Handling

```typescript
// Custom error classes
class AppError extends Error {
  constructor(
    message: string,
    public statusCode: number = 500,
    public isOperational: boolean = true
  ) {
    super(message);
    Object.setPrototypeOf(this, AppError.prototype);
  }
}

class NotFoundError extends AppError {
  constructor(resource: string, id: number | string) {
    super(`${resource} with id ${id} not found`, 404);
  }
}

// Error handling middleware
app.use((err: Error, req: Request, res: Response, next: NextFunction) => {
  if (err instanceof AppError) {
    return res.status(err.statusCode).json({
      status: 'error',
      message: err.message
    });
  }

  logger.error('Unexpected error:', err);
  return res.status(500).json({
    status: 'error',
    message: 'Internal server error'
  });
});
```

## Testing Strategy

### Test Pyramid

```
       /\
      /  \     E2E Tests (few)
     /____\
    /      \   Integration Tests (some)
   /________\
  /          \ Unit Tests (many)
 /____________\
```

### Unit Tests

```typescript
// user.service.test.ts
describe('UserService', () => {
  let userService: UserService;
  let mockRepository: jest.Mocked<UserRepository>;

  beforeEach(() => {
    mockRepository = {
      findById: jest.fn(),
      create: jest.fn(),
      update: jest.fn(),
    } as any;

    userService = new UserService(mockRepository);
  });

  describe('getUser', () => {
    it('should return user when found', async () => {
      const mockUser = { id: 1, name: 'John' };
      mockRepository.findById.mockResolvedValue(mockUser);

      const result = await userService.getUser(1);

      expect(result).toEqual(mockUser);
      expect(mockRepository.findById).toHaveBeenCalledWith(1);
    });

    it('should throw NotFoundError when user does not exist', async () => {
      mockRepository.findById.mockResolvedValue(null);

      await expect(userService.getUser(999))
        .rejects
        .toThrow(NotFoundError);
    });
  });
});
```

### Integration Tests

```typescript
// user.api.test.ts
describe('User API', () => {
  let app: Express;
  let db: Database;

  beforeAll(async () => {
    app = await createTestApp();
    db = await createTestDatabase();
  });

  afterAll(async () => {
    await db.close();
  });

  beforeEach(async () => {
    await db.clear();
  });

  it('should create a new user', async () => {
    const userData = {
      name: 'John Doe',
      email: 'john@example.com'
    };

    const response = await request(app)
      .post('/api/users')
      .send(userData)
      .expect(201);

    expect(response.body).toMatchObject({
      id: expect.any(Number),
      ...userData
    });

    // Verify in database
    const user = await db.users.findOne({ email: userData.email });
    expect(user).toBeDefined();
  });
});
```

### Test Coverage Goals

- **Unit Tests:** > 80% coverage
- **Integration Tests:** Critical paths covered
- **E2E Tests:** Major user flows covered

## Database Management

### Migrations

```typescript
// Example migration (TypeORM)
import { MigrationInterface, QueryRunner, Table } from 'typeorm';

export class CreateUsersTable1234567890 implements MigrationInterface {
  public async up(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.createTable(new Table({
      name: 'users',
      columns: [
        {
          name: 'id',
          type: 'int',
          isPrimary: true,
          isGenerated: true,
          generationStrategy: 'increment'
        },
        {
          name: 'email',
          type: 'varchar',
          isUnique: true
        },
        {
          name: 'created_at',
          type: 'timestamp',
          default: 'now()'
        }
      ]
    }));
  }

  public async down(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.dropTable('users');
  }
}
```

### Query Optimization

```typescript
// Bad: N+1 query problem
const users = await User.find();
for (const user of users) {
  const posts = await Post.find({ userId: user.id }); // N queries
}

// Good: Use joins or eager loading
const users = await User.find({
  relations: ['posts'] // 1 query
});
```

## API Development

### RESTful API Design

```
GET    /api/users           # List users
GET    /api/users/:id       # Get user
POST   /api/users           # Create user
PUT    /api/users/:id       # Update user (full)
PATCH  /api/users/:id       # Update user (partial)
DELETE /api/users/:id       # Delete user
```

### Request Validation

```typescript
import { body, param, validationResult } from 'express-validator';

router.post('/users',
  [
    body('email').isEmail().normalizeEmail(),
    body('name').trim().isLength({ min: 2, max: 100 }),
    body('age').optional().isInt({ min: 0, max: 150 })
  ],
  (req, res) => {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }
    // Process request
  }
);
```

## Debugging

### Logging Best Practices

```typescript
import winston from 'winston';

const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || 'info',
  format: winston.format.json(),
  transports: [
    new winston.transports.File({ filename: 'error.log', level: 'error' }),
    new winston.transports.File({ filename: 'combined.log' })
  ]
});

// Usage
logger.info('User created', { userId: user.id, email: user.email });
logger.error('Failed to process payment', { error: err.message, userId });
```

### Debug Configuration

```json
// .vscode/launch.json
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "node",
      "request": "launch",
      "name": "Debug Server",
      "program": "${workspaceFolder}/src/backend/index.ts",
      "preLaunchTask": "tsc: build",
      "outFiles": ["${workspaceFolder}/dist/**/*.js"],
      "env": {
        "NODE_ENV": "development"
      }
    }
  ]
}
```

## Performance Optimization

### Caching Strategies

```typescript
// Cache with TTL
async function getUser(id: number): Promise<User> {
  const cacheKey = `user:${id}`;

  // Try cache first
  const cached = await redis.get(cacheKey);
  if (cached) {
    return JSON.parse(cached);
  }

  // Fetch from database
  const user = await userRepository.findById(id);

  // Cache for 5 minutes
  await redis.setex(cacheKey, 300, JSON.stringify(user));

  return user;
}
```

### Database Indexing

```sql
-- Add index for frequently queried columns
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_posts_user_id ON posts(user_id);
CREATE INDEX idx_posts_created_at ON posts(created_at DESC);

-- Composite index for common query patterns
CREATE INDEX idx_posts_user_status ON posts(user_id, status);
```

## Additional Resources

- [Architecture Documentation](architecture.md)
- [API Documentation](api.md)
- [Contributing Guidelines](../CONTRIBUTING.md)

## Questions?

If you have questions or need clarification, please:
1. Check the documentation
2. Search existing issues
3. Ask in team discussions
4. Contact the development lead
