# Contributing to GovCoPP

Thank you for your interest in contributing to the Government Co-Processing Platform (GovCoPP). This document provides guidelines and best practices for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Testing Requirements](#testing-requirements)
- [Documentation](#documentation)

## Code of Conduct

By participating in this project, you agree to:

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive criticism
- Prioritize the project's best interests
- Maintain professional communication

## Getting Started

1. **Fork the repository**
   ```bash
   # Click "Fork" on GitHub, then clone your fork
   git clone https://github.com/YOUR_USERNAME/202511-GovCoPP.git
   cd 202511-GovCoPP
   ```

2. **Set up the development environment**
   ```bash
   # Follow the instructions in README.md
   cp .env.example .env
   # Install dependencies
   npm install
   # Start services
   docker-compose up -d
   ```

3. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Workflow

### Branch Naming Convention

- `feature/` - New features (e.g., `feature/user-authentication`)
- `fix/` - Bug fixes (e.g., `fix/login-error`)
- `docs/` - Documentation updates (e.g., `docs/api-guide`)
- `refactor/` - Code refactoring (e.g., `refactor/database-queries`)
- `test/` - Test additions or modifications (e.g., `test/auth-tests`)
- `chore/` - Maintenance tasks (e.g., `chore/update-dependencies`)

### Making Changes

1. **Write clean, maintainable code**
   - Follow the project's coding standards
   - Keep functions small and focused
   - Use meaningful variable and function names
   - Add comments for complex logic

2. **Write tests**
   - Unit tests for new functions
   - Integration tests for API endpoints
   - E2E tests for critical user flows

3. **Update documentation**
   - Update README.md if needed
   - Add/update API documentation
   - Include code comments
   - Update CHANGELOG.md

## Coding Standards

### General Principles

- **DRY (Don't Repeat Yourself)** - Avoid code duplication
- **SOLID Principles** - Follow object-oriented design principles
- **KISS (Keep It Simple, Stupid)** - Favor simplicity
- **YAGNI (You Aren't Gonna Need It)** - Don't add unnecessary features

### Code Style

#### JavaScript/TypeScript

```javascript
// Use descriptive names
const getUserById = async (userId) => {
  // Implementation
};

// Use async/await instead of promises
try {
  const user = await getUserById(123);
} catch (error) {
  logger.error('Error fetching user:', error);
}

// Use const/let, never var
const MAX_RETRIES = 3;
let retryCount = 0;
```

#### Python

```python
# Follow PEP 8
def get_user_by_id(user_id: int) -> User:
    """
    Retrieve a user by their ID.

    Args:
        user_id: The unique identifier for the user

    Returns:
        User object if found

    Raises:
        UserNotFoundError: If user doesn't exist
    """
    # Implementation
```

### Security Best Practices

- Never commit secrets or credentials
- Validate and sanitize all user input
- Use parameterized queries to prevent SQL injection
- Implement proper authentication and authorization
- Keep dependencies up to date
- Follow OWASP security guidelines

## Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `style` - Code style changes (formatting, etc.)
- `refactor` - Code refactoring
- `test` - Adding or updating tests
- `chore` - Maintenance tasks

### Examples

```
feat(auth): add JWT token refresh mechanism

Implement automatic token refresh to improve user experience
and reduce the need for re-authentication.

Closes #123
```

```
fix(api): resolve race condition in user creation

Add transaction locking to prevent duplicate user creation
when multiple requests arrive simultaneously.

Fixes #456
```

## Pull Request Process

### Before Submitting

1. **Ensure all tests pass**
   ```bash
   npm test
   npm run lint
   ```

2. **Update documentation**
   - Add/update relevant docs
   - Update CHANGELOG.md

3. **Rebase on main**
   ```bash
   git fetch origin
   git rebase origin/main
   ```

### Pull Request Template

When creating a PR, include:

- **Description** - What does this PR do?
- **Motivation** - Why is this change needed?
- **Testing** - How was this tested?
- **Screenshots** - If applicable
- **Checklist** - Have you completed all requirements?

### Example PR Description

```markdown
## Description
Adds user authentication using JWT tokens.

## Motivation
Users need a secure way to authenticate and maintain sessions.

## Changes
- Implemented JWT token generation and validation
- Added login and logout endpoints
- Created middleware for protected routes
- Added unit and integration tests

## Testing
- All existing tests pass
- Added 15 new tests covering auth flows
- Manually tested login/logout scenarios

## Checklist
- [x] Tests added/updated
- [x] Documentation updated
- [x] Code follows style guidelines
- [x] No breaking changes
- [x] CHANGELOG.md updated
```

### Review Process

- PRs require at least one approval
- Address all review comments
- Keep PRs focused and reasonably sized
- Be responsive to feedback
- CI/CD checks must pass

## Testing Requirements

### Unit Tests

- Test individual functions and methods
- Mock external dependencies
- Aim for >80% code coverage

```javascript
describe('getUserById', () => {
  it('should return user when found', async () => {
    const user = await getUserById(1);
    expect(user).toBeDefined();
    expect(user.id).toBe(1);
  });

  it('should throw error when user not found', async () => {
    await expect(getUserById(999)).rejects.toThrow('User not found');
  });
});
```

### Integration Tests

- Test API endpoints
- Use test database
- Verify request/response format

### E2E Tests

- Test complete user workflows
- Use test environment
- Verify UI interactions (if applicable)

## Documentation

### Code Documentation

- Add JSDoc/docstrings for public functions
- Explain complex algorithms
- Document API contracts

### API Documentation

- Use OpenAPI/Swagger specifications
- Include request/response examples
- Document error codes

### Architecture Documentation

- Update architecture diagrams when needed
- Document design decisions
- Explain integration points

## Questions?

If you have questions:

1. Check existing documentation
2. Search existing issues
3. Ask in discussions
4. Contact the maintainers

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

Thank you for contributing to GovCoPP!
