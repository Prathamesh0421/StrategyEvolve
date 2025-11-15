# StrategyEvolve - Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        STRATEGYEVOLVE SYSTEM                         │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                          FRONTEND (React)                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐        │
│  │Dashboard │  │Strategies│  │  Trades  │  │  Evolution   │        │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────┬───────┘        │
│       └─────────────┴─────────────┴────────────────┘                │
│                            │                                         │
│                      ┌─────▼─────┐                                  │
│                      │  API.ts   │                                  │
│                      │  (Axios)  │                                  │
│                      └─────┬─────┘                                  │
└────────────────────────────┼─────────────────────────────────────────┘
                             │ HTTP/REST
┌────────────────────────────▼─────────────────────────────────────────┐
│                       BACKEND (FastAPI)                              │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                      API ROUTES                               │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌────────┐ │   │
│  │  │ /strategies │ │ /evolution  │ │   /trades   │ │/market │ │   │
│  │  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘ └───┬────┘ │   │
│  └─────────┼───────────────┼───────────────┼────────────┼──────┘   │
│            └───────────────┴───────────────┴────────────┘           │
│                                  │                                   │
│  ┌───────────────────────────────▼─────────────────────────────┐   │
│  │                        SERVICES LAYER                        │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │   │
│  │  │  Evolution   │  │  Backtest    │  │   Fastino    │       │   │
│  │  │   Service    │  │   Service    │  │   Service    │       │   │
│  │  │ ┌──────────┐ │  │              │  │              │       │   │
│  │  │ │Genetic   │ │  │              │  │              │       │   │
│  │  │ │Algorithm │ │  │              │  │              │       │   │
│  │  │ └──────────┘ │  │              │  │              │       │   │
│  │  └──────────────┘  └──────────────┘  └──────┬───────┘       │   │
│  │                                              │               │   │
│  │  ┌──────────────┐                     ┌──────▼───────┐       │   │
│  │  │   LinkUp     │                     │   In-Memory  │       │   │
│  │  │   Service    │                     │   Storage    │       │   │
│  │  └──────────────┘                     └──────────────┘       │   │
│  └──────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
                             │
                             │ External APIs
    ┌────────────────────────┴────────────────────────┐
    │                        │                        │
┌───▼────┐            ┌──────▼──────┐         ┌──────▼──────┐
│Fastino │            │   LinkUp    │         │  Raindrop   │
│  API   │            │     API     │         │     API     │
│        │            │             │         │  (Future)   │
│Stage 3 │            │  Real-time  │         │             │
│Search  │            │    News     │         │   SmartSQL  │
└────────┘            └─────────────┘         │   Queues    │
                                              └─────────────┘
```

## Three Evolution Loops - Detailed Flow

### Loop 1: Quantitative Optimization

```
┌─────────────────────────────────────────────────────────────┐
│          LOOP 1: QUANTITATIVE OPTIMIZATION                  │
└─────────────────────────────────────────────────────────────┘

Start: Parent Strategy
         │
         ▼
┌─────────────────────┐
│ Generate Variants   │  ← Mutation & Crossover
│ (Population = 10)   │
└──────────┬──────────┘
           │
           ▼
    ┌──────────────┐
    │ For each     │
    │ variant:     │
    └──────┬───────┘
           │
           ▼
    ┌──────────────────┐
    │ Run Backtest     │  ← Synthetic Market Data
    │ - MA Crossover   │  ← 365 days of trading
    │ - Stop Loss/TP   │
    │ - Position Sizing│
    └──────┬───────────┘
           │
           ▼
    ┌──────────────────┐
    │ Calculate Metrics│
    │ - Sharpe Ratio   │  ← Primary fitness metric
    │ - Total Return   │
    │ - Win Rate       │
    │ - Max Drawdown   │
    └──────┬───────────┘
           │
           ▼
    ┌──────────────────┐
    │ Select Best      │  ← Weighted scoring
    │ Variant          │
    └──────┬───────────┘
           │
           ▼
    Repeat for N generations
           │
           ▼
    Best Evolved Strategy
```

**Key Parameters Evolved:**
- `short_window`: MA short period (5-20)
- `long_window`: MA long period (20-100)
- `stop_loss`: Risk limit (1-10%)
- `take_profit`: Target profit (2-15%)
- `position_size`: Capital allocation (5-30%)

### Loop 2: Behavioral Learning

```
┌─────────────────────────────────────────────────────────────┐
│            LOOP 2: BEHAVIORAL LEARNING                      │
└─────────────────────────────────────────────────────────────┘

User Makes Trade
         │
         ▼
┌─────────────────────┐
│ Ingest to Fastino   │
│ - Symbol            │
│ - Type (buy/sell)   │
│ - Quantity          │
│ - Price             │
│ - Source            │  ← Strategy vs User Override
│ - Reasoning         │
│ - P&L               │
└──────────┬──────────┘
           │
           ▼
┌──────────────────────┐
│ Fastino Stage 3      │  ← Agentic Search
│ Pattern Discovery    │
│                      │
│ Queries:             │
│ - What patterns in   │
│   successful trades? │
│ - User's unique edge?│
│ - Risk tolerance?    │
│ - Emotional triggers?│
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Extract Insights     │
│ - Risk Tolerance     │  ← 0-1 scale
│ - Trading Edge       │  ← Text description
│ - Override Patterns  │
│ - Holding Preferences│
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Personalize Strategy │
│ - Adjust position    │
│   size based on risk │
│ - Modify stop/profit │
│   based on patterns  │
│ - Incorporate edge   │
└──────────┬───────────┘
           │
           ▼
    Personalized Strategy
```

**What Fastino Learns:**
- When user overrides the algorithm (and why)
- Risk tolerance from position sizing patterns
- Preferred holding periods
- Emotional triggers (FOMO, panic selling)
- Market conditions when user is most successful

### Loop 3: Contextual Intelligence

```
┌─────────────────────────────────────────────────────────────┐
│          LOOP 3: CONTEXTUAL INTELLIGENCE                    │
└─────────────────────────────────────────────────────────────┘

Strategy Considers Trade
         │
         ▼
┌─────────────────────┐
│ LinkUp: Search News │
│ Query: "{symbol}    │
│        stock news"  │
└──────────┬──────────┘
           │
           ▼
┌──────────────────────┐
│ Get 10+ News Items   │
│ - Title              │
│ - Summary            │
│ - URL                │
│ - Published Date     │
│ - Relevance Score    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Analyze Sentiment    │
│ Count:               │
│ - Positive keywords  │  ← "bullish", "gains"
│ - Negative keywords  │  ← "bearish", "losses"
│ Calculate Score:     │
│ -1 (bearish) to      │
│ +1 (bullish)         │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Check Earnings       │
│ Search: "{symbol}    │
│         earnings"    │
│ Detect upcoming/     │
│ recent events        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Build Market Context │
│ - Current sentiment  │
│ - News summary       │
│ - Earnings proximity │
│ - Volatility         │
│ - Trend direction    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Enhance Decision     │
│ - Reduce position in │
│   high volatility    │
│ - Avoid trades near  │
│   earnings           │
│ - Confirm with       │
│   sentiment          │
└──────────┬───────────┘
           │
           ▼
    Context-Aware Decision
```

**Market Factors Considered:**
- Real-time news sentiment
- Earnings announcements (upcoming/recent)
- Macro economic events
- Sector trends
- Volatility regime

## Data Models

### Strategy Model

```python
class Strategy:
    id: str                    # Unique identifier
    name: str                  # Human-readable name
    description: str           # What this strategy does
    params: StrategyParams     # Configurable parameters
    metrics: BacktestMetrics   # Performance metrics
    generation: int            # Evolution generation (0 = base)
    parent_id: str            # ID of parent strategy
    created_at: datetime       # When created
    is_active: bool           # Currently active?
```

### Trade Model

```python
class Trade:
    id: str
    symbol: str
    trade_type: "buy" | "sell"
    quantity: float
    price: float
    timestamp: datetime
    source: "strategy" | "user_override" | "user_manual"
    strategy_id: str
    user_reasoning: str       # Why user made this decision
    pnl: float               # Profit/loss
```

## Performance Metrics Explained

### Sharpe Ratio
```
Sharpe Ratio = (Mean Return - Risk Free Rate) / Std Dev of Returns
```
- **Higher is better** (>2.0 is excellent)
- Risk-adjusted performance
- Primary metric for strategy selection

### Total Return
```
Total Return = (Final Value - Initial Value) / Initial Value
```
- **Percentage gain/loss**
- Raw performance metric

### Win Rate
```
Win Rate = Winning Trades / Total Trades
```
- **Percentage of profitable trades**
- >50% means more wins than losses

### Max Drawdown
```
Max Drawdown = Max(Peak - Trough) / Peak
```
- **Largest loss from peak**
- Risk metric (lower is better)

## API Architecture

### RESTful Design

All endpoints follow REST principles:
- `GET` - Retrieve data
- `POST` - Create or trigger actions
- `PUT` - Update (not used in MVP)
- `DELETE` - Remove (not used in MVP)

### Response Format

Success:
```json
{
  "data": { ... },
  "status": "success"
}
```

Error:
```json
{
  "detail": "Error message",
  "status": "error"
}
```

## Technology Stack Details

### Backend
- **FastAPI** - Modern, fast Python web framework
- **Pydantic** - Data validation and settings
- **NumPy** - Numerical computations
- **Pandas** - Data manipulation
- **HTTPx** - Async HTTP client for external APIs

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool (fast HMR)
- **TailwindCSS** - Utility-first CSS
- **Recharts** - Data visualization
- **Axios** - HTTP client

### External Services
- **Fastino AI** - Behavioral learning platform
- **LinkUp** - Real-time market intelligence
- **Raindrop** - Cloud infrastructure (future)

## Deployment Architecture (Future)

```
┌─────────────────────────────────────────────────────┐
│                  Raindrop Cloud                      │
│                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────┐  │
│  │   Frontend   │  │   Backend    │  │SmartSQL  │  │
│  │   (Static)   │  │   (FastAPI)  │  │  (DB)    │  │
│  └──────────────┘  └──────────────┘  └──────────┘  │
│                                                      │
│  ┌──────────────────────────────────────────────┐  │
│  │           Raindrop Queues                     │  │
│  │  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐     │  │
│  │  │Back  │  │Back  │  │Back  │  │Back  │     │  │
│  │  │test 1│  │test 2│  │test 3│  │test 4│ ... │  │
│  │  └──────┘  └──────┘  └──────┘  └──────┘     │  │
│  │      Parallel backtesting of variants         │  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
│  ┌──────────────────────────────────────────────┐  │
│  │           Raindrop Observers                  │  │
│  │  Monitor strategy performance                 │  │
│  │  Alert on significant changes                 │  │
│  └──────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Security Considerations

### API Keys
- Stored in `.env` (never committed)
- Server-side only (never exposed to frontend)
- Rotated regularly

### Data Privacy
- User trade data encrypted at rest
- HTTPS in production
- No PII collected

### Rate Limiting
- API calls throttled
- Graceful degradation if limits hit

## Scalability

### Current (MVP)
- In-memory storage
- Single-threaded backtesting
- Sequential evolution

### Future (Production)
- **SmartSQL** for persistent storage
- **Raindrop Queues** for parallel backtesting
- **Raindrop Tasks** for distributed evolution
- **Caching** for API responses
- **CDN** for frontend assets

---

## Code Quality

- **Type Safety:** TypeScript frontend, Pydantic backend
- **Separation of Concerns:** Services, models, API routes separated
- **Error Handling:** Try-catch blocks, graceful degradation
- **Documentation:** Docstrings, comments, README files
- **Clean Code:** Meaningful names, single responsibility

---

Built for the Self-Evolving Agents Hackathon 🚀
