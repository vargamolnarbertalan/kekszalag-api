"""
Main application module for the Kékszalag API parser.
"""

import time
import signal
import sys
from datetime import datetime
from typing import Optional

from .config import ConfigManager
from .weather_scraper import WeatherScraper
from .api_client import APIClient, SailingDataProcessor
from .logger import setup_logging, get_logger

logger = get_logger(__name__)


class KekszalagApp:
    """Main application class for the Kékszalag API parser."""

    def __init__(self, config_path: str = "config.json"):
        """Initialize the application.

        Args:
            config_path: Path to configuration file
        """
        self.config_manager = ConfigManager(config_path)
        self.api_client = APIClient()
        self.data_processor = SailingDataProcessor(self.api_client)
        self.weather_scraper: Optional[WeatherScraper] = None
        self.running = True

        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.running = False

    def run(self):
        """Run the main application loop."""
        logger.info("Starting Kékszalag API Parser")

        try:
            while self.running:
                self._run_iteration()

                if self.running:
                    config = self.config_manager.load_config()
                    sleep_time = config.get("sleep", 10)
                    logger.info(f"Sleeping for {sleep_time} seconds...")

                    # Sleep in smaller intervals to allow for graceful shutdown
                    for _ in range(sleep_time):
                        if not self.running:
                            break
                        time.sleep(1)

        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt, shutting down...")
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}")
        finally:
            logger.info("Application shutdown complete")

    def _run_iteration(self):
        """Run a single iteration of data fetching and processing."""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        logger.info(f"Starting data fetch iteration at {timestamp}")

        # Load configuration
        config = self.config_manager.load_config()

        # Update weather scraper with current config
        self.weather_scraper = WeatherScraper(config["url3"])

        # Fetch weather data
        if self.weather_scraper.scrape_weather_data():
            logger.info(f"{timestamp} - Weather data updated successfully")
        else:
            logger.error(f"{timestamp} - Error updating weather data")

        # Fetch and process sailing data
        try:
            sailing_data = self.data_processor.fetch_and_process_data(config)

            if sailing_data is not None:
                # Save sailing data
                if self.data_processor.save_data(sailing_data):
                    logger.info(f"{timestamp} - Sailing data saved successfully")

                # Generate ticker
                if self.data_processor.generate_ticker(sailing_data):
                    logger.info(f"{timestamp} - Ticker updated successfully")
            else:
                logger.error(f"{timestamp} - Failed to fetch sailing data")

        except Exception as e:
            logger.error(f"{timestamp} - Error processing sailing data: {e}")


def main():
    """Main entry point for the application."""
    # Set up logging
    setup_logging(log_level="INFO", log_file="logs/kekszalag.log")

    # Create and run application
    app = KekszalagApp()
    app.run()


if __name__ == "__main__":
    main()
