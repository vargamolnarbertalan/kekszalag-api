"""
API client module for fetching data from various sailing APIs.
"""

import json
import logging
import time
from typing import Dict, Any, List, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class APIClient:
    """Client for making API requests with retry logic and error handling."""

    def __init__(self, timeout: int = 30, max_retries: int = 3):
        """Initialize the API client.

        Args:
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        self.timeout = timeout
        self.max_retries = max_retries

        # Create session with retry strategy
        self.session = requests.Session()
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        # Set default headers
        self.session.headers.update(
            {"Content-Type": "application/json", "User-Agent": "KekszalagAPI/1.0.0"}
        )

    def post_with_retry(
        self, url: str, payload: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Make a POST request with retry logic.

        Args:
            url: API endpoint URL
            payload: Request payload

        Returns:
            Response JSON data or None if failed
        """
        for attempt in range(self.max_retries + 1):
            try:
                logger.info(f"Making POST request to {url} (attempt {attempt + 1})")
                response = self.session.post(url, json=payload, timeout=self.timeout)

                if response.status_code == 200:
                    logger.info("POST request successful")
                    return response.json()
                else:
                    logger.warning(
                        f"POST request failed with status {response.status_code}: {response.text}"
                    )

            except requests.exceptions.RequestException as e:
                logger.error(f"POST request error (attempt {attempt + 1}): {e}")

            if attempt < self.max_retries:
                wait_time = 2**attempt  # Exponential backoff
                logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)

        logger.error(f"All POST request attempts failed for {url}")
        return None

    def get_with_retry(self, url: str) -> Optional[Dict[str, Any]]:
        """Make a GET request with retry logic.

        Args:
            url: API endpoint URL

        Returns:
            Response JSON data or None if failed
        """
        for attempt in range(self.max_retries + 1):
            try:
                logger.info(f"Making GET request to {url} (attempt {attempt + 1})")
                response = self.session.get(url, timeout=self.timeout)

                if response.status_code == 200:
                    logger.info("GET request successful")
                    return response.json()
                else:
                    logger.warning(
                        f"GET request failed with status {response.status_code}: {response.text}"
                    )

            except requests.exceptions.RequestException as e:
                logger.error(f"GET request error (attempt {attempt + 1}): {e}")

            if attempt < self.max_retries:
                wait_time = 2**attempt  # Exponential backoff
                logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)

        logger.error(f"All GET request attempts failed for {url}")
        return None


class SailingDataProcessor:
    """Processes and combines data from multiple sailing APIs."""

    def __init__(self, api_client: APIClient):
        """Initialize the data processor.

        Args:
            api_client: API client instance
        """
        self.api_client = api_client

    def fetch_and_process_data(
        self, config: Dict[str, Any]
    ) -> Optional[List[Dict[str, Any]]]:
        """Fetch data from APIs and process it.

        Args:
            config: Configuration dictionary containing API URLs and payload

        Returns:
            Processed data list or None if failed
        """
        try:
            # Fetch data from first API
            logger.info("Fetching data from primary API")
            primary_data = self.api_client.post_with_retry(
                config["url1"], config["payload"]
            )

            if not primary_data:
                logger.error("Failed to fetch primary API data")
                return None

            results = primary_data.get("results", [])
            logger.info(f"Fetched {len(results)} records from primary API")

            # Fetch data from second API
            logger.info("Fetching data from secondary API")
            secondary_data = self.api_client.get_with_retry(config["url2"])

            if not secondary_data:
                logger.error("Failed to fetch secondary API data")
                return None

            track_list = secondary_data.get("Nevezesek", [])
            logger.info(f"Fetched {len(track_list)} records from secondary API")

            # Process and join data
            joined_data = self._join_data(results, track_list)
            logger.info(f"Successfully joined {len(joined_data)} records")

            return joined_data

        except Exception as e:
            logger.error(f"Error processing sailing data: {e}")
            return None

    def _join_data(
        self, primary_data: List[Dict[str, Any]], secondary_data: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Join data from primary and secondary APIs.

        Args:
            primary_data: Data from primary API
            secondary_data: Data from secondary API

        Returns:
            Joined data list
        """
        # Create lookup dictionary for secondary data
        track_dict = {}
        for item in secondary_data:
            key = (
                item.get("Vitorlaszam"),
                item.get("HajoNev"),
                item.get("Kormanyos", {}).get("Nev"),
            )
            if all(key):  # Only add if all key components exist
                track_dict[key] = item

        # Join data
        joined_data = []
        for row in primary_data:
            sail_num = row.get("entity_sail_num")
            boat_name = row.get("entity_name")
            skipper_name = row.get("entity_helmsman")

            matching_row = track_dict.get((sail_num, boat_name, skipper_name))
            if matching_row:
                # Combine data, with primary data taking precedence for conflicts
                combined = {**matching_row, **row}
                joined_data.append(combined)
            else:
                # Add primary data even if no match found
                joined_data.append(row)

        return joined_data

    def save_data(
        self, data: List[Dict[str, Any]], filename: str = "kekszalag_data.json"
    ) -> bool:
        """Save processed data to JSON file.

        Args:
            data: Data to save
            filename: Output filename

        Returns:
            True if successful, False otherwise
        """
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"Data saved to {filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving data: {e}")
            return False

    def generate_ticker(
        self, data: List[Dict[str, Any]], filename: str = "ticker.txt"
    ) -> bool:
        """Generate ticker text from race results.

        Args:
            data: Race data
            filename: Output filename

        Returns:
            True if successful, False otherwise
        """
        try:
            # Filter out entries with null finish_time
            finished_entries = [item for item in data if item.get("finish_time")]

            # Sort by absolute rank
            finished_entries.sort(key=lambda x: x.get("absolute_rank", 999))

            # Build ticker line
            ticker_lines = []
            for item in finished_entries:
                rank = item.get("absolute_rank", "?")
                boat_name = item.get("entity_name", "Unknown")
                ticker_lines.append(f"{rank}. hely: {boat_name}")

            ticker_text = ", ".join(ticker_lines)

            with open(filename, "w", encoding="utf-8") as f:
                f.write(ticker_text)

            logger.info(f"Ticker generated with {len(finished_entries)} entries")
            return True

        except Exception as e:
            logger.error(f"Error generating ticker: {e}")
            return False
