# 🚀 StrategyEvolve - Self-Optimizing Trading Strategy Agent

**A self-evolving AI trading agent that learns from quantitative optimization, user behavior, and real-time market intelligence.**

Built for the [Self-Evolving Agents Hackathon](https://luma.com/agentshack) using LiquidMetal Raindrop, Fastino AI, and LinkUp, FreePik.

---

## 🎯 Project Vision

Most trading bots use static rules and fixed parameters. **StrategyEvolve** is different:

- 🧠 **Learns YOUR unique trading edge** from your decisions and outcomes
- 📊 **Optimizes strategies** through continuous backtesting and evolution
- 🌐 **Stays current** with real-time market news and context
- 🔄 **Self-improves** through three independent evolution loops

## 🏗️ Architecture

### Three Evolution Loops

```
┌─────────────────────────────────────────────────────────────┐
│                  EVOLUTION LOOPS                             │
├─────────────────────────────────────────────────────────────┤
│  Loop 1: Quantitative Optimization (Raindrop)               │
│  • Generate strategy variants                                │
│  • Parallel backtesting                                      │
│  • Performance metrics & selection                           │
│                                                              │
│  Loop 2: Behavioral Learning (Fastino)                      │
│  • Ingest user trades & decisions                           │
│  • Stage 3 agentic search discovers patterns                │
│  • Learn user's unique trading edge                         │
│                                                              │
│  Loop 3: Contextual Intelligence (LinkUp)                   │
│  • Real-time market news & sentiment                        │
│  • Earnings & macro event detection                         │
│  • Context-aware decision making                            │
└─────────────────────────────────────────────────────────────┘
```

### Tech Stack

**Frontend:**
- React 18 + TypeScript
- Vite for blazing fast dev experience
- TailwindCSS for modern UI
- Recharts for data visualization
- Zustand for state management

**Backend:**
- Python + FastAPI
- PostgreSQL (via Raindrop SmartSQL)

**AI/ML Platforms:**
- [Raindrop](https://docs.liquidmetal.ai/) - Infrastructure, deployment, task orchestration
- [Fastino](https://fastino.ai/) - User behavioral learning & personalization
- [LinkUp](https://linkup.so/) - Real-time market intelligence
- [FreePik](https://www.freepik.com/) - 
---

## 🌟 Key Features

### 1. **Strategy Optimization Engine**
- Genetic algorithm-based parameter tuning
- Parallel backtesting via Raindrop Queues
- Performance metrics: Sharpe ratio, returns, drawdown, win rate

### 2. **Behavioral Learning System**
- Captures user trades, overrides, and reasoning
- Fastino Stage 3 discovers non-obvious patterns
- Learns user's emotional triggers and risk tolerance

### 3. **Market Intelligence Layer**
- Real-time news and sentiment via LinkUp
- Earnings and macro event detection
- Context-aware signal enhancement

### 4. **Hybrid Strategy Synthesis**
- Combines quantitative optimization with user behavioral patterns
- Blends systematic signals with human intuition
- Adaptive position sizing based on learned preferences

### 5. **Evolution Dashboard**
- Real-time visualization of strategy evolution
- Performance metrics over time
- User behavioral insights
- Market context integration

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn
- LiquidMetal API Key ([Get one here](https://liquidmetal.run))
- Fastino API Key ([Get one here](https://fastino.ai))
- LinkUp API Key ([Get one here](https://linkup.so))

### Installation

```bash
# Run automated setup
chmod +x setup.sh
./setup.sh

# Add your API keys to .env
# Copy .env.example to .env and fill in your keys
```

### Running the Application

**Terminal 1 - Start Backend:**
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python run.py
```

**Terminal 2 - Start Frontend:**
```bash
cd frontend
npm run dev
```

**Open:** http://localhost:5173

### First Steps

1. Click "Initialize Base Strategy" on the Dashboard
2. Navigate to the Evolution page
3. Click "Trigger Full Evolution" to see all three loops in action
4. Watch your strategy improve in real-time!

---

## 📖 Documentation

- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed setup and usage instructions
- **[DEMO_SCRIPT.md](DEMO_SCRIPT.md)** - 5-minute presentation guide
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Technical implementation details
- **API Docs:** http://localhost:8000/docs (when backend is running)

---

## 🏆 Hackathon Advantages

### 1. **True Self-Evolution**
- Not just memory - actual strategy improvement
- Three independent learning loops
- Quantifiable metrics showing evolution

### 2. **Perfect Platform Utilization**
- **Raindrop**: Tasks, Queues, SmartSQL, Observers, deployment
- **Fastino**: Register, ingest, Stage 3, query, chunks - all features used meaningfully
- **LinkUp**: Real-time intelligence, structured output, sourced answers

### 3. **Novel Approach**
- First to combine quant optimization + behavioral learning + real-time context
- Goes beyond typical "chatbot with memory"
- Shows deep understanding of each platform's strengths

### 4. **Compelling Demo**
- Clear before/after metrics
- Live evolution visible in real-time
- Relatable use case (trading)
- Professional UI

---

## 📚 Resources

- [Raindrop Documentation](https://docs.liquidmetal.ai/)
- [Fastino Documentation](https://fastino.ai/docs/overview)
- [LinkUp API Reference](https://docs.linkup.so/)
- [Hackathon Details](https://luma.com/agentshack)

---

## 📝 License

MIT License

---

## 🎉 Team

Built with ❤️ for the Self-Evolving Agents Hackathon

**Let's show the world what true self-evolving agents can do!**

