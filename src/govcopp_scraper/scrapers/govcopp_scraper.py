"""
GOVCOPP Website Scraper
=======================

Scrapes researcher information from the GOVCOPP members page.
"""

import re
import time
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from ..utils.config import config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class GOVCOPPScraper:
    """Scraper for GOVCOPP website."""

    def __init__(self):
        """Initialize the scraper."""
        self.base_url = config.GOVCOPP_BASE_URL
        self.members_url = config.GOVCOPP_MEMBERS_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': config.SCRAPER_USER_AGENT
        })

    @retry(
        stop=stop_after_attempt(config.SCRAPER_MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def _fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch a page and return BeautifulSoup object.

        Args:
            url: URL to fetch

        Returns:
            BeautifulSoup object or None if failed
        """
        try:
            logger.info(f"Fetching: {url}")
            response = self.session.get(
                url,
                timeout=config.SCRAPER_TIMEOUT
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'lxml')
            return soup

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            raise

    def scrape_members_list(self) -> List[Dict[str, str]]:
        """
        Scrape the main members page to get list of researchers.

        Returns:
            List of dictionaries containing basic researcher info
        """
        logger.info("Scraping members list...")

        soup = self._fetch_page(self.members_url)
        if not soup:
            logger.error("Failed to fetch members page")
            return []

        members = []

        # Strategy 1: Look for common patterns in member listings
        # Try to find researcher cards, divs, or list items

        # Look for links that might be profile pages
        potential_profile_links = soup.find_all('a', href=True)

        for link in potential_profile_links:
            href = link.get('href', '')
            text = link.get_text(strip=True)

            # Filter for profile links (adjust pattern based on actual site structure)
            if text and href and not href.startswith('#'):
                full_url = urljoin(self.base_url, href)

                # Basic heuristics to identify member links
                # Adjust these based on actual site structure
                if (
                    'member' in href.lower() or
                    'profile' in href.lower() or
                    'people' in href.lower() or
                    '/person/' in href.lower()
                ):
                    members.append({
                        'name': text,
                        'profile_url': full_url,
                        'source': 'member_list'
                    })

        # Strategy 2: Look for structured data (schema.org, JSON-LD, etc.)
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
            # Parse JSON-LD if present
            try:
                import json
                data = json.loads(script.string)
                if isinstance(data, dict) and data.get('@type') == 'Person':
                    members.append({
                        'name': data.get('name'),
                        'profile_url': data.get('url'),
                        'source': 'json_ld'
                    })
            except:
                pass

        # Strategy 3: Look for common HTML structures
        # Check for divs/sections with researcher class names
        researcher_containers = soup.find_all(
            ['div', 'section', 'article'],
            class_=lambda x: x and any(
                term in str(x).lower()
                for term in ['member', 'researcher', 'person', 'profile', 'team']
            )
        )

        for container in researcher_containers:
            name_elem = container.find(['h1', 'h2', 'h3', 'h4', 'strong', 'span'])
            link_elem = container.find('a', href=True)

            if name_elem and link_elem:
                members.append({
                    'name': name_elem.get_text(strip=True),
                    'profile_url': urljoin(self.base_url, link_elem['href']),
                    'source': 'container'
                })

        # Remove duplicates based on profile_url
        unique_members = {m['profile_url']: m for m in members if m.get('profile_url')}
        members = list(unique_members.values())

        logger.info(f"Found {len(members)} members")
        return members

    def scrape_member_profile(self, profile_url: str) -> Dict[str, Optional[str]]:
        """
        Scrape individual member profile page.

        Args:
            profile_url: URL of the member's profile page

        Returns:
            Dictionary containing researcher information
        """
        logger.info(f"Scraping profile: {profile_url}")

        soup = self._fetch_page(profile_url)
        if not soup:
            logger.error(f"Failed to fetch profile: {profile_url}")
            return {}

        # Delay between requests
        time.sleep(config.SCRAPER_DELAY)

        profile_data = {
            'profile_url': profile_url,
            'full_name': None,
            'email': None,
            'ciencia_id': None,
            'orcid': None,
            'scopus_id': None,
            'google_scholar_id': None,
            'researchgate_id': None,
            'affiliation': None,
            'department': None,
            'position': None,
        }

        # Extract name (try multiple strategies)
        name = self._extract_name(soup)
        if name:
            profile_data['full_name'] = name

        # Extract email
        email = self._extract_email(soup)
        if email:
            profile_data['email'] = email

        # Extract academic identifiers
        identifiers = self._extract_identifiers(soup)
        profile_data.update(identifiers)

        # Extract additional information
        profile_data['affiliation'] = self._extract_text_by_label(soup, ['affiliation', 'institution'])
        profile_data['department'] = self._extract_text_by_label(soup, ['department', 'faculty'])
        profile_data['position'] = self._extract_text_by_label(soup, ['position', 'title', 'role'])

        return profile_data

    def _extract_name(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract researcher name from profile page."""
        # Try h1 first
        h1 = soup.find('h1')
        if h1:
            return h1.get_text(strip=True)

        # Try meta tags
        meta_name = soup.find('meta', property='og:title')
        if meta_name:
            return meta_name.get('content')

        # Try title tag
        title = soup.find('title')
        if title:
            text = title.get_text(strip=True)
            # Clean up title (remove site name, etc.)
            return text.split('|')[0].split('-')[0].strip()

        return None

    def _extract_email(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract email address from profile page."""
        # Look for mailto links
        mailto_links = soup.find_all('a', href=lambda x: x and x.startswith('mailto:'))
        if mailto_links:
            email = mailto_links[0]['href'].replace('mailto:', '')
            return email.split('?')[0]  # Remove query parameters

        # Look for email patterns in text
        text = soup.get_text()
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        if emails:
            return emails[0]

        return None

    def _extract_identifiers(self, soup: BeautifulSoup) -> Dict[str, Optional[str]]:
        """
        Extract academic identifiers (ORCID, Scopus, etc.) from profile page.

        Returns:
            Dictionary with identifier fields
        """
        identifiers = {
            'ciencia_id': None,
            'orcid': None,
            'scopus_id': None,
            'google_scholar_id': None,
            'researchgate_id': None,
        }

        # Get all links
        links = soup.find_all('a', href=True)

        for link in links:
            href = link.get('href', '')
            text = link.get_text(strip=True).lower()

            # ORCID
            if 'orcid.org' in href:
                orcid_match = re.search(r'(\d{4}-\d{4}-\d{4}-\d{3}[0-9X])', href)
                if orcid_match:
                    identifiers['orcid'] = orcid_match.group(1)

            # Scopus
            elif 'scopus.com' in href:
                scopus_match = re.search(r'authorId=(\d+)', href)
                if scopus_match:
                    identifiers['scopus_id'] = scopus_match.group(1)

            # Google Scholar
            elif 'scholar.google' in href:
                scholar_match = re.search(r'user=([^&]+)', href)
                if scholar_match:
                    identifiers['google_scholar_id'] = scholar_match.group(1)

            # ResearchGate
            elif 'researchgate.net' in href:
                rg_match = re.search(r'profile/([^/]+)', href)
                if rg_match:
                    identifiers['researchgate_id'] = rg_match.group(1)

            # Ciência ID
            elif 'cienciavitae.pt' in href or 'ciencia-id' in href.lower():
                ciencia_match = re.search(r'([0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4})', href)
                if ciencia_match:
                    identifiers['ciencia_id'] = ciencia_match.group(1)

        # Also check text content for identifiers
        text = soup.get_text()

        # ORCID pattern in text
        if not identifiers['orcid']:
            orcid_match = re.search(r'ORCID[:\s]*(\d{4}-\d{4}-\d{4}-\d{3}[0-9X])', text, re.IGNORECASE)
            if orcid_match:
                identifiers['orcid'] = orcid_match.group(1)

        # Scopus ID in text
        if not identifiers['scopus_id']:
            scopus_match = re.search(r'Scopus[:\s]*ID[:\s]*(\d+)', text, re.IGNORECASE)
            if scopus_match:
                identifiers['scopus_id'] = scopus_match.group(1)

        return identifiers

    def _extract_text_by_label(self, soup: BeautifulSoup, labels: List[str]) -> Optional[str]:
        """Extract text following a label."""
        for label in labels:
            # Look for dt/dd pairs
            dt = soup.find('dt', text=re.compile(label, re.IGNORECASE))
            if dt:
                dd = dt.find_next_sibling('dd')
                if dd:
                    return dd.get_text(strip=True)

            # Look for label/span pairs
            label_elem = soup.find(['label', 'strong', 'b'], text=re.compile(label, re.IGNORECASE))
            if label_elem:
                next_elem = label_elem.find_next_sibling()
                if next_elem:
                    return next_elem.get_text(strip=True)

        return None

    def scrape_all_members(self) -> List[Dict]:
        """
        Scrape all members (level 1 and level 2).

        Returns:
            List of complete researcher profiles
        """
        # Level 1: Get list of members
        members_list = self.scrape_members_list()

        # Level 2: Scrape each member's profile
        complete_profiles = []
        for i, member in enumerate(members_list, 1):
            logger.info(f"Processing member {i}/{len(members_list)}: {member.get('name')}")

            try:
                profile_url = member.get('profile_url')
                if profile_url:
                    profile_data = self.scrape_member_profile(profile_url)
                    # Merge with basic info from list
                    profile_data['display_name'] = member.get('name')
                    complete_profiles.append(profile_data)
                else:
                    logger.warning(f"No profile URL for member: {member.get('name')}")

            except Exception as e:
                logger.error(f"Error scraping member profile: {e}")
                continue

        logger.info(f"Completed scraping {len(complete_profiles)} member profiles")
        return complete_profiles
