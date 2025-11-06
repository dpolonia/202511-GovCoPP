"""Database models and connection management."""

from .database import (
    Base,
    Researcher,
    Publication,
    ResearcherPublication,
    Author,
    PublicationAuthor,
    ScrapingLog,
    APICache
)
from .db_manager import DatabaseManager

__all__ = [
    "Base",
    "Researcher",
    "Publication",
    "ResearcherPublication",
    "Author",
    "PublicationAuthor",
    "ScrapingLog",
    "APICache",
    "DatabaseManager"
]
