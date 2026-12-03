#Scrapper to add deck data for certain

import logging
import sys

from config import BASE_URLS, HEADERS

from scraper.request_handler import RequestHandler
from scraper.parser import HTMLParser
from scraper.cleaning import DataProcessor
#from scraper.database_handler import DatabaseHandler

from urllib.parse import urlencode

def build_search_url(base_url, search_term):

    params = {
        "q": search_term
    }

    #example:
    #"decks?name=Krenko&orderBy=-updatedAt&page=1"
    # "https://archidekt.com/search/decks?name=Krenko&orderBy=-updatedAt&page=1"
    return f"{base_url}/search?{urlencode(params)}"

#TODO
#Write Scrapper
#Write Processing
#Write Database sub script
#TO SORTING MAYBEBOARD AND SIDEBOARD


#Fine tuned control over log data.
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

#Currently only looking at one base version of a deck/website.


def main():

    setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("Starting deck web scraper")

    try:
        # 1. Initialize components
        request_handler = RequestHandler(
            headers=HEADERS
        )

        parser = HTMLParser()
        processor = DataProcessor()
        #database = DatabaseHandler()

        # 2. Request website
        logger.info("Requesting website")

        #Start with Archideckt only.
        html = request_handler.get(BASE_URLS["archidekt"])

        # 3. Parse website
        logger.info("Parsing website")

        #print(html)
        #print(html.text)   #raw text
  

        raw_data = parser.parse_deck_page(html.text, debug=True)
        print(type(raw_data))
        print_deck(deck_data = raw_data)
        sys.exit()


        # 4. Process extracted data
        logger.info("Processing data")

        clean_data = processor.clean_data(raw_data)
        print(clean_data)
        print("\n\n\n")
        logger.info("Scraping completed successfully")
        return 1
        sys.exit(0)
        # 5. Store data
        logger.info("Storing data")

        database.insert_data(clean_data)

        

    except Exception:
        logger.exception("Scraping failed")
        raise


def print_deck_summary(deck_data: dict) -> None:
    """Print the main metadata of a parsed deck."""
    print("=" * 60)
    print(f"DECK: {deck_data.get('deck_name', 'Unknown')}")
    print("=" * 60)

    print(f"Deck ID:        {deck_data.get('deck_id')}")
    print(f"Creator:        {deck_data.get('creator')}")
    print(f"Format:         {deck_data.get('format')}")
    print(f"Commander:      {deck_data.get('commander')}")
    print(f"Color Identity: {deck_data.get('colors')}")
    print(f"Description:    {deck_data.get('description')}")

    print("-" * 60)
    print(f"Card entries:   {deck_data.get('card_entries', 0)}")
    print(f"Total quantity: {deck_data.get('total_cards', 0)}")
    print(f"Categories:     {len(deck_data.get('categories', []))}")
    print("=" * 60)
    return 1




def print_deck_cards(deck_data: dict) -> None:
    """Print all cards in a parsed deck."""

    cards = deck_data.get("cards", [])

    print("\n" + "=" * 100)
    print(f"{'QUANTITY':<10} {'CARD NAME':<35} {'CMC':<8} {'TYPE':<20} {'CATEGORIES'}")
    print("-" * 100)

    for card in sorted(cards, key=lambda x: x.get("name", "").lower()):

        quantity = card.get("quantity", 0)
        name = card.get("name", "Unknown")
        cmc = card.get("cmc", "-")
        card_type = card.get("type_category") or ", ".join(card.get("types", []))
        categories = ", ".join(card.get("categories", []))

        print(
            f"{quantity:<10} "
            f"{name:<35} "
            f"{str(cmc):<8} "
            f"{card_type:<20} "
            f"{categories}"
        )

    print("=" * 100)


def print_deck(deck_data: dict) -> None:
    """Print the complete parsed deck."""

    print_deck_summary(deck_data)
    print_deck_cards(deck_data)

if __name__ == "__main__":
    main()