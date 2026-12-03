import json
import logging
import re

from urllib.parse import urljoin

from bs4 import BeautifulSoup


class HTMLParser:
    """
    Parses Archidekt HTML pages and extracts deck information.

    Responsibilities:
    - Parse search result pages.
    - Extract deck IDs and URLs.
    - Extract deck metadata.
    - Extract individual card information.
    - Extract card categories and quantities.

    Used by Deck_scrapper_main.py
    """

    BASE_URL = "https://archidekt.com"

    DECK_ID_PATTERN = re.compile(r"/decks/(\d+)")

    NEXT_DATA_ID = "__NEXT_DATA__"

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    # ---------------------------------------------------------
    # General HTML handling
    # ---------------------------------------------------------

    def parse(self, html: str) -> BeautifulSoup:
        """
        Convert raw HTML into a BeautifulSoup object.
        """

        if not html:
            self.logger.warning("Received empty HTML.")
            return BeautifulSoup("", "html.parser")

        return BeautifulSoup(html, "html.parser")

    def _get_meta_content(
        self,
        soup: BeautifulSoup,
        attribute: str,
        value: str
    ) -> str | None:
        """
        Extract content from a meta tag.
        """

        tag = soup.find("meta", attrs={attribute: value})

        if tag:
            return tag.get("content")

        return None

    def _extract_next_data(self, soup: BeautifulSoup) -> dict:
        """
        Extract and decode Next.js hydration data.

        Archidekt stores its deck information inside
        the __NEXT_DATA__ script element.
        """

        script = soup.find(
            "script",
            id=self.NEXT_DATA_ID,
            type="application/json"
        )

        if not script:
            self.logger.warning("Next.js data not found.")
            return {}

        try:
            return json.loads(script.string or script.get_text())

        except (json.JSONDecodeError, TypeError) as exc:
            self.logger.error(
                "Could not decode Next.js data: %s", exc
            )
            return {}

    def _extract_redux_data(self, next_data: dict) -> dict:
        """
        Navigate to the Archidekt Redux state.
        """

        return (
            next_data
            .get("props", {})
            .get("pageProps", {})
            .get("redux", {})
        )

    # ---------------------------------------------------------
    # Search result parsing
    # ---------------------------------------------------------

    def parse_search_results(self, soup: BeautifulSoup) -> list[dict]:
        """
        Extract deck information from search results.
        """

        decks = []
        seen_ids = set()

        for link in soup.find_all("a", href=True):

            href = link["href"]

            match = self.DECK_ID_PATTERN.search(href)

            if not match:
                continue

            deck_id = match.group(1)

            if deck_id in seen_ids:
                continue

            seen_ids.add(deck_id)

            deck_url = urljoin(self.BASE_URL, href)

            deck_name = link.get_text(" ", strip=True)

            if not deck_name:
                parent = link.find_parent(
                    ["article", "li", "div"]
                )

                if parent:
                    deck_name = parent.get_text(
                        " ", strip=True
                    )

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

    # ---------------------------------------------------------
    # Deck metadata
    # ---------------------------------------------------------

    def _extract_deck_metadata(
        self,
        soup: BeautifulSoup,
        deck: dict
    ) -> dict:
        """
        Extract metadata from the Redux deck object
        and HTML meta tags.
        """

        metadata = {
            "deck_id": deck.get("id"),
            "deck_name": deck.get("name"),
            "creator": deck.get("owner"),
            "creator_id": deck.get("ownerid"),

            "format_id": deck.get("format"),

            "created_at": deck.get("createdAt"),
            "updated_at": deck.get("updatedAt"),

            "description": deck.get("description"),

            "color_labels": deck.get("colorLabels", []),

            "categories": deck.get("categories", {}),

            "deck_tags": deck.get("deckTags", []),

            "view_count": deck.get("viewCount"),

            "featured_image": deck.get("featured"),

            "private": deck.get("private"),
            "unlisted": deck.get("unlisted"),
            "theorycrafted": deck.get("theorycrafted"),

            "edh_bracket": deck.get("edhBracket"),

            "has_primer": deck.get("hasPrimer"),

            "points": deck.get("points"),

            "game": deck.get("game"),

            "parent_folder": deck.get("parentFolder"),

            "deck_url": None,

            "color_identity": [],
            "commander": None,
            "format": None
        }

        # Canonical URL
        canonical = soup.find(
            "link",
            rel="canonical"
        )

        if canonical and canonical.get("href"):
            metadata["deck_url"] = canonical["href"]

        # HTML metadata as fallback/additional information
        metadata["format"] = (
            self._get_meta_content(
                soup, "name", "twitter:data2"
            )
        )

        color_identity = self._get_meta_content(
            soup, "name", "colorIdentity"
        )

        if color_identity:
            metadata["color_identity"] = [
                color.strip()
                for color in color_identity.split(",")
                if color.strip()
            ]

        metadata["commander"] = (
            self._get_meta_content(
                soup, "name", "commanderOne"
            )
        )

        # Extract description from Open Graph if needed
        if not metadata["description"]:
            metadata["description"] = (
                self._get_meta_content(
                    soup, "property", "og:description"
                )
            )

        return metadata

    # ---------------------------------------------------------
    # Card extraction
    # ---------------------------------------------------------

    def _extract_cards(self, deck: dict) -> list[dict]:
        """
        Extract all cards from the Archidekt cardMap.

        Each card contains its own metadata, quantity,
        categories, printing information and prices.
        """

        card_map = deck.get("cardMap", {})

        if not isinstance(card_map, dict):
            self.logger.warning("Invalid cardMap structure.")
            return []

        cards = []

        for card_key, card_data in card_map.items():

            if not isinstance(card_data, dict):
                continue

            # Skip deleted card relations
            if card_data.get("deletedAt"):
                continue

            card = {
                "archidekt_id": card_data.get("id", card_key),

                "deck_relation_id": card_data.get(
                    "deckRelationId"
                ),

                "card_id": card_data.get("cardId"),

                "oracle_card_id": card_data.get(
                    "oracleCardId"
                ),

                "oracle_card_uid": card_data.get(
                    "oracleCardUid"
                ),

                "name": card_data.get("name"),

                "quantity": card_data.get("qty", 1),

                "categories": card_data.get(
                    "categories", []
                ),

                "default_category": card_data.get(
                    "defaultCategory"
                ),

                "modifier": card_data.get("modifier"),

                "cmc": card_data.get("cmc"),

                "casting_cost": card_data.get(
                    "castingCost", []
                ),

                "color_identity": card_data.get(
                    "colorIdentity", []
                ),

                "colors": card_data.get("colors", []),

                "mana_production": card_data.get(
                    "manaProduction", {}
                ),

                "text": card_data.get("text"),

                "flavor": card_data.get("flavor"),

                "types": card_data.get("types", []),

                "super_types": card_data.get(
                    "superTypes", []
                ),

                "sub_types": card_data.get(
                    "subTypes", []
                ),

                "type_category": card_data.get(
                    "typeCategory"
                ),

                "power": card_data.get("power"),

                "toughness": card_data.get("toughness"),

                "loyalty": card_data.get("loyalty"),

                "keywords": card_data.get("keywords", []),

                "set": card_data.get("set"),

                "set_code": card_data.get("setCode"),

                "released_at": card_data.get("releasedAt"),

                "collector_number": card_data.get(
                    "collectorNumber"
                ),

                "rarity": card_data.get("rarity"),

                "layout": card_data.get("layout"),

                "artist": card_data.get("artist"),

                "multiverse_id": card_data.get(
                    "multiverseid"
                ),

                "image_hash": card_data.get(
                    "scryfallImageHash"
                ),

                "image_url": card_data.get("imgurl"),

                "prices": card_data.get("prices", {}),

                "legalities": card_data.get(
                    "legalities", {}
                ),

                "edhrec_rank": card_data.get("edhrecRank"),

                "salt": card_data.get("salt"),

                "game_changer": card_data.get(
                    "gameChanger"
                ),

                "tutor": card_data.get("tutor"),

                "extra_turns": card_data.get("extraTurns"),

                "mass_land_denial": card_data.get(
                    "massLandDenial"
                ),

                "atomic_combos": card_data.get(
                    "atomicCombos", []
                ),

                "potential_combos": card_data.get(
                    "potentialCombos", []
                ),

                "oracle_tags": card_data.get("oTags", []),

                "inherited_tags": card_data.get(
                    "inheritedTags", []
                ),

                "tokens": card_data.get("tokens", []),

                "companion": card_data.get("companion"),

                "owned": card_data.get("owned"),

                "created_at": card_data.get("createdAt"),

                "updated_at": card_data.get("updatedAt")
            }

            cards.append(card)

        self.logger.info(
            "Extracted %d unique card entries.",
            len(cards)
        )

        return cards


    def _sort_deck_sections(self, deck_data):
        """
        Separate parsed deck cards into main deck, sideboard and maybeboard.

        Parameters
        ----------
        cards : list[dict]
            List of parsed card dictionaries. Each dictionary must contain
            a 'categories' field (string or list of strings).
            sorts deck_data into main, side and maybe board INPLACE.
        Returns
        -------
        dict
            Dictionary containing main_deck, sideboard and maybeboard.
        """
        cards = deck_data["cards"]
        deck_sections = {
            "main_deck": [],
            "sideboard": [],
            "maybeboard": []
        }

        for card in cards:

            categories = card.get("categories", [])

            # Support both strings and lists
            if isinstance(categories, str):
                categories = categories.split(",")

            categories = {
                category.strip().lower()
                for category in categories
            }

            # Classify card
            if "maybeboard" in categories:
                deck_sections["maybeboard"].append(card)

            elif "sideboard" in categories:
                deck_sections["sideboard"].append(card)

            else:
                deck_sections["main_deck"].append(card)

        deck_data["cards"] = deck_sections["main_deck"]
        deck_data["sideboard"] = deck_sections["sideboard"]
        deck_data["maybeboard"] =deck_sections["maybeboard"]

        return deck_sections



    # ---------------------------------------------------------
    # Main deck page parser
    # ---------------------------------------------------------

    def parse_deck_page(self, html: str, debug: bool = False) -> dict:
        """
        Extract all available information from an
        individual Archidekt deck page.

        Returns:
            Dictionary containing deck metadata and cards.
        """

        if not html:
            self.logger.warning("Received empty deck HTML.")
            return {}

        soup = self.parse(html)

        if debug:
            DEBUG = open("parser_debug.tmp","w", encoding="utf-8")

        next_data = self._extract_next_data(soup)
        if debug:
            print(next_data, file = DEBUG)
            print("Printed next_data element\n\n---------------------------------------------------------------------------------------\n\n\n", file =DEBUG)
        
        #from Archidekt data
        redux = self._extract_redux_data(next_data)
        if debug:
            print(redux, file = DEBUG)
            print("Printed redux element\n\n---------------------------------------------------------------------------------------\n\n\n", file =DEBUG)
        deck = redux.get("deck", {})
        if debug:
            print(deck, file = DEBUG)
            print("Printed deck element\n\n---------------------------------------------------------------------------------------\n\n\n", file =DEBUG)


        if not deck:
            self.logger.warning(
                "No deck data found in Next.js state."
            )

            return {}

        # Extract metadata
        deck_data = self._extract_deck_metadata(
            soup, deck
        )

        # Extract individual cards
        deck_data["cards"] = self._extract_cards(deck)

        self._sort_deck_sections(deck_data)

        # Calculate total card entries and quantities
        deck_data["card_entries"] = len(
            deck_data["cards"]
        )

        deck_data["total_cards"] = sum(
            card["quantity"]
            for card in deck_data["cards"]
        )

        self.logger.info(
            "Parsed deck '%s' containing %d card entries "
            "and %d total cards.",
            deck_data["deck_name"],
            deck_data["card_entries"],
            deck_data["total_cards"]
        )

        return deck_data





##
#Old HTML Parser to compare results
class HTMLParser_old:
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

    
