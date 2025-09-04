"""
Security utilities and validation functions.
"""

import re
import logging
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


class SecurityValidator:
    """Security validation utilities."""

    # Allowed URL schemes
    ALLOWED_SCHEMES = {"http", "https"}

    # Allowed domains for API endpoints
    ALLOWED_DOMAINS = {"api.track.hunsail.hu", "vihar.hunsail.hu", "www.met.hu"}

    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL for security.

        Args:
            url: URL to validate

        Returns:
            True if URL is safe, False otherwise
        """
        try:
            parsed = urlparse(url)

            # Check scheme
            if parsed.scheme not in SecurityValidator.ALLOWED_SCHEMES:
                logger.warning(f"Disallowed URL scheme: {parsed.scheme}")
                return False

            # Check domain
            if parsed.netloc not in SecurityValidator.ALLOWED_DOMAINS:
                logger.warning(f"Disallowed domain: {parsed.netloc}")
                return False

            return True

        except Exception as e:
            logger.error(f"URL validation error: {e}")
            return False

    @staticmethod
    def validate_config_security(config: Dict[str, Any]) -> bool:
        """Validate configuration for security issues.

        Args:
            config: Configuration dictionary

        Returns:
            True if configuration is secure, False otherwise
        """
        try:
            # Validate URLs
            url_keys = ["url1", "url2", "url3"]
            for key in url_keys:
                if key in config:
                    if not SecurityValidator.validate_url(config[key]):
                        logger.error(f"Invalid URL in config: {key}")
                        return False

            # Validate sleep interval (prevent DoS)
            sleep = config.get("sleep", 10)
            if not isinstance(sleep, int) or sleep < 1 or sleep > 3600:  # Max 1 hour
                logger.error(f"Invalid sleep interval: {sleep}")
                return False

            # Validate payload structure
            payload = config.get("payload", {})
            if not isinstance(payload, dict):
                logger.error("Payload must be a dictionary")
                return False

            # Check for potentially dangerous payload keys
            dangerous_keys = ["__import__", "eval", "exec", "open", "file"]
            for key in payload.keys():
                if any(dangerous in str(key).lower() for dangerous in dangerous_keys):
                    logger.error(f"Potentially dangerous payload key: {key}")
                    return False

            return True

        except Exception as e:
            logger.error(f"Config security validation error: {e}")
            return False

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename to prevent path traversal.

        Args:
            filename: Filename to sanitize

        Returns:
            Sanitized filename
        """
        # Remove path traversal attempts
        filename = filename.replace("..", "").replace("/", "").replace("\\", "")

        # Remove potentially dangerous characters
        filename = re.sub(r'[<>:"|?*]', "", filename)

        # Limit length
        if len(filename) > 255:
            filename = filename[:255]

        return filename

    @staticmethod
    def validate_json_structure(data: Any, max_depth: int = 10) -> bool:
        """Validate JSON structure to prevent deep nesting attacks.

        Args:
            data: JSON data to validate
            max_depth: Maximum allowed nesting depth

        Returns:
            True if structure is valid, False otherwise
        """

        def check_depth(obj: Any, current_depth: int = 0) -> bool:
            if current_depth > max_depth:
                return False

            if isinstance(obj, dict):
                for value in obj.values():
                    if not check_depth(value, current_depth + 1):
                        return False
            elif isinstance(obj, list):
                for item in obj:
                    if not check_depth(item, current_depth + 1):
                        return False

            return True

        return check_depth(data)


class RateLimiter:
    """Simple rate limiter to prevent abuse."""

    def __init__(self, max_requests: int = 100, time_window: int = 60):
        """Initialize rate limiter.

        Args:
            max_requests: Maximum requests per time window
            time_window: Time window in seconds
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = []

    def is_allowed(self) -> bool:
        """Check if request is allowed.

        Returns:
            True if request is allowed, False otherwise
        """
        import time

        current_time = time.time()

        # Remove old requests outside time window
        self.requests = [
            req_time
            for req_time in self.requests
            if current_time - req_time < self.time_window
        ]

        # Check if under limit
        if len(self.requests) >= self.max_requests:
            return False

        # Add current request
        self.requests.append(current_time)
        return True
