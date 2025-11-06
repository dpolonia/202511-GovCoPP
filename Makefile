.PHONY: help install setup dev test lint format clean docker-up docker-down migrate

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "GovCoPP Development Commands"
	@echo "============================"
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Setup

install: ## Install dependencies
	@echo "Installing dependencies..."
	@if [ -f "package.json" ]; then npm install; fi
	@if [ -f "requirements.txt" ]; then pip install -r requirements.txt; fi
	@if [ -f "pom.xml" ]; then mvn install; fi
	@echo "Dependencies installed successfully!"

setup: install ## Initial setup (install dependencies and configure environment)
	@echo "Setting up development environment..."
	@if [ ! -f ".env" ]; then cp .env.example .env; echo "Created .env file"; fi
	@echo "Setup complete! Edit .env file with your configuration."

##@ Development

dev: ## Start development server
	@echo "Starting development server..."
	@if [ -f "package.json" ]; then npm run dev; fi
	@if [ -f "manage.py" ]; then python manage.py runserver; fi

build: ## Build the project
	@echo "Building project..."
	@if [ -f "package.json" ]; then npm run build; fi
	@if [ -f "requirements.txt" ]; then python setup.py build; fi
	@if [ -f "pom.xml" ]; then mvn clean package; fi

##@ Testing

test: ## Run all tests
	@echo "Running tests..."
	@if [ -f "package.json" ]; then npm test; fi
	@if [ -f "pytest.ini" ]; then pytest; fi
	@if [ -f "pom.xml" ]; then mvn test; fi

test-unit: ## Run unit tests only
	@echo "Running unit tests..."
	@if [ -f "package.json" ]; then npm run test:unit; fi
	@if [ -f "pytest.ini" ]; then pytest tests/unit/; fi

test-integration: ## Run integration tests
	@echo "Running integration tests..."
	@if [ -f "package.json" ]; then npm run test:integration; fi
	@if [ -f "pytest.ini" ]; then pytest tests/integration/; fi

test-e2e: ## Run end-to-end tests
	@echo "Running E2E tests..."
	@if [ -f "package.json" ]; then npm run test:e2e; fi

test-coverage: ## Run tests with coverage report
	@echo "Running tests with coverage..."
	@if [ -f "package.json" ]; then npm run test:coverage; fi
	@if [ -f "pytest.ini" ]; then pytest --cov=src tests/; fi

##@ Code Quality

lint: ## Run linter
	@echo "Running linter..."
	@if [ -f "package.json" ]; then npm run lint; fi
	@if [ -f "requirements.txt" ]; then flake8 .; fi
	@if [ -f "pom.xml" ]; then mvn checkstyle:check; fi

format: ## Format code
	@echo "Formatting code..."
	@if [ -f "package.json" ]; then npm run format; fi
	@if [ -f "requirements.txt" ]; then black .; fi

type-check: ## Run type checker
	@echo "Running type checker..."
	@if [ -f "tsconfig.json" ]; then npm run type-check; fi
	@if [ -f "mypy.ini" ]; then mypy .; fi

##@ Docker

docker-up: ## Start Docker services
	@echo "Starting Docker services..."
	docker-compose up -d
	@echo "Services started! Use 'make docker-logs' to view logs."

docker-down: ## Stop Docker services
	@echo "Stopping Docker services..."
	docker-compose down

docker-restart: ## Restart Docker services
	@echo "Restarting Docker services..."
	docker-compose restart

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-ps: ## Show running Docker containers
	docker-compose ps

docker-clean: ## Clean Docker volumes and images
	@echo "Cleaning Docker resources..."
	docker-compose down -v
	docker system prune -f

##@ Database

migrate: ## Run database migrations
	@echo "Running database migrations..."
	@if [ -f "package.json" ]; then npm run migrate; fi
	@if [ -f "manage.py" ]; then python manage.py migrate; fi
	@if [ -f "pom.xml" ]; then mvn flyway:migrate; fi

migrate-create: ## Create a new migration
	@echo "Creating new migration..."
	@if [ -f "package.json" ]; then npm run migrate:create; fi
	@if [ -f "manage.py" ]; then python manage.py makemigrations; fi

migrate-rollback: ## Rollback last migration
	@echo "Rolling back migration..."
	@if [ -f "package.json" ]; then npm run migrate:rollback; fi
	@if [ -f "manage.py" ]; then python manage.py migrate --backwards; fi

db-seed: ## Seed database with test data
	@echo "Seeding database..."
	@if [ -f "package.json" ]; then npm run db:seed; fi
	@if [ -f "manage.py" ]; then python manage.py seed; fi

db-reset: ## Reset database (WARNING: deletes all data)
	@echo "Resetting database..."
	@read -p "Are you sure? This will delete all data. [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v; \
		docker-compose up -d database; \
		sleep 5; \
		make migrate; \
		make db-seed; \
	fi

##@ Cleanup

clean: ## Clean build artifacts and temporary files
	@echo "Cleaning build artifacts..."
	@rm -rf node_modules/ dist/ build/ target/ .pytest_cache/ __pycache__/
	@rm -rf *.egg-info/ .coverage htmlcov/
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "Clean complete!"

clean-logs: ## Clean log files
	@echo "Cleaning log files..."
	@rm -rf logs/*.log
	@echo "Logs cleaned!"

##@ Git

git-status: ## Show git status
	@git status

git-branches: ## Show all branches
	@git branch -a

git-log: ## Show git log
	@git log --oneline --graph --decorate --all -20

##@ Utilities

check-env: ## Check if .env file exists and is configured
	@if [ ! -f ".env" ]; then \
		echo "ERROR: .env file not found!"; \
		echo "Run 'make setup' to create it."; \
		exit 1; \
	fi
	@echo ".env file exists ✓"

version: ## Show current version
	@if [ -f "package.json" ]; then node -p "require('./package.json').version"; fi
	@if [ -f "setup.py" ]; then python setup.py --version; fi
	@if [ -f "pom.xml" ]; then mvn help:evaluate -Dexpression=project.version -q -DforceStdout; fi

deps-update: ## Update dependencies
	@echo "Updating dependencies..."
	@if [ -f "package.json" ]; then npm update; fi
	@if [ -f "requirements.txt" ]; then pip install -U -r requirements.txt; fi
	@if [ -f "pom.xml" ]; then mvn versions:use-latest-versions; fi

security-check: ## Run security vulnerability check
	@echo "Checking for security vulnerabilities..."
	@if [ -f "package.json" ]; then npm audit; fi
	@if [ -f "requirements.txt" ]; then pip-audit; fi
	@if [ -f "pom.xml" ]; then mvn dependency-check:check; fi
