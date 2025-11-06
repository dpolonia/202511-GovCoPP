"""
Data Service
============

Handles storage and retrieval of data from database.
"""

from typing import List, Dict, Optional
from datetime import datetime

from ..models import (
    DatabaseManager,
    Researcher,
    Publication,
    ResearcherPublication,
    Author,
    PublicationAuthor,
    ScrapingLog
)
from ..utils.logger import get_logger

logger = get_logger(__name__)


class DataService:
    """Service for managing data storage and retrieval."""

    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        """
        Initialize data service.

        Args:
            db_manager: Database manager instance
        """
        self.db_manager = db_manager or DatabaseManager()

    def save_researcher(self, researcher_data: Dict) -> Optional[Researcher]:
        """
        Save or update researcher in database.

        Args:
            researcher_data: Dictionary containing researcher information

        Returns:
            Researcher object or None if failed
        """
        try:
            with self.db_manager.get_session() as session:
                # Try to find existing researcher by unique identifiers
                researcher = None

                if researcher_data.get('scopus_id'):
                    researcher = session.query(Researcher).filter_by(
                        scopus_id=researcher_data['scopus_id']
                    ).first()

                if not researcher and researcher_data.get('orcid'):
                    researcher = session.query(Researcher).filter_by(
                        orcid=researcher_data['orcid']
                    ).first()

                if not researcher and researcher_data.get('email'):
                    researcher = session.query(Researcher).filter_by(
                        email=researcher_data['email']
                    ).first()

                if researcher:
                    # Update existing researcher
                    logger.info(f"Updating researcher: {researcher_data.get('full_name')}")
                    for key, value in researcher_data.items():
                        if value is not None and hasattr(researcher, key):
                            setattr(researcher, key, value)
                    researcher.last_scraped_at = datetime.utcnow()
                    researcher.scrape_status = 'success'
                else:
                    # Create new researcher
                    logger.info(f"Creating new researcher: {researcher_data.get('full_name')}")
                    researcher = Researcher(**researcher_data)
                    researcher.last_scraped_at = datetime.utcnow()
                    researcher.scrape_status = 'success'
                    session.add(researcher)

                session.flush()
                researcher_id = researcher.id

                logger.info(f"Saved researcher: {researcher.full_name} (ID: {researcher_id})")
                return researcher

        except Exception as e:
            logger.error(f"Error saving researcher: {e}")
            return None

    def save_publication(self, pub_data: Dict, researcher_id: Optional[int] = None) -> Optional[Publication]:
        """
        Save or update publication in database.

        Args:
            pub_data: Dictionary containing publication information
            researcher_id: ID of researcher to link publication to

        Returns:
            Publication object or None if failed
        """
        try:
            with self.db_manager.get_session() as session:
                # Try to find existing publication
                publication = None

                if pub_data.get('scopus_eid'):
                    publication = session.query(Publication).filter_by(
                        scopus_eid=pub_data['scopus_eid']
                    ).first()

                if not publication and pub_data.get('doi'):
                    publication = session.query(Publication).filter_by(
                        doi=pub_data['doi']
                    ).first()

                if publication:
                    # Update existing publication
                    logger.debug(f"Updating publication: {pub_data.get('title', '')[:50]}")
                    for key, value in pub_data.items():
                        if key != 'authors' and value is not None and hasattr(publication, key):
                            setattr(publication, key, value)
                    publication.last_updated_at = datetime.utcnow()
                else:
                    # Create new publication
                    logger.debug(f"Creating new publication: {pub_data.get('title', '')[:50]}")
                    pub_data_clean = {k: v for k, v in pub_data.items() if k != 'authors'}
                    publication = Publication(**pub_data_clean)
                    publication.last_updated_at = datetime.utcnow()
                    session.add(publication)

                session.flush()

                # Link to researcher if provided
                if researcher_id:
                    self._link_researcher_publication(
                        session,
                        researcher_id,
                        publication.id,
                        pub_data.get('authors', [])
                    )

                # Save co-authors
                if pub_data.get('authors'):
                    self._save_publication_authors(session, publication.id, pub_data['authors'])

                logger.debug(f"Saved publication: {publication.title[:50]}...")
                return publication

        except Exception as e:
            logger.error(f"Error saving publication: {e}")
            return None

    def _link_researcher_publication(
        self,
        session,
        researcher_id: int,
        publication_id: int,
        authors_data: List[Dict]
    ):
        """Link researcher to publication."""
        # Check if link already exists
        link = session.query(ResearcherPublication).filter_by(
            researcher_id=researcher_id,
            publication_id=publication_id
        ).first()

        if not link:
            # Find author position for this researcher
            researcher = session.query(Researcher).filter_by(id=researcher_id).first()
            author_position = None

            if researcher and authors_data:
                for author in authors_data:
                    if (author.get('scopus_author_id') == researcher.scopus_id):
                        author_position = author.get('position')
                        break

            link = ResearcherPublication(
                researcher_id=researcher_id,
                publication_id=publication_id,
                author_position=author_position
            )
            session.add(link)

    def _save_publication_authors(self, session, publication_id: int, authors_data: List[Dict]):
        """Save co-authors for a publication."""
        for author_info in authors_data:
            if not author_info.get('name'):
                continue

            # Get or create author
            author, created = self.db_manager.get_or_create(
                session,
                Author,
                defaults={
                    'full_name': author_info['name'],
                    'scopus_author_id': author_info.get('scopus_author_id'),
                    'affiliation': author_info.get('affiliation')
                },
                full_name=author_info['name'],
                scopus_author_id=author_info.get('scopus_author_id')
            )

            # Link author to publication
            link = session.query(PublicationAuthor).filter_by(
                publication_id=publication_id,
                author_id=author.id
            ).first()

            if not link:
                link = PublicationAuthor(
                    publication_id=publication_id,
                    author_id=author.id,
                    author_position=author_info.get('position'),
                    affiliation_at_publication=author_info.get('affiliation')
                )
                session.add(link)

    def log_scraping(
        self,
        scrape_type: str,
        status: str,
        target_url: Optional[str] = None,
        target_id: Optional[str] = None,
        records_processed: int = 0,
        records_failed: int = 0,
        error_message: Optional[str] = None,
        started_at: Optional[datetime] = None,
        metadata: Optional[Dict] = None
    ):
        """
        Log scraping operation.

        Args:
            scrape_type: Type of scraping operation
            status: Status (success, failed, partial)
            target_url: Target URL
            target_id: Target identifier
            records_processed: Number of records processed
            records_failed: Number of records that failed
            error_message: Error message if failed
            started_at: Start time
            metadata: Additional metadata
        """
        try:
            with self.db_manager.get_session() as session:
                started = started_at or datetime.utcnow()
                completed = datetime.utcnow()
                duration = (completed - started).total_seconds()

                log_entry = ScrapingLog(
                    scrape_type=scrape_type,
                    target_url=target_url,
                    target_id=target_id,
                    status=status,
                    records_processed=records_processed,
                    records_failed=records_failed,
                    error_message=error_message,
                    duration_seconds=duration,
                    started_at=started,
                    completed_at=completed,
                    metadata=metadata
                )
                session.add(log_entry)

                logger.info(f"Logged {scrape_type} operation: {status}")

        except Exception as e:
            logger.error(f"Error logging scraping operation: {e}")

    def get_researchers(self, with_scopus_id_only: bool = False) -> List[Researcher]:
        """
        Get all researchers from database.

        Args:
            with_scopus_id_only: Only return researchers with Scopus ID

        Returns:
            List of Researcher objects
        """
        try:
            with self.db_manager.get_session() as session:
                query = session.query(Researcher)

                if with_scopus_id_only:
                    query = query.filter(Researcher.scopus_id.isnot(None))

                researchers = query.all()
                logger.info(f"Retrieved {len(researchers)} researchers from database")
                return researchers

        except Exception as e:
            logger.error(f"Error retrieving researchers: {e}")
            return []

    def get_researcher_by_id(self, researcher_id: int) -> Optional[Researcher]:
        """Get researcher by ID."""
        try:
            with self.db_manager.get_session() as session:
                return session.query(Researcher).filter_by(id=researcher_id).first()
        except Exception as e:
            logger.error(f"Error retrieving researcher: {e}")
            return None

    def get_researcher_publications(self, researcher_id: int) -> List[Publication]:
        """Get all publications for a researcher."""
        try:
            with self.db_manager.get_session() as session:
                researcher = session.query(Researcher).filter_by(id=researcher_id).first()
                if researcher:
                    return researcher.publications
                return []
        except Exception as e:
            logger.error(f"Error retrieving publications: {e}")
            return []

    def get_statistics(self) -> Dict:
        """Get database statistics."""
        try:
            with self.db_manager.get_session() as session:
                stats = {
                    'total_researchers': session.query(Researcher).count(),
                    'researchers_with_scopus': session.query(Researcher).filter(
                        Researcher.scopus_id.isnot(None)
                    ).count(),
                    'researchers_with_orcid': session.query(Researcher).filter(
                        Researcher.orcid.isnot(None)
                    ).count(),
                    'total_publications': session.query(Publication).count(),
                    'total_authors': session.query(Author).count(),
                }
                return stats
        except Exception as e:
            logger.error(f"Error retrieving statistics: {e}")
            return {}
