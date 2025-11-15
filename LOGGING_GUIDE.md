# Evolution Logging - Quick Guide

## What's Been Added

Comprehensive logging system to track exactly what data is used from Fastino and LinkUp during each evolution run.

## Files Created

1. **`backend/app/services/evolution_logger.py`** - Logging service
2. **`DATA_SOURCES_EXPLAINED.md`** - Complete data source breakdown

## How It Works

Every time you run an evolution, the system automatically:

1. **Creates a log entry** with unique Run ID
2. **Tracks all API calls** to Fastino and LinkUp
3. **Records responses** and insights used
4. **Saves TWO files** in `backend/logs/`:
   - `evolution_run_<id>.json` - Complete machine-readable log
   - `evolution_summary_<id>.txt` - Human-readable summary

## Log Location

```
backend/logs/
├── evolution_run_a1b2c3d4.json      ← JSON log
├── evolution_summary_a1b2c3d4.txt   ← Text summary
├── evolution_run_e5f6g7h8.json
└── evolution_summary_e5f6g7h8.txt
```

## What Gets Logged

### Fastino API Calls
- ✅ Timestamp of call
- ✅ Query sent (e.g., "What is my risk tolerance?")
- ✅ Stage used (always Stage 3 for agentic search)
- ✅ Response summary
- ✅ Success/failure status
- ✅ Error messages (if any)

### LinkUp API Calls
- ✅ Timestamp of call
- ✅ Search query (e.g., "AAPL stock news")
- ✅ Number of articles returned
- ✅ Sentiment score calculated
- ✅ Top 3 headlines
- ✅ Success/failure status
- ✅ Error messages (if any)

### Evolution Metrics
- ✅ Base strategy metrics (before evolution)
- ✅ Final strategy metrics (after evolution)
- ✅ Improvement percentage
- ✅ Which data sources were used

## Example Log Summary

```
╔══════════════════════════════════════════════════════════════════════╗
║                    EVOLUTION RUN SUMMARY                              ║
╚══════════════════════════════════════════════════════════════════════╝

Run ID: a1b2c3d4
Type: full
Started: 2024-11-01T10:30:00
Completed: 2024-11-01T10:30:15

DATA SOURCES USED:
✓ Synthetic Market Data: True
✓ Fastino AI: True (2 API calls)
✓ LinkUp: False (no calls - API key not configured)

FASTINO API USAGE:
1. QUERY - Risk Tolerance
   Response: "You typically use 15-20% position sizes..."

2. QUERY - Trading Edge
   Response: "You're 2x more successful with tech stocks..."

IMPROVEMENT:
Sharpe Ratio: 1.23 → 1.67 (+35.8%)
```

## Data Source Clarification

### Stock Prices (OHLCV)
**Source:** SYNTHETIC (algorithmically generated)
**Why:** For demo/testing purposes
**For Production:** Replace with Alpha Vantage, Polygon.io, etc.

### News & Sentiment
**Source:** LinkUp API (real-time web search)
**Provides:** News articles, headlines, published dates
**We Calculate:** Sentiment score from keyword analysis

### Behavioral Patterns
**Source:** Fastino API (Stage 3 agentic search)
**Provides:** Pattern discovery, risk tolerance, trading edge
**Based On:** Your ingested trade history

## How to View Logs

### After Running Evolution:

1. Check console output:
```
📝 Evolution log saved: backend/logs/evolution_run_a1b2c3d4.json
📊 Evolution summary saved: backend/logs/evolution_summary_a1b2c3d4.txt
```

2. Open the text summary file:
```bash
cd backend/logs
cat evolution_summary_*.txt
```

3. Or view JSON for full details:
```bash
cat evolution_run_*.json | jq .
```

## API Call Examples

### Fastino Logged Call
```json
{
  "timestamp": "2024-11-01T10:30:05",
  "endpoint": "query",
  "query": "What is my typical position size and risk tolerance?",
  "stage": 3,
  "response_summary": "You typically use 15-20% position sizes...",
  "success": true,
  "error": null
}
```

### LinkUp Logged Call
```json
{
  "timestamp": "2024-11-01T10:30:08",
  "endpoint": "search",
  "query": "AAPL stock news",
  "num_results": 10,
  "sentiment_score": 0.45,
  "top_headlines": [
    "Apple Reports Record Earnings",
    "Tech Stocks Rally on Strong Jobs Report",
    "Apple Launches New Product Line"
  ],
  "success": true,
  "error": null
}
```

## Confirming Data Sources

To verify what data was used:

1. **Run evolution** from frontend
2. **Check logs folder**: `backend/logs/`
3. **Open summary file**
4. **Look for**:
   - "DATA SOURCES USED" section
   - "FASTINO AI USAGE" section  
   - "LINKUP USAGE" section
   - "MARKET DATA SOURCE" note

## No API Keys?

If Fastino/LinkUp API keys aren't configured:
- ✅ Evolution still works (graceful degradation)
- ✅ Uses only quantitative optimization
- ⚠️ Log will show: `used_fastino: false`, `used_linkup: false`
- ⚠️ Error messages will be logged

## Quick Test

```bash
# Start backend (if not running)
cd backend
source venv/bin/activate
python run.py

# In another terminal, trigger evolution
curl -X POST http://localhost:8000/api/evolution/trigger-full-evolution

# Check logs
ls -la backend/logs/
cat backend/logs/evolution_summary_*.txt
```

---

**All evolution runs are now fully logged and traceable!** 📊
