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
  

        raw_data = parser.parse_deck_page(html.text)
        print(type(raw_data))
        print_deck_summary(deck_data = raw_data)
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

    metadata = deck_data.get("metadata", {})

    print("\n" + "=" * 60)
    print(f"DECK: {metadata.get('name', 'Unknown')}")
    print("=" * 60)

    print(f"Deck ID:        {metadata.get('deck_id')}")
    print(f"Creator:        {metadata.get('creator')}")
    print(f"Format:         {metadata.get('format')}")
    print(f"Commander:      {metadata.get('commander')}")
    print(f"Color Identity: {metadata.get('color_identity')}")
    print(f"Description:    {metadata.get('description')}")

    print("-" * 60)
    print(f"Card entries:   {deck_data.get('card_entries', 0)}")
    print(f"Total quantity: {deck_data.get('total_cards', 0)}")
    print(f"Categories:     {len(metadata.get('categories', {}))}")

    print("=" * 60)


if __name__ == "__main__":
    main()