import logging
import re

from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag


class HTMLParser:
    """
    Parses Archidekt HTML pages and extracts deck information.
    Focus right now on Archidekt

    Responsibilities:
    - Parse search result pages.
    - Extract deck IDs and URLs.
    - Extract metadata from individual deck pages.
    - Extract card information where available.

    Used by Deck_scapper_main.py

    """

    BASE_URL = "https://archidekt.com"
    #BASE_URLS = ("https://archidekt.com","https://moxfield.com")

    DECK_ID_PATTERN = re.compile(r"/decks/(\d+)")   #Use regular expression to find as many

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def parse(self, html: str) -> list[dict]:
        """
        Main entry point for parsing search result HTML.

        Args:
            html: Raw HTML response.

        Returns:
            List of dictionaries containing deck information.
        """

        if not html:
            self.logger.warning("Received empty HTML.")
            return []

        soup = BeautifulSoup(html, "html.parser")

        return self.parse_search_results(soup)

    
