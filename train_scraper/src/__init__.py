"""
Train Data Scraper - Core Package

A comprehensive solution for scraping and parsing Indian Railways train data.
"""

__version__ = "1.0.0"
__author__ = "Train Data Scraper"
__description__ = "Intelligent train data scraping with anti-ban measures"

from .core.config import Config
from .core.logger import setup_logging
from .scrapers.intelligent_scraper import IntelligentTrainScraper
from .parsers.html_parser import TrainStatusParser
from .utils.proxy_manager import ProxyManager
from .utils.user_agent_manager import UserAgentManager

__all__ = [
    'Config',
    'setup_logging',
    'IntelligentTrainScraper',
    'TrainStatusParser',
    'ProxyManager',
    'UserAgentManager'
]
