# 🚂 Indian Railways Train Data Parser

A comprehensive solution to scrape, parse, and structure Indian Railways train data from HTML responses into clean JSON format.

## 📋 Overview

This project provides multiple scripts to:

1. **Scrape** live train status from Indian Railways website
2. **Parse** HTML responses into structured JSON
3. **Generate** animation-ready data for train visualization
4. **Combine** multiple train datasets

## 📁 Files Structure

```
train_animation/
├── train_status_scraper.py       # Advanced scraper with CLI
├── curl_replica.py              # Direct curl command replica
├── html_to_json_parser.py       # HTML parser (core)
├── final_train_parser.py        # Multi-mode processor
├── requirements.txt             # Python dependencies
├── test_output.html            # Sample HTML response
├── final_train_data.json       # Parsed JSON output
└── README.md                   # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Scrape Train Data

```bash
# Using the advanced scraper
python train_status_scraper.py 01139 -d 31-Aug-2025 -v -o train_status.html

# Or using the curl replica
python curl_replica.py
```

### 3. Parse HTML to JSON

```bash
# Parse single file
python html_to_json_parser.py test_output.html -o train_data.json -v

# Multi-mode processing
python final_train_parser.py --mode parse -i test_output.html -o train_data.json
```

## 📊 JSON Structure

The parser generates a comprehensive JSON structure:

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
      "delay_text": "3 Min",
      "date": "30-Aug"
    }
  ],
  "coaches": [
    {
      "station_name": "NAGPUR JN.",
      "coaches": [
        {
          "coach_type": "ENG",
          "coach_number": "ENG",
          "position": 0
        }
      ]
    }
  ],
  "metadata": {
    "parsed_at": "2024-01-01T12:00:00",
    "source": "Indian Railways NTES"
  }
}
```

## 🛠️ Usage Examples

### Single Train Parsing

```python
from html_to_json_parser import TrainStatusParser

parser = TrainStatusParser()
data = parser.parse_html_file('test_output.html')
parser.print_summary(data)
```

### Multiple Trains Processing

```bash
# Scrape multiple trains
python train_status_scraper.py 01139 -d 31-Aug-2025 -o train1.html
python train_status_scraper.py 01039 -d 31-Aug-2025 -o train2.html

# Combine them
python final_train_parser.py --mode combine -i train1.html,train2.html -o combined.json
```

### Animation Data Generation

```bash
# Generate animation-ready data
python final_train_parser.py --mode animate -i train_data.json -o animation_data.json
```

## 🔧 Script Details

### `train_status_scraper.py`

- **Purpose**: Scrape live train data from Indian Railways
- **Features**:
  - Command-line interface
  - Customizable train numbers and dates
  - Cookie and header management
  - Error handling and retries

```bash
python train_status_scraper.py 01139 -d 31-Aug-2025 -v -o output.html
```

### `html_to_json_parser.py`

- **Purpose**: Parse HTML responses to JSON
- **Features**:
  - BeautifulSoup-based parsing
  - Station code extraction
  - Timing and delay parsing
  - Coach position extraction

```bash
python html_to_json_parser.py input.html -o output.json -v
```

### `final_train_parser.py`

- **Purpose**: Multi-mode processing
- **Modes**:
  - `parse`: Single file parsing
  - `combine`: Multiple file combination
  - `animate`: Animation data generation

## 📈 Data Quality

The parser extracts:

- ✅ **Train Information**: Number, name, date
- ✅ **Route Details**: 26 stations with codes and platforms
- ✅ **Timing Data**: Scheduled arrival/departure times
- ✅ **Delay Information**: Real-time delay in minutes
- ✅ **Coach Positions**: Complete coach layout per station
- ✅ **Platform Details**: Platform numbers for each station

## 🔍 Troubleshooting

### Common Issues

1. **"Train not found"**: Check train number format (should be 5 digits)
2. **"Date format error"**: Use DD-MMM-YYYY format (e.g., 31-Aug-2025)
3. **"HTML parsing failed"**: Ensure HTML file is from Indian Railways website

### Debug Mode

```bash
python html_to_json_parser.py test_output.html -v
```

## 🎯 Integration with Train Animation

The generated JSON can be directly used for train animation:

```javascript
// Load train data
fetch("final_train_data.json")
  .then((response) => response.json())
  .then((data) => {
    const stations = data.route;
    const trainInfo = data.train_info;

    // Use stations array for animation
    animateTrain(stations, trainInfo);
  });
```

## 📝 Notes

- **Cookies**: The scraper uses session cookies that may expire
- **Rate Limiting**: Add delays between requests to be respectful
- **Data Freshness**: HTML responses contain live data at scrape time
- **Station Codes**: Automatically extracted from platform information

## 🤝 Contributing

Feel free to improve the parsing logic or add new features!

---

**Happy Train Animating! 🚂✨**
