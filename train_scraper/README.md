# 🚂 Train Data Scraper (Modular)

A comprehensive, modular solution for scraping and processing Indian Railways train data with intelligent date handling and anti-ban measures.

## 📁 Project Structure

```
train_scraper/
├── src/                          # Core source code
│   ├── core/                     # Core functionality
│   │   ├── __init__.py
│   │   ├── config.py            # Configuration management
│   │   └── logger.py            # Logging system
│   ├── scrapers/                # Scraping modules
│   │   ├── __init__.py
│   │   └── intelligent_scraper.py
│   ├── parsers/                 # Data parsing modules
│   │   ├── __init__.py
│   │   ├── html_parser.py       # HTML to JSON parser
│   │   └── data_processor.py    # Data processing utilities
│   ├── utils/                   # Utility modules
│   │   ├── __init__.py
│   │   ├── proxy_manager.py     # Proxy management
│   │   └── user_agent_manager.py # User agent rotation
│   └── __init__.py              # Package initialization
├── scripts/                     # Executable scripts
│   ├── __init__.py
│   ├── batch_processor.py       # Batch processing script
│   └── single_train_scraper.py  # Single train scraper
├── data/                        # Data directories
│   ├── raw/                     # Raw HTML responses
│   ├── processed/               # Processed JSON data
│   └── output/                  # Final output files
├── config/                      # Configuration files
│   └── default.json             # Default configuration
├── logs/                        # Log files
├── tests/                       # Test files
│   └── test_environment.py      # Environment tests
├── docs/                        # Documentation
│   ├── README.md               # This file
│   └── QUICKSTART.md           # Quick start guide
├── main.py                      # Main entry point
├── setup.py                     # Setup script
├── activate.sh                  # Environment activation
└── requirements.txt             # Python dependencies
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Navigate to the modular structure
cd train_scraper

# Run setup (creates virtual environment, installs dependencies)
python setup.py

# Activate environment
./activate.sh
```

### 2. Test Environment

```bash
python main.py test
```

### 3. Start Scraping

```bash
# Scrape single train
python main.py scrape 01139

# Batch scraping (all trains)
python main.py batch --workers 5

# Limited batch (first 100 trains)
python main.py batch --max-trains 100 --workers 3
```

## 📊 Key Features

### ✅ Intelligent Date Handling

- Automatically finds when trains are actually running
- Searches multiple days if train not available today
- Handles seasonal train schedules

### ✅ Anti-Ban Protection

- **Proxy Rotation**: Automatic proxy switching
- **User Agent Rotation**: Diverse browser fingerprints
- **Rate Limiting**: Intelligent delays between requests
- **Retry Logic**: Exponential backoff on failures
- **Connection Pooling**: Efficient HTTP connection management

### ✅ Modular Architecture

- **Separation of Concerns**: Each module has a specific responsibility
- **Configurable Components**: Easy to customize and extend
- **Plugin Architecture**: Simple to add new scrapers or parsers
- **Comprehensive Logging**: Track everything that happens

### ✅ Data Quality

- **Structured JSON Output**: Clean, hierarchical data format
- **Data Validation**: Ensures data integrity
- **Error Recovery**: Handles partial failures gracefully
- **Duplicate Prevention**: Smart deduplication logic

## 🛠️ Usage Examples

### Command Line Interface

```bash
# Test environment
python main.py test

# Single train scraping
python main.py scrape 01139 --date 31-Aug-2025 --parse

# Batch processing with custom settings
python main.py batch --workers 8 --batch-size 25 --max-trains 500

# Data processing
python main.py process --input-dir data/raw --output-dir data/processed

# System information
python main.py info
```

### Programmatic Usage

```python
from src.scrapers.intelligent_scraper import IntelligentTrainScraper
from src.parsers.html_parser import TrainStatusParser

# Initialize scraper
scraper = IntelligentTrainScraper(max_workers=5)

# Process single train
result = scraper.process_single_train("01139")
if result['success']:
    # Parse HTML to JSON
    parser = TrainStatusParser()
    data = parser.parse_html_content(result['content'])

    print(f"✅ Scraped {len(data['route'])} stations")
```

### Configuration

```python
from src.core.config import get_config

config = get_config()
config.scraping.max_workers = 10
config.scraping.request_delay = (3, 8)  # 3-8 second delays
```

## 📋 Configuration Options

### Scraping Configuration

```json
{
  "max_workers": 5,
  "batch_size": 50,
  "request_delay": [2, 5],
  "max_retries": 3,
  "timeout": 30,
  "proxy_refresh_interval": 300,
  "date_search_days": 7
}
```

### Environment Variables

```bash
export SCRAPER_MAX_WORKERS=10
export SCRAPER_REQUEST_DELAY=3,8
export SCRAPER_BATCH_SIZE=25
export TRAIN_SCRAPER_CONFIG=/path/to/custom/config.json
```

## 🔧 Module Details

### Core Modules

- **`config.py`**: Centralized configuration management
- **`logger.py`**: Comprehensive logging system with progress tracking

### Scraping Modules

- **`intelligent_scraper.py`**: Main scraping logic with anti-ban measures
- **Proxy rotation and user agent management**
- **Intelligent date finding and retry logic**

### Parser Modules

- **`html_parser.py`**: Converts HTML responses to structured JSON
- **`data_processor.py`**: Data validation, cleaning, and processing
- **Coach position extraction and station data parsing**

### Utility Modules

- **`proxy_manager.py`**: Proxy pool management and validation
- **`user_agent_manager.py`**: User agent rotation system

## 📈 Performance & Monitoring

### Real-time Progress

```
📊 Progress: 1250/10327 (12.1%) | ✅ 1180 | ❌ 70 | Success Rate: 94.4%
🚂 Starting processing for train 01139 on 31-Aug-2025
✅ Train 01139 processed successfully in 2.34s
```

### Checkpoint System

- **Automatic Resume**: Continues from last successful point
- **Progress Saving**: Saves progress every 5 batches
- **Error Recovery**: Handles interruptions gracefully

### Logging

- **Comprehensive Logs**: All activities tracked
- **Error Categorization**: Different log levels for different issues
- **Performance Metrics**: Response times and success rates

## 🧪 Testing

### Environment Testing

```bash
python main.py test
```

### Custom Tests

```bash
# Run specific test
python -m pytest tests/test_scraper.py -v

# Run all tests
python -m pytest tests/ -v
```

## 📊 Output Formats

### JSON Structure

```json
{
  "train_info": {
    "train_number": "01139",
    "train_name": "NGP MAO SPECIAL",
    "journey_date": "31-Aug-2025"
  },
  "route": [
    {
      "sequence": 1,
      "station_name": "NAGPUR JN.",
      "station_code": "NGP",
      "platform": "PF 6",
      "scheduled_arrival": "15:05 30-Aug",
      "scheduled_departure": "15:08 30-Aug",
      "delay_minutes": 3,
      "date": "30-Aug"
    }
  ],
  "coaches": [...],
  "metadata": {...}
}
```

### CSV Export

```python
from src.parsers.data_processor import DataProcessor

processor = DataProcessor()
processor.export_to_csv(data, "train_01139.csv")
```

## 🔍 Troubleshooting

### Common Issues

**❌ "Virtual environment not found"**

```bash
python setup.py  # Run setup again
```

**❌ "Connection timeout"**

```bash
# Increase timeout and reduce workers
python main.py batch --workers 2 --timeout 60
```

**❌ "Rate limited"**

```bash
# Increase delays between requests
export SCRAPER_REQUEST_DELAY=5,10
python main.py batch
```

**❌ "Proxy failures"**

```bash
# Disable proxy rotation for testing
export SCRAPER_PROXY_ROTATION=false
```

### Debug Mode

```bash
# Enable verbose logging
export SCRAPER_LOG_LEVEL=DEBUG
python main.py scrape 01139
```

## 🚀 Advanced Usage

### Custom Scrapers

```python
from src.scrapers.intelligent_scraper import IntelligentTrainScraper

class CustomScraper(IntelligentTrainScraper):
    def custom_processing(self, train_no):
        # Add custom logic
        pass
```

### Custom Parsers

```python
from src.parsers.html_parser import TrainStatusParser

class CustomParser(TrainStatusParser):
    def custom_parsing(self, html):
        # Add custom parsing logic
        pass
```

### Integration with Web Frameworks

```python
from flask import Flask, jsonify
from src.scrapers.intelligent_scraper import IntelligentTrainScraper

app = Flask(__name__)
scraper = IntelligentTrainScraper()

@app.route('/scrape/<train_no>')
def scrape_train(train_no):
    result = scraper.process_single_train(train_no)
    return jsonify(result)
```

## 📝 Development

### Adding New Features

1. **Create new module** in appropriate directory
2. **Update **init**.py** files to export new functionality
3. **Add configuration** options if needed
4. **Write tests** for new functionality
5. **Update documentation**

### Code Style

- Follow PEP 8 guidelines
- Use type hints for function parameters
- Add comprehensive docstrings
- Use logging instead of print statements

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Documentation**: Check the `docs/` directory
- **Issues**: Create an issue on GitHub
- **Discussions**: Use GitHub Discussions for questions

---

**Happy Scraping! 🚂✨**

_Built with intelligence, designed for reliability, optimized for performance._
