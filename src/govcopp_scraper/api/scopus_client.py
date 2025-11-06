"""
Scopus API Client
=================

Client for retrieving publication data from Scopus API.
"""

import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests
from ratelimit import limits, sleep_and_retry

from ..utils.config import config
from ..utils.logger import get_logger
from ..models.db_manager import DatabaseManager
from ..models.database import APICache

logger = get_logger(__name__)


class ScopusClient:
    """Client for Scopus API."""

    BASE_URL = "https://api.elsevier.com/content"

    def __init__(self, api_key: Optional[str] = None, inst_token: Optional[str] = None):
        """
        Initialize Scopus client.

        Args:
            api_key: Scopus API key
            inst_token: Institutional token (optional)
        """
        self.api_key = api_key or config.SCOPUS_API_KEY
        self.inst_token = inst_token or config.SCOPUS_INST_TOKEN

        if not self.api_key:
            raise ValueError("Scopus API key is required")

        self.headers = {
            'X-ELS-APIKey': self.api_key,
            'Accept': 'application/json'
        }

        if self.inst_token:
            self.headers['X-ELS-Insttoken'] = self.inst_token

        self.session = requests.Session()
        self.session.headers.update(self.headers)

        self.db_manager = DatabaseManager()

        # Rate limiting: 2 requests per second by default
        self.rate_limit = config.SCOPUS_REQUESTS_PER_SECOND

    def _get_from_cache(self, cache_key: str) -> Optional[Dict]:
        """Get response from cache if available and not expired."""
        try:
            with self.db_manager.get_session() as session:
                cache_entry = session.query(APICache).filter_by(cache_key=cache_key).first()

                if cache_entry and cache_entry.expires_at > datetime.utcnow():
                    logger.debug(f"Cache hit for {cache_key}")
                    return cache_entry.response_data
                elif cache_entry:
                    # Expired cache
                    session.delete(cache_entry)
                    logger.debug(f"Cache expired for {cache_key}")

        except Exception as e:
            logger.warning(f"Cache retrieval error: {e}")

        return None

    def _save_to_cache(self, cache_key: str, data: Dict, expires_in_days: int = 30):
        """Save response to cache."""
        try:
            with self.db_manager.get_session() as session:
                cache_entry = APICache(
                    cache_key=cache_key,
                    api_provider='scopus',
                    response_data=data,
                    expires_at=datetime.utcnow() + timedelta(days=expires_in_days)
                )
                session.merge(cache_entry)
                logger.debug(f"Saved to cache: {cache_key}")
        except Exception as e:
            logger.warning(f"Cache save error: {e}")

    @sleep_and_retry
    @limits(calls=2, period=1)  # 2 requests per second
    def _make_request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """
        Make rate-limited request to Scopus API.

        Args:
            url: API endpoint URL
            params: Query parameters

        Returns:
            JSON response or None if failed
        """
        try:
            logger.debug(f"Making request to: {url}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()

            return response.json()

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                logger.warning("Rate limit exceeded, waiting...")
                time.sleep(5)
                raise  # Will be retried by rate limiter
            elif e.response.status_code == 404:
                logger.warning(f"Resource not found: {url}")
                return None
            else:
                logger.error(f"HTTP error: {e}")
                return None
        except Exception as e:
            logger.error(f"Request error: {e}")
            return None

    def get_author_publications(self, scopus_author_id: str, max_results: int = 200) -> List[Dict]:
        """
        Get all publications for an author by Scopus Author ID.

        Args:
            scopus_author_id: Scopus Author ID
            max_results: Maximum number of results to retrieve

        Returns:
            List of publication dictionaries
        """
        cache_key = f"author_pubs_{scopus_author_id}_{max_results}"
        cached_data = self._get_from_cache(cache_key)

        if cached_data:
            return cached_data

        logger.info(f"Fetching publications for Scopus Author ID: {scopus_author_id}")

        url = f"{self.BASE_URL}/search/scopus"
        params = {
            'query': f'AU-ID({scopus_author_id})',
            'count': min(max_results, 25),  # Max 25 per request
            'start': 0,
            'sort': '-pubyear'
        }

        all_publications = []

        while len(all_publications) < max_results:
            data = self._make_request(url, params)

            if not data:
                break

            search_results = data.get('search-results', {})
            entries = search_results.get('entry', [])

            if not entries:
                break

            all_publications.extend(entries)

            # Check if there are more results
            total_results = int(search_results.get('opensearch:totalResults', 0))
            items_per_page = int(search_results.get('opensearch:itemsPerPage', 0))
            start_index = int(search_results.get('opensearch:startIndex', 0))

            if start_index + items_per_page >= total_results:
                break

            # Update start index for next page
            params['start'] = start_index + items_per_page

            logger.info(f"Retrieved {len(all_publications)}/{total_results} publications")

        # Cache the results
        self._save_to_cache(cache_key, all_publications, expires_in_days=7)

        logger.info(f"Total publications retrieved: {len(all_publications)}")
        return all_publications

    def get_abstract(self, scopus_eid: str) -> Optional[str]:
        """
        Get abstract for a publication by EID.

        Args:
            scopus_eid: Scopus EID

        Returns:
            Abstract text or None
        """
        cache_key = f"abstract_{scopus_eid}"
        cached_data = self._get_from_cache(cache_key)

        if cached_data:
            return cached_data.get('abstract')

        logger.debug(f"Fetching abstract for EID: {scopus_eid}")

        url = f"{self.BASE_URL}/abstract/eid/{scopus_eid}"
        data = self._make_request(url)

        if not data:
            return None

        abstract_data = data.get('abstracts-retrieval-response', {})
        coredata = abstract_data.get('coredata', {})
        abstract_text = coredata.get('dc:description')

        # Cache the abstract
        if abstract_text:
            self._save_to_cache(cache_key, {'abstract': abstract_text}, expires_in_days=90)

        return abstract_text

    def parse_publication(self, pub_data: Dict) -> Dict:
        """
        Parse publication data from Scopus API response.

        Args:
            pub_data: Raw publication data from API

        Returns:
            Structured publication dictionary
        """
        publication = {
            'scopus_eid': pub_data.get('eid'),
            'doi': pub_data.get('prism:doi'),
            'title': pub_data.get('dc:title'),
            'publication_year': self._parse_year(pub_data.get('prism:coverDate')),
            'publication_date': self._parse_date(pub_data.get('prism:coverDate')),
            'journal_name': pub_data.get('prism:publicationName'),
            'journal_issn': pub_data.get('prism:issn'),
            'volume': pub_data.get('prism:volume'),
            'issue': pub_data.get('prism:issueIdentifier'),
            'pages': pub_data.get('prism:pageRange'),
            'publication_type': pub_data.get('prism:aggregationType'),
            'document_type': pub_data.get('subtypeDescription'),
            'citation_count': self._parse_int(pub_data.get('citedby-count')),
            'publisher': pub_data.get('prism:publisher'),
            'scopus_url': pub_data.get('link', [{}])[0].get('href') if pub_data.get('link') else None,
            'open_access': self._parse_open_access(pub_data.get('openaccess')),
            'source': 'scopus',
            'raw_data': pub_data
        }

        # Extract authors
        authors_data = pub_data.get('author', [])
        publication['authors'] = self._parse_authors(authors_data)

        # Extract subject areas/keywords
        subject_areas = pub_data.get('subject-area', [])
        if subject_areas:
            publication['subject_areas'] = [area.get('$') for area in subject_areas if area.get('$')]

        return publication

    def _parse_authors(self, authors_data: List[Dict]) -> List[Dict]:
        """Parse authors from publication data."""
        authors = []
        for i, author_data in enumerate(authors_data, 1):
            author = {
                'position': i,
                'name': author_data.get('authname'),
                'scopus_author_id': author_data.get('authid'),
                'affiliation': author_data.get('affilname')
            }
            authors.append(author)
        return authors

    def _parse_year(self, date_str: Optional[str]) -> Optional[int]:
        """Parse year from date string."""
        if not date_str:
            return None
        try:
            return int(date_str.split('-')[0])
        except:
            return None

    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parse date from string."""
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, '%Y-%m-%d').date()
        except:
            return None

    def _parse_int(self, value) -> int:
        """Parse integer value."""
        try:
            return int(value) if value else 0
        except:
            return 0

    def _parse_open_access(self, value) -> bool:
        """Parse open access status."""
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ['true', '1', 'yes']
        return False

    def get_publication_details(self, scopus_eid: str) -> Optional[Dict]:
        """
        Get detailed information about a publication.

        Args:
            scopus_eid: Scopus EID

        Returns:
            Detailed publication dictionary
        """
        cache_key = f"pub_details_{scopus_eid}"
        cached_data = self._get_from_cache(cache_key)

        if cached_data:
            return cached_data

        logger.debug(f"Fetching publication details for EID: {scopus_eid}")

        url = f"{self.BASE_URL}/abstract/eid/{scopus_eid}"
        data = self._make_request(url)

        if not data:
            return None

        abstract_response = data.get('abstracts-retrieval-response', {})
        coredata = abstract_response.get('coredata', {})

        details = {
            'scopus_eid': scopus_eid,
            'doi': coredata.get('prism:doi'),
            'title': coredata.get('dc:title'),
            'abstract': coredata.get('dc:description'),
            'publication_year': self._parse_year(coredata.get('prism:coverDate')),
            'publication_date': self._parse_date(coredata.get('prism:coverDate')),
            'journal_name': coredata.get('prism:publicationName'),
            'journal_issn': coredata.get('prism:issn'),
            'volume': coredata.get('prism:volume'),
            'issue': coredata.get('prism:issueIdentifier'),
            'pages': coredata.get('prism:pageRange'),
            'citation_count': self._parse_int(coredata.get('citedby-count')),
            'publisher': coredata.get('dc:publisher'),
            'raw_data': abstract_response
        }

        # Cache the details
        self._save_to_cache(cache_key, details, expires_in_days=30)

        return details
