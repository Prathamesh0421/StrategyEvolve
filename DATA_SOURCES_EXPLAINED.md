# Data Sources in StrategyEvolve - Complete Breakdown

## 🎯 Quick Answer

**Q: Where does StrategyEvolve get stock price data?**
**A: Stock prices (OHLCV data) are SYNTHETIC - generated algorithmically for backtesting.**

**Q: What does LinkUp provide?**
**A: Real-time NEWS articles and SENTIMENT analysis - NOT stock prices.**

**Q: What does Fastino provide?**
**A: Behavioral PATTERNS and INSIGHTS from your trading history - NOT market data.**

---

## 📊 Complete Data Source Breakdown

```
┌─────────────────────────────────────────────────────────────┐
│                  DATA SOURCES IN STRATEGYEVOLVE              │
└─────────────────────────────────────────────────────────────┘

1. SYNTHETIC MARKET DATA (Internal Generation)
   Purpose: Backtesting strategies
   File: backend/app/services/backtest_service.py
   Method: generate_synthetic_data()

   What it provides:
   ✓ Stock prices (Open, High, Low, Close)
   ✓ Trading volume
   ✓ 365 days of historical data
   ✓ Realistic price movements (Geometric Brownian Motion)

   What it does NOT provide:
   ✗ Real market prices
   ✗ Real-time data
   ✗ Actual company fundamentals


2. LINKUP API (External - Real-time Intelligence)
   Purpose: Market context and sentiment
   File: backend/app/services/linkup_service.py

   What it provides:
   ✓ Real-time news articles
   ✓ Article headlines and summaries
   ✓ Published dates
   ✓ Source URLs
   ✓ Relevance scores

   Derived from LinkUp data:
   ✓ Sentiment score (-1 to +1)
   ✓ Market trend (bullish/bearish/neutral)
   ✓ Earnings event detection

   What it does NOT provide:
   ✗ Stock prices (OHLCV)
   ✗ Historical price data
   ✗ Trading signals
   ✗ Technical indicators


3. FASTINO API (External - Behavioral Learning)
   Purpose: User behavior patterns
   File: backend/app/services/fastino_service.py

   What it provides:
   ✓ Ingested trade history
   ✓ Behavioral pattern discovery
   ✓ User risk tolerance
   ✓ Trading edge insights

   What it does NOT provide:
   ✗ Market data
   ✗ Stock prices
   ✗ News or sentiment


4. USER INPUT (Manual Entry)
   Purpose: Trade decisions and reasoning
   File: backend/app/api/trades.py

   What users provide:
   ✓ Manual trade executions
   ✓ Override decisions
   ✓ Reasoning for trades
   ✓ Position sizes
```

---

## 🔍 Detailed Breakdown by Component

### **1. Synthetic Market Data - The Price Generator**

#### **File Location**
`backend/app/services/backtest_service.py` lines 21-65

#### **How It Works**

```python
def generate_synthetic_data(
    self,
    symbol: str = "AAPL",
    days: int = 365,
    initial_price: float = 150.0,
    volatility: float = 0.02
) -> List[MarketData]:
    """Generate synthetic OHLCV data with realistic price movements."""

    # Use geometric Brownian motion for price simulation
    np.random.seed(42)  # For reproducibility

    timestamps = []
    prices = []
    current_price = initial_price
    start_date = datetime.now() - timedelta(days=days)

    for i in range(days):
        timestamp = start_date + timedelta(days=i)

        # Random daily return
        daily_return = np.random.normal(0.0005, volatility)
        current_price *= (1 + daily_return)

        # Generate OHLC with intraday volatility
        open_price = current_price * (1 + np.random.normal(0, 0.005))
        high_price = current_price * (1 + abs(np.random.normal(0.01, 0.01)))
        low_price = current_price * (1 - abs(np.random.normal(0.01, 0.01)))
        close_price = current_price
        volume = np.random.uniform(50_000_000, 150_000_000)

        timestamps.append(timestamp)
        prices.append(MarketData(
            timestamp=timestamp,
            open=round(open_price, 2),
            high=round(high_price, 2),
            low=round(low_price, 2),
            close=round(close_price, 2),
            volume=int(volume)
        ))

    return prices
```

#### **Mathematical Model: Geometric Brownian Motion**

```
S(t+1) = S(t) × (1 + μ + σ × ε)

Where:
  S(t) = Stock price at time t
  μ = Drift (mean return) = 0.0005 (0.05% daily)
  σ = Volatility = 0.02 (2%)
  ε = Random shock from normal distribution N(0,1)
```

#### **Why Synthetic Data?**

**Advantages:**
✅ Reproducible (same seed = same data)
✅ No API costs for market data
✅ Instant backtesting
✅ No rate limits
✅ Works offline
✅ Good for demos and testing

**Limitations:**
❌ Not real market conditions
❌ Doesn't capture market microstructure
❌ No correlation with real events
❌ No regime changes (2008 crisis, COVID, etc.)

**For Production Use:**
Replace with real data from:
- Alpha Vantage
- Polygon.io
- IEX Cloud
- Yahoo Finance API
- Twelve Data
- Quandl

---

### **2. LinkUp - The News & Sentiment Engine**

#### **File Location**
`backend/app/services/linkup_service.py`

#### **What LinkUp Actually Provides**

```json
// Example LinkUp API Response
{
  "results": [
    {
      "title": "Apple Reports Record Q4 Earnings",
      "content": "Apple Inc. announced today that it beat analyst expectations with Q4 earnings of $1.47 per share...",
      "url": "https://finance.yahoo.com/news/apple-earnings-2024",
      "publishedDate": "2024-11-01T09:30:00Z",
      "score": 0.95  // Relevance score
    },
    {
      "title": "Tech Stocks Rally on Strong Jobs Report",
      "content": "Major tech stocks including AAPL, MSFT, and GOOGL surged today...",
      "url": "https://cnbc.com/tech-rally",
      "publishedDate": "2024-11-01T08:15:00Z",
      "score": 0.82
    }
    // ... more articles
  ]
}
```

#### **How We Use LinkUp Data**

**1. News Search**
```python
# Query: "AAPL stock news"
news_items = await linkup_service.search_news("AAPL stock news", limit=10)

# Returns: List of NewsItem objects
# - title
# - summary
# - url
# - published_at
# - relevance_score
```

**2. Sentiment Calculation** (We calculate this, not LinkUp)
```python
# We analyze LinkUp articles for sentiment
sentiment = await linkup_service.get_sentiment("AAPL")

# How it works:
positive_keywords = ["bullish", "gains", "rally", "positive", "upgrade", "beat"]
negative_keywords = ["bearish", "losses", "decline", "negative", "downgrade", "miss"]

# Count keywords in articles
for article in news_articles:
    text = article.title + article.summary
    count_positive_keywords(text)
    count_negative_keywords(text)

# Calculate score
sentiment = (positive - negative) / (positive + negative)
# Range: -1 (very bearish) to +1 (very bullish)
```

**3. Earnings Detection**
```python
# Query: "AAPL earnings report date"
earnings = await linkup_service.check_earnings_events("AAPL")

# Searches for articles containing "earnings"
# Returns articles about upcoming or recent earnings
```

#### **What LinkUp Does NOT Provide**

❌ Stock prices (OHLC)
❌ Historical price data
❌ Trading volume
❌ Technical indicators (RSI, MACD, etc.)
❌ Financial statements
❌ Company fundamentals (P/E ratio, revenue, etc.)

---

### **3. Fastino - The Behavioral Learning Engine**

#### **File Location**
`backend/app/services/fastino_service.py`

#### **What Fastino Actually Stores & Provides**

**Data Ingestion (What we send TO Fastino):**
```python
# Every trade gets ingested
trade_data = {
    "user_id": "default_user",
    "content": {
        "trade_id": "abc123",
        "symbol": "AAPL",
        "type": "buy",
        "quantity": 100,
        "price": 150.50,
        "timestamp": "2024-11-01T10:30:00",
        "source": "user_override",  # Key!
        "reasoning": "Chart looks bullish, breaking resistance",
        "pnl": 500.00
    },
    "metadata": {
        "strategy_id": "strategy_xyz",
        "source": "user_override"
    }
}
```

**Pattern Discovery (What we get FROM Fastino):**
```python
# Query using Stage 3 (agentic search)
response = await fastino_service.discover_patterns(
    "What are the key patterns in my successful trades?"
)

# Fastino might respond:
{
    "answer": "Based on analysis of your 47 trades, you show a 68% win rate when overriding the strategy during high volatility periods. Your best trades occur in tech stocks between 9:30-11:00 AM EST. You tend to take profits early, averaging 3.2% gains vs the strategy's 5% target."
}
```

#### **Key Fastino Features Used**

**1. Stage 3 Agentic Search**
```python
json={
    "query": "What is my unique trading edge?",
    "stage": 3,  # ← CRITICAL: Agentic AI search
    "max_results": 10
}
```

**Stage 3 vs Other Stages:**
- **Stage 1**: Keyword matching
- **Stage 2**: Semantic search
- **Stage 3**: AI actively explores, connects patterns, finds non-obvious insights

**2. Risk Tolerance Learning**
```python
# Fastino analyzes position sizes across trades
risk_tolerance = await fastino_service.get_risk_tolerance()

# Example insight:
# "You consistently use 15-20% position sizes, even during drawdowns.
#  You hold through 8-10% declines. Risk tolerance: 0.7 (HIGH)"
```

**3. Trading Edge Discovery**
```python
user_edge = await fastino_service.get_user_edge()

# Example insight:
# "Your win rate is 2x higher when trading tech stocks in morning hours.
#  You're more successful when you override during volatility spikes."
```

#### **What Fastino Does NOT Provide**

❌ Market data or prices
❌ News or sentiment
❌ Trading signals
❌ Technical analysis

---

## �� Evolution Run Logs

After each evolution run, you'll get TWO log files in the `backend/logs/` directory:

### **1. JSON Log** (`evolution_run_<id>.json`)
Complete machine-readable log with:
- All API calls to Fastino and LinkUp
- Timestamps
- Queries sent
- Responses received
- Errors (if any)

### **2. Human-Readable Summary** (`evolution_summary_<id>.txt`)

Example:
```
╔══════════════════════════════════════════════════════════════════════╗
║                    EVOLUTION RUN SUMMARY                              ║
╚══════════════════════════════════════════════════════════════════════╝

Run ID: a1b2c3d4
Type: full
Started: 2024-11-01T10:30:00
Completed: 2024-11-01T10:30:15

═══════════════════════════════════════════════════════════════════════
DATA SOURCES USED
═══════════════════════════════════════════════════════════════════════

✓ Synthetic Market Data: True
✓ Fastino AI: True
✓ LinkUp: False

═══════════════════════════════════════════════════════════════════════
FASTINO AI USAGE
═══════════════════════════════════════════════════════════════════════

Total API Calls: 2

API Calls Made:

1. QUERY
   Timestamp: 2024-11-01T10:30:05
   Query: What is my typical position size and risk tolerance...
   Stage: 3
   Response: Based on your trading history, you typically use...

2. QUERY
   Timestamp: 2024-11-01T10:30:08
   Query: What are the key patterns in my successful trades...
   Stage: 3
   Response: You're 2x more successful when trading tech stocks...

═══════════════════════════════════════════════════════════════════════
MARKET DATA SOURCE
═══════════════════════════════════════════════════════════════════════

NOTE: Price data for backtesting is SYNTHETIC (generated algorithmically)
      using Geometric Brownian Motion for realistic market simulation.

      LinkUp provides:
        • Real-time news articles
        • Sentiment analysis
        • Market context

      LinkUp does NOT provide:
        • Stock price OHLCV data
        • Historical price data
        • Trading signals
```

---

## 🔄 Complete Data Flow

```
USER TRIGGERS "Full Evolution"
    ↓
┌─────────────────────────────────────┐
│ START LOGGING (evolution_logger)   │
└─────────────────────────────────────┘
    ↓
LOOP 1: Quantitative Optimization
    ├─> Generate synthetic price data ← INTERNAL
    ├─> Backtest 8 strategy variants
    └─> Select best variant
    ↓
LOOP 2: Behavioral Learning
    ├─> Call Fastino: get_risk_tolerance() ← EXTERNAL API
    │   └─> Logged: Query, response, timestamp
    ├─> Call Fastino: get_user_edge() ← EXTERNAL API
    │   └─> Logged: Query, response, timestamp
    └─> Adjust strategy parameters
    ↓
LOOP 3: Contextual Intelligence (Optional)
    ├─> Call LinkUp: search_news("AAPL") ← EXTERNAL API
    │   └─> Logged: Query, num_results, headlines
    ├─> Calculate sentiment from news
    └─> Provide market context
    ↓
┌─────────────────────────────────────┐
│ COMPLETE LOGGING                    │
│ Save JSON + Summary files           │
└─────────────────────────────────────┘
    ↓
Return final evolved strategy
```

---

## 🎯 Summary Table

| Data Type | Source | Usage | File |
|-----------|--------|-------|------|
| **Stock Prices (OHLCV)** | Synthetic (Internal) | Backtesting | `backtest_service.py` |
| **News Articles** | LinkUp API | Market context | `linkup_service.py` |
| **Sentiment Score** | Calculated from LinkUp news | Decision enhancement | `linkup_service.py` |
| **Trade History** | User input → Fastino | Behavioral learning | `fastino_service.py` |
| **Risk Tolerance** | Fastino AI analysis | Strategy personalization | `fastino_service.py` |
| **Trading Edge** | Fastino Stage 3 | Pattern discovery | `fastino_service.py` |
| **Technical Indicators** | Calculated from synthetic prices | Strategy signals | `backtest_service.py` |

---

## 🚀 For Production Use

### **Replace Synthetic Data With:**

```python
# Option 1: Alpha Vantage
import requests

def get_real_data(symbol):
    url = f"https://www.alphavantage.co/query"
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "apikey": YOUR_API_KEY
    }
    response = requests.get(url, params=params)
    return parse_alpha_vantage_response(response.json())

# Option 2: yfinance
import yfinance as yf

def get_real_data(symbol):
    ticker = yf.Ticker(symbol)
    df = ticker.history(period="1y")
    return convert_to_market_data(df)

# Option 3: Polygon.io
# Option 4: IEX Cloud
# etc.
```

### **Keep Using:**
- ✅ LinkUp for real-time news (already real!)
- ✅ Fastino for behavioral learning (already real!)
- ✅ Evolution logic (strategy optimization)

---

## 📊 Verification

After running an evolution, check:

1. **Console output**:
   ```
   📝 Evolution log saved: backend/logs/evolution_run_<id>.json
   📊 Evolution summary saved: backend/logs/evolution_summary_<id>.txt
   ```

2. **Log files** in `backend/logs/`:
   - See exactly which APIs were called
   - See what data was received
   - Verify Fastino and LinkUp usage

3. **Data sources**:
   - Stock prices: SYNTHETIC (always)
   - News/sentiment: LinkUp (if API key configured)
   - Behavioral patterns: Fastino (if API key configured and trades ingested)

---

**Bottom Line:**
- 📈 **Price data**: Synthetic (for demo/testing)
- 📰 **News data**: LinkUp API (real-time)
- 🧠 **Behavioral data**: Fastino API (learned from user)
- 🎯 **For production**: Replace synthetic prices with real market data API

All API calls are now logged! Check `backend/logs/` after each evolution run.
