import argparse
import logging
import time
import random
import pandas as pd
from datetime import datetime
from bs4 import BeautifulSoup, Tag
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Standard logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class WishlistParser:
    """Handles the extraction of game data from HTML nodes."""

    def parse_game_node(self, game: Tag):
        """
        Extracts details from a single game node.
        Returns 'N/A' for titles if the content hasn't loaded yet.
        """
        anchors = game.select("a")
        # Steam often uses the second anchor tag for the title
        title = anchors[1].get_text(strip=True) if len(anchors) > 1 else "N/A"
        link = anchors[0].get("href") if anchors else "N/A"

        over_data = game.select("div > div > div > div > div > div > div")
        price, discount, reviews, date = "N/A", "N/A", "N/A", "N/A"

        # Ensure we have enough nested divs to extract price and metadata
        if len(over_data) > 6:
            price_raw = over_data[6].get_text(separator="/").split("/")
            if "%" not in price_raw[0]:
                price = price_raw[0]
            elif len(price_raw) >= 3:
                discount = price_raw[0]
                price = price_raw[2]

            reviews = over_data[3].get_text(strip=True) if len(over_data) > 3 else "N/A"
            date = over_data[5].get_text(strip=True) if len(over_data) > 5 else "N/A"

        return {
            "Title": title,
            "Price": price,
            "Discount": discount,
            "Reviews": reviews,
            "Date": date,
            "Link": link,
        }


class SteamScraper:
    """Orchestrates the browser to scroll and collect dynamic wishlist content."""

    def __init__(self, steam_id):
        self.id = steam_id
        self.all_data = []
        self.seen_indices = set()

        self.options = Options()
        self.options.add_argument("--headless")
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--disable-dev-shm-usage")
        self.driver = webdriver.Chrome(options=self.options)
        logger.info(f"Initialized scraper for user: {self.id}")

    def scroll_and_collect(self, parser):
        try:
            url = f"https://store.steampowered.com/wishlist/id/{self.id}"
            self.driver.get(url)
            logger.info(f"Accessing: {url}")
        except Exception as e:
            logger.error(f"Failed to connect to Steam: {e}")
            self.driver.quit()
            return []

        # Wait for the first set of games to appear
        try:
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-index]"))
            )
            logger.info("Page content detected.")
        except Exception:
            logger.error("Timeout: Profile is either private, invalid, or empty.")
            self.driver.quit()
            return []

        while True:
            # Re-parse the page source as it changes during scroll
            soup = BeautifulSoup(self.driver.page_source, "html.parser")
            current_nodes = soup.select("div[data-index]")
            newly_added = False

            for node in current_nodes:
                idx = node.get("data-index")
                if idx not in self.seen_indices:
                    game_data = parser.parse_game_node(node)

                    # If Title is missing, Steam hasn't rendered this card yet.
                    # We skip it now to catch it on the next scroll iteration.
                    if game_data["Title"] == "N/A":
                        continue

                    self.all_data.append(game_data)
                    self.seen_indices.add(idx)
                    newly_added = True
                    logger.info(f"Collected: {game_data['Title']}")

            # Identify the last element to trigger next scroll
            elements = self.driver.find_elements(By.CSS_SELECTOR, "div[data-index]")
            last_card = elements[-1]
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", last_card
            )

            # Smart wait: wait for the last element to change (new content load)
            try:
                # Slight buffer to allow lazy-loading to trigger
                time.sleep(random.uniform(0.5, 1))
                WebDriverWait(self.driver, 3).until(
                    lambda d: d.find_elements(By.CSS_SELECTOR, "div[data-index]")[-1]
                    != last_card
                )
            except Exception:
                logger.info(f"Scan complete. Total games found: {len(self.all_data)}")
                break

        self.driver.quit()
        return self.all_data


class DataSaver:
    """Handles the export of processed data into persistent storage."""

    def save(self, data, steam_id):
        if not data:
            logger.warning("No data available to save.")
            return

        date_str = datetime.now().strftime("%Y-%m-%d")
        file_base = f"steam_wishlist_{steam_id}_{date_str}"

        df = pd.DataFrame(data)
        # Exporting to csv
        df.to_csv(f"{file_base}.csv", index=False, encoding="utf-8")
        logger.info(f"Export successful: {file_base}.csv")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Professional Steam Wishlist Scraper")
    cli.add_argument("--id", help="Steam Username or ID", required=True)
    args = cli.parse_args()

    # Orchestration
    parser_engine = WishlistParser()
    scraper_engine = SteamScraper(args.id)
    raw_results = scraper_engine.scroll_and_collect(parser_engine)

    DataSaver().save(raw_results, args.id)
