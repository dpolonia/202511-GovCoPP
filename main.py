#!/usr/bin/env python3
"""
GOVCOPP Scraper - Main Entry Point
===================================

Command-line interface for running the GOVCOPP scraper workflow.
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from govcopp_scraper.workflow import GovCOPPWorkflow
from govcopp_scraper.utils.logger import logger
from govcopp_scraper.utils.config import config


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="GOVCOPP Scraper - Extract researcher data and publications",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full workflow
  python main.py --full

  # Setup database only
  python main.py --setup-db

  # Scrape researchers only
  python main.py --scrape-researchers

  # Fetch publications for all researchers
  python main.py --fetch-publications

  # Fetch publications for specific researcher
  python main.py --fetch-publications --researcher-id 1

  # Show database statistics
  python main.py --stats
        """
    )

    parser.add_argument(
        '--full',
        action='store_true',
        help='Run full workflow (scrape + save + fetch publications)'
    )

    parser.add_argument(
        '--setup-db',
        action='store_true',
        help='Setup database tables'
    )

    parser.add_argument(
        '--scrape-researchers',
        action='store_true',
        help='Scrape researchers from GOVCOPP website'
    )

    parser.add_argument(
        '--fetch-publications',
        action='store_true',
        help='Fetch publications from Scopus'
    )

    parser.add_argument(
        '--researcher-id',
        type=int,
        help='Specific researcher ID to process'
    )

    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show database statistics'
    )

    parser.add_argument(
        '--config',
        action='store_true',
        help='Show current configuration'
    )

    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()

    # Show configuration if requested
    if args.config:
        config.print_config()
        return

    # Initialize workflow
    workflow = GovCOPPWorkflow()

    # Setup database
    if args.setup_db:
        logger.info("Setting up database...")
        workflow.setup_database()
        logger.info("Database setup complete")
        return

    # Show statistics
    if args.stats:
        workflow.print_statistics()
        return

    # Run full workflow
    if args.full:
        workflow.setup_database()
        workflow.run_full_workflow()
        return

    # Scrape researchers only
    if args.scrape_researchers:
        workflow.setup_database()
        researchers = workflow.scrape_researchers()
        workflow.save_researchers(researchers)
        return

    # Fetch publications
    if args.fetch_publications:
        workflow.fetch_publications(researcher_id=args.researcher_id)
        return

    # No arguments provided
    logger.error("No action specified. Use --help for usage information.")
    sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
