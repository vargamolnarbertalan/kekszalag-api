"""
Configuration management module for the Kékszalag API parser.
"""

import json
import logging
from typing import Dict, Any, Optional
from pathlib import Path
from .security import SecurityValidator

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages application configuration with validation and fallback support."""

    DEFAULT_CONFIG = {
        "url1": "https://api.track.hunsail.hu/tabella",
        "url2": "https://vihar.hunsail.hu:444/api/hunsail/getverseny/9786/gpstrack",
        "url3": "https://www.met.hu/idojaras/tavaink/balaton/mert_adatok/main.php",
        "sleep": 10,
        "payload": {"start": 0, "limit": 10000},
    }

    def __init__(self, config_path: str = "config.json"):
        """Initialize the configuration manager.

        Args:
            config_path: Path to the configuration file
        """
        self.config_path = Path(config_path)
        self._last_valid_config = self.DEFAULT_CONFIG.copy()

    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file with fallback to defaults.

        Returns:
            Configuration dictionary
        """
        try:
            if not self.config_path.exists():
                logger.warning(
                    f"Config file {self.config_path} not found, using defaults"
                )
                return self.DEFAULT_CONFIG.copy()

            with open(self.config_path, "r", encoding="utf-8") as f:
                config = json.load(f)

            # Merge with defaults to ensure all required keys exist
            merged_config = self.DEFAULT_CONFIG.copy()
            merged_config.update(config)

            # Validate configuration
            if not self._validate_config(merged_config):
                logger.error("Invalid configuration, using last valid config")
                return self._last_valid_config.copy()

            # Validate security
            if not SecurityValidator.validate_config_security(merged_config):
                logger.error(
                    "Configuration failed security validation, using last valid config"
                )
                return self._last_valid_config.copy()

            self._last_valid_config = merged_config.copy()
            logger.info("Configuration loaded successfully")
            return merged_config

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in config file: {e}")
            return self._last_valid_config.copy()
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return self._last_valid_config.copy()

    def _validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate configuration structure and values.

        Args:
            config: Configuration dictionary to validate

        Returns:
            True if valid, False otherwise
        """
        required_keys = ["url1", "url2", "url3", "sleep", "payload"]

        # Check required keys
        for key in required_keys:
            if key not in config:
                logger.error(f"Missing required config key: {key}")
                return False

        # Validate sleep interval
        if not isinstance(config["sleep"], int) or config["sleep"] < 1:
            logger.error("Sleep interval must be a positive integer")
            return False

        # Validate URLs
        for url_key in ["url1", "url2", "url3"]:
            if not isinstance(config[url_key], str) or not config[url_key].startswith(
                ("http://", "https://")
            ):
                logger.error(f"Invalid URL for {url_key}: {config[url_key]}")
                return False

        # Validate payload
        if not isinstance(config["payload"], dict):
            logger.error("Payload must be a dictionary")
            return False

        return True

    def save_config(self, config: Dict[str, Any]) -> bool:
        """Save configuration to file.

        Args:
            config: Configuration dictionary to save

        Returns:
            True if successful, False otherwise
        """
        try:
            if not self._validate_config(config):
                logger.error("Cannot save invalid configuration")
                return False

            if not SecurityValidator.validate_config_security(config):
                logger.error("Cannot save configuration that fails security validation")
                return False

            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)

            self._last_valid_config = config.copy()
            logger.info("Configuration saved successfully")
            return True

        except Exception as e:
            logger.error(f"Error saving config: {e}")
            return False
