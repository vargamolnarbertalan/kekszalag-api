"""
Tests for configuration management.
"""

import pytest
import tempfile
import json
from pathlib import Path
from src.config import ConfigManager


class TestConfigManager:
    """Test cases for ConfigManager."""
    
    def test_default_config(self):
        """Test default configuration loading."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            manager = ConfigManager(str(config_path))
            
            config = manager.load_config()
            
            assert "url1" in config
            assert "url2" in config
            assert "url3" in config
            assert "sleep" in config
            assert "payload" in config
            assert config["sleep"] == 10
    
    def test_load_valid_config(self):
        """Test loading valid configuration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            
            test_config = {
                "url1": "https://api.track.hunsail.hu/tabella",
                "url2": "https://vihar.hunsail.hu:444/api/hunsail/getverseny/9786/gpstrack",
                "url3": "https://www.met.hu/idojaras/tavaink/balaton/mert_adatok/main.php",
                "sleep": 5,
                "payload": {"start": 0, "limit": 1000}
            }
            
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(test_config, f)
            
            manager = ConfigManager(str(config_path))
            config = manager.load_config()
            
            assert config["sleep"] == 5
            assert config["payload"]["limit"] == 1000
    
    def test_load_invalid_json(self):
        """Test loading invalid JSON configuration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            
            with open(config_path, "w", encoding="utf-8") as f:
                f.write("invalid json content")
            
            manager = ConfigManager(str(config_path))
            config = manager.load_config()
            
            # Should return default config
            assert config["sleep"] == 10
    
    def test_save_config(self):
        """Test saving configuration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            manager = ConfigManager(str(config_path))
            
            test_config = {
                "url1": "https://api.track.hunsail.hu/tabella",
                "url2": "https://vihar.hunsail.hu:444/api/hunsail/getverseny/9786/gpstrack",
                "url3": "https://www.met.hu/idojaras/tavaink/balaton/mert_adatok/main.php",
                "sleep": 15,
                "payload": {"start": 0, "limit": 5000}
            }
            
            result = manager.save_config(test_config)
            assert result is True
            
            # Verify saved config
            with open(config_path, "r", encoding="utf-8") as f:
                saved_config = json.load(f)
            
            assert saved_config["sleep"] == 15
            assert saved_config["payload"]["limit"] == 5000
