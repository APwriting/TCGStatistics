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
        return soup
        #return self.parse_search_results(soup)

    def parse_search_results(self, soup: BeautifulSoup) -> list[dict]:
        """
        Extract deck information from Archidekt search results.

        Returns:    List of Dictionaries with deck data.
        [
            {
                "deck_id": "...",
                "deck_name": "...",
                "deck_url": "..."
            }
        ]
        """

        decks = []
        seen_ids = set()

        for link in soup.find_all("a", href=True):

            href = link["href"]
            match = self.DECK_ID_PATTERN.search(href)   #Uses the regex defined above

            if not match:
                continue

            deck_id = match.group(1)

            if deck_id in seen_ids:
                continue

            seen_ids.add(deck_id)

            deck_url = urljoin(self.BASE_URL, href)

            deck_name = link.get_text(" ", strip=True)

            # Try to obtain a more descriptive title
            # from the surrounding result container.
            parent = link.find_parent(
                ["article", "li", "div"]
            )

            if parent and not deck_name:
                deck_name = parent.get_text(" ", strip=True)

            decks.append({
                "deck_id": deck_id,
                "deck_name": deck_name or None,
                "deck_url": deck_url
            })

        self.logger.info(
            "Extracted %d decks from search results.",
            len(decks)
        )

        return decks



    def parse_deck_page(self, html: str) -> dict:
        """
        Extract information from an individual deck page.
        Use instead of "parse" for deck links found with parse_search_results.
        
        Args:
        html: Raw HTML response.

        Returns:
        Dictionary containing available deck metadata.
        """

        if not html:
            self.logger.warning("Received empty deck HTML.")
            return {}

        soup = BeautifulSoup(html, "html.parser")

        deck_data = {
            "deck_id": None,
            "deck_name": None,
            "creator": None,
            "format": None,
            "colors": [],
            "created_at": None,
            "updated_at": None,
            "deck_url": None,
            "cards": [] #Most important part
        }

        # Extract deck ID from the canonical URL.
        canonical = soup.find("link", rel="canonical")

        if canonical and canonical.get("href"):
            match = self.DECK_ID_PATTERN.search(
                canonical["href"]
            )

            if match:
                deck_data["deck_id"] = match.group(1)
                deck_data["deck_url"] = canonical["href"]

        # Extract page title.
        if soup.title:
            deck_data["deck_name"] = soup.title.get_text(
                strip=True
            )

        # Extract JSON-LD metadata if available.
        for script in soup.find_all( "script", type="application/ld+json" ):
            try:
                metadata = json.loads(script.string or script.get_text())

                if isinstance(metadata, dict):
                    if metadata.get("name"):
                        deck_data["deck_name"] = metadata["name"]

                    if metadata.get("author"):
                        author = metadata["author"]

                        if isinstance(author, dict):
                            deck_data["creator"] = author.get("name")

            except (json.JSONDecodeError, TypeError):
                self.logger.debug(
                    "Could not parse JSON-LD metadata."
                )

        return deck_data

    
