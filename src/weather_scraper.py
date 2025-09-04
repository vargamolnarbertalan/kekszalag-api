"""
Weather data scraping module using Playwright.
"""

import json
import logging
from typing import List, Dict, Any, Optional
from playwright.sync_api import sync_playwright, Browser, Page

logger = logging.getLogger(__name__)


class WeatherScraper:
    """Scrapes weather data from met.hu website."""

    def __init__(self, url: str, data_file: str = "weather.json"):
        """Initialize the weather scraper.

        Args:
            url: URL to scrape weather data from
            data_file: File to save weather data to
        """
        self.url = url
        self.data_file = data_file

    def scrape_weather_data(self) -> bool:
        """Scrape weather data from the configured URL.

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Starting weather data scraping from {self.url}")

            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()

                # Set reasonable timeouts
                page.set_default_timeout(30000)

                page.goto(self.url)
                page.wait_for_selector("body > table.tbl-def1", timeout=30000)

                weather_data = self._extract_weather_data(page)
                browser.close()

            if weather_data:
                self._save_weather_data(weather_data)
                logger.info(
                    f"Weather data scraped successfully: {len(weather_data)} records"
                )
                return True
            else:
                logger.error("No weather data extracted")
                return False

        except Exception as e:
            logger.error(f"Error scraping weather data: {e}")
            return False

    def _extract_weather_data(self, page: Page) -> List[Dict[str, str]]:
        """Extract weather data from the page.

        Args:
            page: Playwright page object

        Returns:
            List of weather data dictionaries
        """
        weather_data = []

        try:
            # Extract data for up to 15 locations
            for i in range(15):
                try:
                    # Build selectors for each row
                    row_num = i + 1
                    place_selector = f"body > table.tbl-def1 > tbody > tr:nth-child({row_num}) > th > a"
                    wind_dir_selector = f"body > table.tbl-def1 > tbody > tr:nth-child({row_num}) > td:nth-child(3)"
                    wind_speed_selector = f"body > table.tbl-def1 > tbody > tr:nth-child({row_num}) > td:nth-child(4)"
                    beaufort_selector = f"body > table.tbl-def1 > tbody > tr:nth-child({row_num}) > td:nth-child(5)"
                    avg_wind_dir_selector = f"body > table.tbl-def1 > tbody > tr:nth-child({row_num}) > td:nth-child(7)"
                    avg_wind_speed_selector = f"body > table.tbl-def1 > tbody > tr:nth-child({row_num}) > td:nth-child(8)"
                    avg_beaufort_selector = f"body > table.tbl-def1 > tbody > tr:nth-child({row_num}) > td:nth-child(9)"

                    # Extract elements
                    place_elem = page.query_selector(place_selector)
                    wind_dir_elem = page.query_selector(wind_dir_selector)
                    wind_speed_elem = page.query_selector(wind_speed_selector)
                    beaufort_elem = page.query_selector(beaufort_selector)
                    avg_wind_dir_elem = page.query_selector(avg_wind_dir_selector)
                    avg_wind_speed_elem = page.query_selector(avg_wind_speed_selector)
                    avg_beaufort_elem = page.query_selector(avg_beaufort_selector)

                    # Check if all elements exist
                    if all(
                        [
                            place_elem,
                            wind_dir_elem,
                            wind_speed_elem,
                            beaufort_elem,
                            avg_wind_dir_elem,
                            avg_wind_speed_elem,
                            avg_beaufort_elem,
                        ]
                    ):

                        weather_record = {
                            "place": place_elem.inner_text().strip(),
                            "windDir": wind_dir_elem.inner_text().strip(),
                            "windSpeed": wind_speed_elem.inner_text().strip(),
                            "beaufort": beaufort_elem.inner_text().strip(),
                            "avgWindDir": avg_wind_dir_elem.inner_text().strip(),
                            "avgWindSpeed": avg_wind_speed_elem.inner_text().strip(),
                            "avgBeaufort": avg_beaufort_elem.inner_text().strip(),
                        }

                        weather_data.append(weather_record)
                        logger.debug(
                            f"Extracted weather data for: {weather_record['place']}"
                        )
                    else:
                        logger.warning(
                            f"Missing elements for row {row_num}, stopping extraction"
                        )
                        break

                except Exception as e:
                    logger.warning(f"Error extracting data for row {row_num}: {e}")
                    continue

            return weather_data

        except Exception as e:
            logger.error(f"Error during weather data extraction: {e}")
            return []

    def _save_weather_data(self, weather_data: List[Dict[str, str]]) -> None:
        """Save weather data to JSON file.

        Args:
            weather_data: List of weather data dictionaries
        """
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(weather_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Weather data saved to {self.data_file}")
        except Exception as e:
            logger.error(f"Error saving weather data: {e}")
            raise
