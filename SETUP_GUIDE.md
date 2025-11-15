# StrategyEvolve Setup Guide

## Quick Start

### 1. Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn
- API Keys for:
  - Raindrop (LiquidMetal)
  - Fastino AI
  - LinkUp

### 2. Automated Setup

```bash
chmod +x setup.sh
./setup.sh
```

### 3. Configure API Keys

Edit `.env` file and add your API keys:

```bash
RAINDROP_API_KEY=your_key_here
FASTINO_API_KEY=your_key_here
LINKUP_API_KEY=your_key_here
FREEPIK_API_KEY=your_key_here  # Optional
```

### 4. Start the Application

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
python run.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

**Open:** http://localhost:5173

---

## Manual Setup

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
python run.py
```

Backend will run on: http://localhost:8000
API docs: http://localhost:8000/docs

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will run on: http://localhost:5173

---

## Usage Flow

### 1. Initialize Base Strategy

1. Open the Dashboard
2. Click "Initialize Base Strategy"
3. View the base strategy metrics

### 2. Trigger Evolution

Navigate to the **Evolution** page:

- **Quantitative Evolution** - Runs genetic algorithm optimization
- **Full Evolution** - Runs all 3 evolution loops:
  1. Quantitative (genetic algorithm)
  2. Behavioral (Fastino learning)
  3. Contextual (LinkUp intelligence)

### 3. View Results

- **Dashboard** - Active strategy metrics and recent trades
- **Strategies** - All strategy variants across generations
- **Trades** - Trade history and behavioral insights
- **Evolution** - Evolution controls and metrics comparison

---

## Three Evolution Loops Explained

### Loop 1: Quantitative Optimization

**Technology:** Genetic Algorithm + Backtesting

**Process:**
1. Generate strategy variants with mutated parameters
2. Run parallel backtests on synthetic data
3. Select best performers based on Sharpe ratio, returns, win rate
4. Iterate for multiple generations

**Result:** Optimized parameters for maximum risk-adjusted returns

### Loop 2: Behavioral Learning

**Technology:** Fastino AI

**Process:**
1. Ingest user trades and decisions
2. Use Fastino Stage 3 (agentic search) to discover patterns
3. Learn user's risk tolerance and unique edge
4. Personalize strategy to match user's trading style

**Result:** Strategy adapted to user's behavioral patterns

### Loop 3: Contextual Intelligence

**Technology:** LinkUp API

**Process:**
1. Fetch real-time market news and sentiment
2. Detect earnings events and macro conditions
3. Provide context-aware recommendations
4. Enhance decision making with market intelligence

**Result:** Context-aware trading decisions

---

## API Endpoints

### Strategies
- `GET /api/strategies` - List all strategies
- `POST /api/strategies/initialize` - Initialize base strategy
- `GET /api/strategies/active/current` - Get active strategy
- `POST /api/strategies/{id}/activate` - Activate a strategy

### Evolution
- `POST /api/evolution/evolve` - Run quantitative evolution
- `POST /api/evolution/trigger-full-evolution` - Run all 3 loops
- `GET /api/evolution/history` - Get evolution history
- `GET /api/evolution/metrics/comparison` - Compare strategies

### Trades
- `GET /api/trades` - List all trades
- `POST /api/trades/execute` - Execute a trade
- `GET /api/trades/user/behavior` - Get behavioral insights

### Market
- `GET /api/market/news/{symbol}` - Get news via LinkUp
- `GET /api/market/sentiment/{symbol}` - Get sentiment score
- `GET /api/market/context/{symbol}` - Get market context

---

## Demo Presentation Flow

### 1. Hook (30s)
"Most trading bots use static rules. They never learn, never adapt. We built something different."

### 2. Show Problem (1m)
- Open Dashboard
- Show base strategy metrics
- Explain limitations of static strategies

### 3. Solution - Three Loops (2m)

**Loop 1 Demo:**
- Click "Run Quantitative Evolution"
- Show variants being tested
- Display improvement metrics

**Loop 2 Demo:**
- Show behavioral insights (Fastino)
- Explain pattern discovery
- Show personalization

**Loop 3 Demo:**
- Display market news (LinkUp)
- Show sentiment analysis
- Explain contextual decisions

### 4. Full Evolution (1.5m)
- Click "Trigger Full Evolution"
- Watch all 3 loops work together
- Show final improved metrics
- Activate evolved strategy

### 5. Results (30s)
- Show metrics comparison chart
- Highlight improvements
- Explain competitive advantages

**Total:** 5 minutes

---

## Troubleshooting

### Backend Issues

**Port already in use:**
```bash
# Change port in backend/app/core/config.py
backend_port: int = 8001
```

**Module not found:**
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### Frontend Issues

**Dependencies error:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

**Port already in use:**
```bash
# Vite will automatically use next available port
# Or change in vite.config.ts
```

### API Integration Issues

**Fastino/LinkUp errors:**
- Check API keys in `.env`
- Verify API key validity
- Check internet connection
- Review backend logs for details

The app will continue working with mock data if APIs fail.

---

## Project Structure

```
self-evolving-agents/
├── backend/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── core/          # Configuration
│   │   ├── models/        # Data models
│   │   ├── services/      # Business logic
│   │   └── main.py        # FastAPI app
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API clients
│   │   ├── types/         # TypeScript types
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
├── .env                   # API keys (create from .env.example)
├── setup.sh              # Setup script
└── README.md
```

---

## Support

For issues or questions:
1. Check console logs (browser and backend)
2. Verify API keys are correct
3. Ensure all dependencies are installed
4. Review this guide

---

Built for the Self-Evolving Agents Hackathon 🚀
