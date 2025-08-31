#!/usr/bin/env python3
"""
Configuration Management for Train Scraper

Centralized configuration with environment variable support.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class ScrapingConfig:
    """Configuration for scraping operations"""
    max_workers: int = 5
    batch_size: int = 50
    request_delay: tuple = (2, 5)
    max_retries: int = 3
    timeout: int = 30
    proxy_refresh_interval: int = 300
    date_search_days: int = 7
    user_agent_rotation: bool = True
    proxy_rotation: bool = True


@dataclass
class DataConfig:
    """Configuration for data handling"""
    raw_data_dir: str = "data/raw"
    processed_data_dir: str = "data/processed"
    output_dir: str = "data/output"
    checkpoint_file: str = "data/checkpoint.json"
    log_file: str = "logs/train_scraper.log"


@dataclass
class APIConfig:
    """Configuration for external APIs"""
    base_url: str = "https://enquiry.indianrail.gov.in/mntes/tr"
    user_agent_file: str = "config/user_agents.txt"
    proxy_file: str = "config/proxies.txt"


class Config:
    """Main configuration class"""

    def __init__(self, config_file: Optional[str] = None):
        self.scraping = ScrapingConfig()
        self.data = DataConfig()
        self.api = APIConfig()

        # Load from environment variables
        self._load_from_env()

        # Load from config file if provided
        if config_file and Path(config_file).exists():
            self._load_from_file(config_file)

    def _load_from_env(self):
        """Load configuration from environment variables"""
        # Scraping config
        if 'SCRAPER_MAX_WORKERS' in os.environ:
            self.scraping.max_workers = int(os.environ['SCRAPER_MAX_WORKERS'])
        if 'SCRAPER_BATCH_SIZE' in os.environ:
            self.scraping.batch_size = int(os.environ['SCRAPER_BATCH_SIZE'])
        if 'SCRAPER_REQUEST_DELAY' in os.environ:
            delay_str = os.environ['SCRAPER_REQUEST_DELAY']
            self.scraping.request_delay = tuple(map(int, delay_str.split(',')))
        if 'SCRAPER_MAX_RETRIES' in os.environ:
            self.scraping.max_retries = int(os.environ['SCRAPER_MAX_RETRIES'])
        if 'SCRAPER_TIMEOUT' in os.environ:
            self.scraping.timeout = int(os.environ['SCRAPER_TIMEOUT'])

        # Data config
        if 'SCRAPER_OUTPUT_DIR' in os.environ:
            self.data.output_dir = os.environ['SCRAPER_OUTPUT_DIR']
        if 'SCRAPER_CHECKPOINT_FILE' in os.environ:
            self.data.checkpoint_file = os.environ['SCRAPER_CHECKPOINT_FILE']

    def _load_from_file(self, config_file: str):
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                data = json.load(f)

            # Update scraping config
            if 'scraping' in data:
                scraping_data = data['scraping']
                for key, value in scraping_data.items():
                    if hasattr(self.scraping, key):
                        setattr(self.scraping, key, value)

            # Update data config
            if 'data' in data:
                data_config = data['data']
                for key, value in data_config.items():
                    if hasattr(self.data, key):
                        setattr(self.data, key, value)

            # Update API config
            if 'api' in data:
                api_config = data['api']
                for key, value in api_config.items():
                    if hasattr(self.api, key):
                        setattr(self.api, key, value)

        except Exception as e:
            print(f"Warning: Could not load config file {config_file}: {e}")

    def save_to_file(self, config_file: str):
        """Save current configuration to file"""
        config_data = {
            'scraping': asdict(self.scraping),
            'data': asdict(self.data),
            'api': asdict(self.api)
        }

        try:
            with open(config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            print(f"Configuration saved to {config_file}")
        except Exception as e:
            print(f"Error saving configuration: {e}")

    def get_project_root(self) -> Path:
        """Get project root directory"""
        return Path(__file__).parent.parent.parent

    def get_full_path(self, relative_path: str) -> Path:
        """Get full path from project root"""
        return self.get_project_root() / relative_path

    def ensure_directories(self):
        """Ensure all required directories exist"""
        directories = [
            self.data.raw_data_dir,
            self.data.processed_data_dir,
            self.data.output_dir,
            "logs",
            "config"
        ]

        for dir_path in directories:
            full_path = self.get_full_path(dir_path)
            full_path.mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            'scraping': asdict(self.scraping),
            'data': asdict(self.data),
            'api': asdict(self.api)
        }

    def __str__(self) -> str:
        """String representation of configuration"""
        return json.dumps(self.to_dict(), indent=2)


# Global configuration instance
config = Config()

# Try to load from default config file
default_config_file = config.get_full_path("config/default.json")
if default_config_file.exists():
    config = Config(str(default_config_file))

def get_config() -> Config:
    """Get global configuration instance"""
    return config

def reload_config(config_file: Optional[str] = None) -> Config:
    """Reload configuration from file"""
    global config
    if config_file:
        config = Config(config_file)
    else:
        config = Config()
    return config
