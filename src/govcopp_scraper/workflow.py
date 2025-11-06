"""
Workflow Orchestration
======================

Main workflow for scraping researchers and retrieving publications.
"""

from datetime import datetime
from typing import List, Dict, Optional
import sys

from .scrapers.govcopp_scraper import GOVCOPPScraper
from .api.scopus_client import ScopusClient
from .services.data_service import DataService
from .models.db_manager import DatabaseManager
from .utils.config import config
from .utils.logger import get_logger

logger = get_logger(__name__)


class GovCOPPWorkflow:
    """Main workflow orchestrator."""

    def __init__(self):
        """Initialize workflow components."""
        logger.info("Initializing GOVCOPP workflow...")

        # Validate configuration
        if not config.validate():
            logger.error("Configuration validation failed")
            sys.exit(1)

        self.scraper = GOVCOPPScraper()
        self.scopus_client = ScopusClient()
        self.data_service = DataService()
        self.db_manager = DatabaseManager()

        logger.info("Workflow initialized successfully")

    def setup_database(self):
        """Set up database tables."""
        logger.info("Setting up database...")
        self.db_manager.create_tables()
        logger.info("Database setup complete")

    def scrape_researchers(self) -> List[Dict]:
        """
        Step 1: Scrape researchers from GOVCOPP website.

        Returns:
            List of researcher profiles
        """
        logger.info("=" * 60)
        logger.info("STEP 1: Scraping GOVCOPP Researchers")
        logger.info("=" * 60)

        started_at = datetime.utcnow()

        try:
            # Scrape all members (level 1 and level 2)
            researchers = self.scraper.scrape_all_members()

            logger.info(f"Successfully scraped {len(researchers)} researchers")

            # Log the operation
            self.data_service.log_scraping(
                scrape_type='member_scraping',
                status='success',
                target_url=config.GOVCOPP_MEMBERS_URL,
                records_processed=len(researchers),
                started_at=started_at
            )

            return researchers

        except Exception as e:
            logger.error(f"Error scraping researchers: {e}")

            # Log the failure
            self.data_service.log_scraping(
                scrape_type='member_scraping',
                status='failed',
                target_url=config.GOVCOPP_MEMBERS_URL,
                error_message=str(e),
                started_at=started_at
            )

            return []

    def save_researchers(self, researchers: List[Dict]) -> int:
        """
        Step 2: Save researchers to database.

        Args:
            researchers: List of researcher profiles

        Returns:
            Number of researchers saved
        """
        logger.info("=" * 60)
        logger.info("STEP 2: Saving Researchers to Database")
        logger.info("=" * 60)

        saved_count = 0

        for researcher_data in researchers:
            try:
                researcher = self.data_service.save_researcher(researcher_data)
                if researcher:
                    saved_count += 1
            except Exception as e:
                logger.error(f"Error saving researcher {researcher_data.get('full_name')}: {e}")
                continue

        logger.info(f"Saved {saved_count}/{len(researchers)} researchers")
        return saved_count

    def fetch_publications(self, researcher_id: Optional[int] = None) -> Dict:
        """
        Step 3: Fetch publications from Scopus for researchers.

        Args:
            researcher_id: Specific researcher ID, or None for all researchers

        Returns:
            Dictionary with statistics
        """
        logger.info("=" * 60)
        logger.info("STEP 3: Fetching Publications from Scopus")
        logger.info("=" * 60)

        if researcher_id:
            researchers = [self.data_service.get_researcher_by_id(researcher_id)]
        else:
            researchers = self.data_service.get_researchers(with_scopus_id_only=True)

        if not researchers:
            logger.warning("No researchers with Scopus ID found")
            return {'researchers_processed': 0, 'publications_saved': 0}

        logger.info(f"Processing {len(researchers)} researchers with Scopus IDs")

        stats = {
            'researchers_processed': 0,
            'publications_saved': 0,
            'errors': 0
        }

        for i, researcher in enumerate(researchers, 1):
            if not researcher.scopus_id:
                continue

            try:
                logger.info(f"\n[{i}/{len(researchers)}] Processing: {researcher.full_name}")
                logger.info(f"  Scopus ID: {researcher.scopus_id}")

                # Fetch publications from Scopus
                publications = self.scopus_client.get_author_publications(
                    researcher.scopus_id,
                    max_results=200
                )

                logger.info(f"  Found {len(publications)} publications")

                # Save each publication
                pub_saved = 0
                for pub_data_raw in publications:
                    try:
                        # Parse publication data
                        pub_data = self.scopus_client.parse_publication(pub_data_raw)

                        # Save publication and link to researcher
                        publication = self.data_service.save_publication(
                            pub_data,
                            researcher_id=researcher.id
                        )

                        if publication:
                            pub_saved += 1

                    except Exception as e:
                        logger.error(f"  Error saving publication: {e}")
                        stats['errors'] += 1
                        continue

                logger.info(f"  Saved {pub_saved} publications")

                stats['researchers_processed'] += 1
                stats['publications_saved'] += pub_saved

            except Exception as e:
                logger.error(f"  Error processing researcher {researcher.full_name}: {e}")
                stats['errors'] += 1
                continue

        logger.info("\n" + "=" * 60)
        logger.info("Publication Fetching Complete")
        logger.info("=" * 60)
        logger.info(f"Researchers processed: {stats['researchers_processed']}")
        logger.info(f"Publications saved: {stats['publications_saved']}")
        logger.info(f"Errors: {stats['errors']}")

        return stats

    def run_full_workflow(self):
        """Run the complete workflow."""
        logger.info("\n" + "=" * 70)
        logger.info(" GOVCOPP SCRAPER - FULL WORKFLOW")
        logger.info("=" * 70)

        # Print configuration
        config.print_config()

        try:
            # Step 1: Scrape researchers
            researchers = self.scrape_researchers()

            if not researchers:
                logger.error("No researchers found. Exiting.")
                return

            # Step 2: Save researchers to database
            saved_count = self.save_researchers(researchers)

            if saved_count == 0:
                logger.error("No researchers saved. Exiting.")
                return

            # Step 3: Fetch publications from Scopus
            pub_stats = self.fetch_publications()

            # Print final statistics
            self.print_statistics()

            logger.info("\n" + "=" * 70)
            logger.info(" WORKFLOW COMPLETED SUCCESSFULLY")
            logger.info("=" * 70)

        except KeyboardInterrupt:
            logger.warning("\nWorkflow interrupted by user")
            sys.exit(1)

        except Exception as e:
            logger.error(f"Workflow error: {e}", exc_info=True)
            sys.exit(1)

    def print_statistics(self):
        """Print database statistics."""
        logger.info("\n" + "=" * 60)
        logger.info("DATABASE STATISTICS")
        logger.info("=" * 60)

        stats = self.data_service.get_statistics()

        for key, value in stats.items():
            logger.info(f"  {key.replace('_', ' ').title()}: {value}")

        logger.info("=" * 60)


def main():
    """Main entry point."""
    workflow = GovCOPPWorkflow()

    # Setup database if needed
    workflow.setup_database()

    # Run full workflow
    workflow.run_full_workflow()


if __name__ == "__main__":
    main()
