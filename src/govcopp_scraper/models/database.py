"""
Database Models
===============

SQLAlchemy models for the GOVCOPP research database.
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, Date,
    ForeignKey, ARRAY, Index, Numeric, TIMESTAMP, JSON
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid as uuid_lib

Base = declarative_base()


class Researcher(Base):
    """GOVCOPP research center members."""

    __tablename__ = "researchers"

    id = Column(Integer, primary_key=True)
    uuid = Column(UUID(as_uuid=True), default=uuid_lib.uuid4, unique=True, nullable=False)

    # Basic Information
    full_name = Column(String(255), nullable=False)
    display_name = Column(String(255))
    profile_url = Column(Text)

    # Academic Identifiers
    ciencia_id = Column(String(50), unique=True)
    orcid = Column(String(19), unique=True)
    scopus_id = Column(String(50), unique=True)
    google_scholar_id = Column(String(50))
    researchgate_id = Column(String(100))

    # Contact
    email = Column(String(255))

    # Metadata
    affiliation = Column(Text)
    department = Column(Text)
    position = Column(String(100))
    research_interests = Column(ARRAY(Text))

    # Scraping Metadata
    last_scraped_at = Column(DateTime)
    scrape_status = Column(String(50), default='pending')
    scrape_error = Column(Text)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    publications = relationship(
        "Publication",
        secondary="researcher_publications",
        back_populates="researchers"
    )

    def __repr__(self):
        return f"<Researcher(id={self.id}, name='{self.full_name}', scopus_id='{self.scopus_id}')>"

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "uuid": str(self.uuid),
            "full_name": self.full_name,
            "display_name": self.display_name,
            "profile_url": self.profile_url,
            "ciencia_id": self.ciencia_id,
            "orcid": self.orcid,
            "scopus_id": self.scopus_id,
            "google_scholar_id": self.google_scholar_id,
            "researchgate_id": self.researchgate_id,
            "email": self.email,
            "affiliation": self.affiliation,
            "department": self.department,
            "position": self.position,
            "research_interests": self.research_interests,
            "last_scraped_at": self.last_scraped_at.isoformat() if self.last_scraped_at else None,
            "scrape_status": self.scrape_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Publication(Base):
    """Academic publications."""

    __tablename__ = "publications"

    id = Column(Integer, primary_key=True)
    uuid = Column(UUID(as_uuid=True), default=uuid_lib.uuid4, unique=True, nullable=False)

    # Identifiers
    doi = Column(String(255), unique=True)
    scopus_eid = Column(String(100), unique=True)
    pubmed_id = Column(String(50))

    # Basic Information
    title = Column(Text, nullable=False)
    abstract = Column(Text)
    publication_year = Column(Integer)
    publication_date = Column(Date)

    # Publication Details
    journal_name = Column(String(500))
    journal_issn = Column(String(20))
    volume = Column(String(50))
    issue = Column(String(50))
    pages = Column(String(50))

    # Type and Status
    publication_type = Column(String(100))
    document_type = Column(String(100))
    publication_stage = Column(String(100))

    # Metrics
    citation_count = Column(Integer, default=0)
    cited_by_count = Column(Integer, default=0)

    # Publisher Information
    publisher = Column(String(255))

    # Subject Areas
    subject_areas = Column(ARRAY(Text))
    keywords = Column(ARRAY(Text))

    # Open Access
    open_access = Column(Boolean, default=False)
    open_access_type = Column(String(50))

    # External Links
    scopus_url = Column(Text)
    publisher_url = Column(Text)
    pdf_url = Column(Text)

    # Raw Data
    raw_data = Column(JSONB)

    # Scraping Metadata
    source = Column(String(50), default='scopus')
    last_updated_at = Column(DateTime)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    researchers = relationship(
        "Researcher",
        secondary="researcher_publications",
        back_populates="publications"
    )
    authors = relationship(
        "Author",
        secondary="publication_authors",
        back_populates="publications"
    )

    def __repr__(self):
        return f"<Publication(id={self.id}, title='{self.title[:50]}...', year={self.publication_year})>"

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "uuid": str(self.uuid),
            "doi": self.doi,
            "scopus_eid": self.scopus_eid,
            "title": self.title,
            "abstract": self.abstract,
            "publication_year": self.publication_year,
            "publication_date": self.publication_date.isoformat() if self.publication_date else None,
            "journal_name": self.journal_name,
            "journal_issn": self.journal_issn,
            "volume": self.volume,
            "issue": self.issue,
            "pages": self.pages,
            "publication_type": self.publication_type,
            "citation_count": self.citation_count,
            "cited_by_count": self.cited_by_count,
            "publisher": self.publisher,
            "subject_areas": self.subject_areas,
            "keywords": self.keywords,
            "open_access": self.open_access,
            "scopus_url": self.scopus_url,
            "source": self.source,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ResearcherPublication(Base):
    """Many-to-many relationship between researchers and publications."""

    __tablename__ = "researcher_publications"

    id = Column(Integer, primary_key=True)
    researcher_id = Column(Integer, ForeignKey('researchers.id', ondelete='CASCADE'), nullable=False)
    publication_id = Column(Integer, ForeignKey('publications.id', ondelete='CASCADE'), nullable=False)

    # Authorship Details
    author_position = Column(Integer)
    is_corresponding_author = Column(Boolean, default=False)
    affiliation_at_publication = Column(Text)

    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_researcher_publications_researcher', 'researcher_id'),
        Index('idx_researcher_publications_publication', 'publication_id'),
    )


class Author(Base):
    """Co-authors who are not GOVCOPP members."""

    __tablename__ = "authors"

    id = Column(Integer, primary_key=True)
    uuid = Column(UUID(as_uuid=True), default=uuid_lib.uuid4, unique=True, nullable=False)

    full_name = Column(String(255), nullable=False)
    scopus_author_id = Column(String(50))
    orcid = Column(String(19))
    affiliation = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    publications = relationship(
        "Publication",
        secondary="publication_authors",
        back_populates="authors"
    )

    def __repr__(self):
        return f"<Author(id={self.id}, name='{self.full_name}')>"


class PublicationAuthor(Base):
    """Many-to-many relationship between publications and authors."""

    __tablename__ = "publication_authors"

    id = Column(Integer, primary_key=True)
    publication_id = Column(Integer, ForeignKey('publications.id', ondelete='CASCADE'), nullable=False)
    author_id = Column(Integer, ForeignKey('authors.id', ondelete='CASCADE'), nullable=False)

    author_position = Column(Integer)
    is_corresponding_author = Column(Boolean, default=False)
    affiliation_at_publication = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)


class ScrapingLog(Base):
    """Logs of all scraping operations."""

    __tablename__ = "scraping_logs"

    id = Column(Integer, primary_key=True)

    scrape_type = Column(String(50), nullable=False)
    target_url = Column(Text)
    target_id = Column(String(100))

    status = Column(String(50), nullable=False)
    records_processed = Column(Integer, default=0)
    records_failed = Column(Integer, default=0)

    error_message = Column(Text)
    error_details = Column(JSONB)

    duration_seconds = Column(Numeric(10, 2))

    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime)

    metadata = Column(JSONB)

    def __repr__(self):
        return f"<ScrapingLog(id={self.id}, type='{self.scrape_type}', status='{self.status}')>"


class APICache(Base):
    """Cache for external API responses."""

    __tablename__ = "api_cache"

    id = Column(Integer, primary_key=True)

    cache_key = Column(String(255), unique=True, nullable=False)
    api_provider = Column(String(50), nullable=False)

    request_url = Column(Text)
    request_params = Column(JSONB)

    response_data = Column(JSONB, nullable=False)
    response_status = Column(Integer)

    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<APICache(provider='{self.api_provider}', key='{self.cache_key}')>"
