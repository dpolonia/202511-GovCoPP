"""
Configuration Management
========================

Loads configuration from environment variables.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration."""

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://govcopp_user:changeme@localhost:5432/govcopp_dev"
    )

    # Scopus API
    SCOPUS_API_KEY: str = os.getenv("SCOPUS_API_KEY", "")
    SCOPUS_INST_TOKEN: str = os.getenv("SCOPUS_INST_TOKEN", "")

    # OpenAI API
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Anthropic API
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    # Scraping Configuration
    GOVCOPP_BASE_URL: str = os.getenv("GOVCOPP_BASE_URL", "https://govcopp.ua.pt")
    GOVCOPP_MEMBERS_URL: str = f"{GOVCOPP_BASE_URL}/index.php/members"

    SCRAPER_USER_AGENT: str = os.getenv(
        "SCRAPER_USER_AGENT",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )
    SCRAPER_DELAY: int = int(os.getenv("SCRAPER_DELAY", "2"))
    SCRAPER_MAX_RETRIES: int = int(os.getenv("SCRAPER_MAX_RETRIES", "3"))
    SCRAPER_TIMEOUT: int = int(os.getenv("SCRAPER_TIMEOUT", "30"))

    # Browser Mode
    USE_HEADLESS_BROWSER: bool = os.getenv("USE_HEADLESS_BROWSER", "false").lower() == "true"
    BROWSER_TYPE: str = os.getenv("BROWSER_TYPE", "chromium")

    # Rate Limiting
    SCOPUS_REQUESTS_PER_SECOND: int = int(os.getenv("SCOPUS_REQUESTS_PER_SECOND", "2"))
    MAX_CONCURRENT_REQUESTS: int = int(os.getenv("MAX_CONCURRENT_REQUESTS", "5"))

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration."""
        errors = []

        if not cls.SCOPUS_API_KEY:
            errors.append("SCOPUS_API_KEY is required")

        if not cls.DATABASE_URL:
            errors.append("DATABASE_URL is required")

        if errors:
            print("Configuration errors:")
            for error in errors:
                print(f"  - {error}")
            return False

        return True

    @classmethod
    def print_config(cls):
        """Print current configuration (hiding sensitive values)."""
        print("Configuration:")
        print(f"  DATABASE_URL: {cls._mask_sensitive(cls.DATABASE_URL)}")
        print(f"  SCOPUS_API_KEY: {cls._mask_sensitive(cls.SCOPUS_API_KEY)}")
        print(f"  OPENAI_API_KEY: {cls._mask_sensitive(cls.OPENAI_API_KEY)}")
        print(f"  GOVCOPP_BASE_URL: {cls.GOVCOPP_BASE_URL}")
        print(f"  SCRAPER_DELAY: {cls.SCRAPER_DELAY}s")
        print(f"  SCRAPER_MAX_RETRIES: {cls.SCRAPER_MAX_RETRIES}")
        print(f"  USE_HEADLESS_BROWSER: {cls.USE_HEADLESS_BROWSER}")

    @staticmethod
    def _mask_sensitive(value: str) -> str:
        """Mask sensitive configuration values."""
        if not value or len(value) < 8:
            return "***" if value else "(not set)"
        return f"{value[:4]}...{value[-4:]}"


# Global config instance
config = Config()
