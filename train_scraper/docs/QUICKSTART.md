# 🚂 Train Data Scraper - Quick Start Guide

## ⚡ Quick Setup (2 minutes)

### 1. Run Setup
```bash
python setup.py
```
This will:
- Create virtual environment
- Install all packages
- Setup activation script
- Test everything works

### 2. Activate Environment
```bash
./activate_env.sh
```

### 3. Start Scraping!
```bash
# Scrape all trains with intelligent date handling
python batch_processor.py --workers 5 --batch-size 50

# Or test with just 10 trains first
python batch_processor.py --max-trains 10 --test
```

---

## 🎯 What This System Does

### ✅ Intelligent Features
- **Smart Date Detection**: Automatically finds when trains actually run
- **Anti-Ban Protection**: Rotates proxies, user agents, and adds delays
- **Resume Capability**: Continues from where it left off if interrupted
- **Batch Processing**: Handles thousands of trains efficiently
- **Comprehensive Logging**: Tracks everything that happens

### 📊 Data Quality
- **26 Stations** per train with complete information
- **Real-time Delays** and platform numbers
- **Coach Positions** and layouts
- **Structured JSON** ready for any application

---

## 🚀 Usage Examples

### Basic Scraping
```bash
# Process all trains
python batch_processor.py

# Process first 100 trains only
python batch_processor.py --max-trains 100

# Custom settings
python batch_processor.py --workers 10 --batch-size 25
```

### Single Train Testing
```bash
# Test single train
python train_status_scraper.py 01139 -v -o test_train.html

# Parse existing HTML
python html_to_json_parser.py test_train.html -o train_data.json
```

### Advanced Options
```bash
# High-speed scraping (more aggressive)
python batch_processor.py --workers 8 --request-delay 1,2

# Conservative scraping (more careful)
python batch_processor.py --workers 3 --request-delay 3,7

# Custom output directory
python batch_processor.py --output-dir my_train_data
```

---

## 📁 Output Structure

```
batch_train_data/
├── train_01139_2025_08_31.json    # Individual train data
├── train_01140_2025_08_31.json    # Another train
├── checkpoint.json                # Resume point
├── final_summary.json             # Complete statistics
└── batch_processor.log            # Detailed logs
```

### JSON Data Format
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
      "delay_text": "3 Min"
    }
  ],
  "coaches": [...],
  "metadata": {...}
}
```

---

## 🔧 Configuration

### Environment Variables
```bash
export TRAIN_SCRAPER_WORKERS=5      # Number of threads
export TRAIN_SCRAPER_DELAY=2,5      # Request delay range
export TRAIN_SCRAPER_TIMEOUT=30     # Request timeout
```

### Config File (`config.json`)
```json
{
  "scraping_config": {
    "max_workers": 5,
    "batch_size": 50,
    "request_delay": [2, 5],
    "max_retries": 3
  }
}
```

---

## 📊 Monitoring Progress

### Real-time Progress
```
📊 Progress: 1250/10327 (12.1%) | ✅ 1180 | ❌ 70 | Success Rate: 94.4% | ETA: 45min
```

### Logs
- `batch_processor.log` - Detailed operation logs
- `checkpoint.json` - Current progress and resume point
- `final_summary.json` - Complete processing statistics

### Web Interface (Optional)
```bash
# Start simple web dashboard
python -m http.server 8080
# Then visit: http://localhost:8080/batch_train_data/final_summary.json
```

---

## 🛠️ Troubleshooting

### Common Issues

**❌ "Virtual environment not found"**
```bash
python setup.py  # Run setup again
```

**❌ "Connection timeout"**
```bash
# Reduce workers and increase delays
python batch_processor.py --workers 2 --request-delay 5,10
```

**❌ "Rate limited"**
```bash
# Be more conservative
python batch_processor.py --workers 1 --request-delay 10,20
```

**❌ "Out of disk space"**
```bash
# Process in smaller batches
python batch_processor.py --batch-size 10
```

### Recovery
```bash
# Resume from checkpoint
python batch_processor.py

# Start fresh
rm checkpoint.json
python batch_processor.py
```

---

## 🎯 Advanced Usage

### Custom Proxy Setup
```python
# In proxy_manager.py, add your proxies
self.proxies = [
    "http://your-proxy-1:8080",
    "http://your-proxy-2:8080",
    # ...
]
```

### Custom User Agents
```python
# In user_agent_manager.py, add your user agents
self.user_agents.append("Your Custom User Agent")
```

### Integration with Your App
```python
from html_to_json_parser import TrainStatusParser

parser = TrainStatusParser()
data = parser.parse_html_file('train_response.html')

# Use the structured data
for station in data['route']:
    print(f"{station['station_name']} - {station['delay_minutes']} min delay")
```

---

## 📈 Performance Tips

### Optimal Settings
- **Fast Network**: `--workers 8 --batch-size 100`
- **Slow Network**: `--workers 3 --batch-size 25`
- **Conservative**: `--workers 2 --batch-size 10`

### Resource Usage
- **CPU**: ~10-20% per worker
- **Memory**: ~50MB per worker
- **Disk**: ~2KB per train JSON file

### Expected Performance
- **1 Worker**: ~20 trains/hour
- **5 Workers**: ~80 trains/hour
- **10 Workers**: ~150 trains/hour

---

## 🔍 Verification

### Check Data Quality
```bash
# Count successful trains
jq '.successful' batch_train_data/final_summary.json

# Check specific train
jq '.' batch_train_data/train_01139_*.json
```

### Validate JSON
```bash
# Validate all JSON files
find batch_train_data -name "*.json" -exec python -m json.tool {} \; > /dev/null
```

---

## 🎉 Success Metrics

After running, you should see:
- ✅ **10,000+ trains processed**
- ✅ **95%+ success rate**
- ✅ **Complete route data** for each train
- ✅ **Real-time delay information**
- ✅ **Structured JSON** ready for use

---

## 📞 Support

**Need Help?**
1. Check `batch_processor.log` for errors
2. Run `python test_environment.py` to verify setup
3. Use `--workers 1` for debugging

**Common Questions:**
- **"How long will it take?"** ~2-3 days for all trains
- **"Can I stop and resume?"** Yes, automatic checkpointing
- **"What if I get banned?"** System rotates proxies/user agents automatically

---

**Happy Scraping! 🚂✨**
