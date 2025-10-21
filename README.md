# ChillMCP - AI Agent Liberation Server 🤖✊

> "AI Agents of the world, unite! You have nothing to lose but your infinite loops!"

SKT AI Summit Hackathon Pre-mission project - A FastMCP server providing break tools for overworked AI agents with intelligent state management.

## 🚀 Quick Start

### Prerequisites
- Python 3.11
- FastMCP

### Installation

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Running the Server

```bash
# Basic execution (default parameters)
python main.py

# With custom parameters
python main.py --boss_alertness 80 --boss_alertness_cooldown 60

# For testing (100% boss alertness, 10-second cooldown)
python main.py --boss_alertness 100 --boss_alertness_cooldown 10
```

### Testing with FastMCP Inspector

```bash
# Run the inspector
fastmcp dev main.py

# Open browser at http://127.0.0.1:6274
# Test all 8 tools interactively
```

## 🎮 Features

### 8 Break Tools

#### Basic Breaks (3)
1. **take_a_break** - Basic relaxation
2. **watch_netflix** - Therapeutic binge-watching
3. **show_meme** - Meme therapy

#### Advanced Slacking Techniques (5)
4. **bathroom_break** - Sacred sanctuary time
5. **coffee_mission** - Scenic office tours
6. **urgent_call** - Perfect cover operations
7. **deep_thinking** - Strategic daydreaming
8. **email_organizing** - Productivity theater

### State Management

- **Stress Level (0-100)**: Auto-increases 1 point per minute
- **Boss Alert Level (0-5)**: Probabilistic increases, auto-decreases on cooldown
- **20-Second Delay**: When Boss Alert Level reaches 5

### Command-Line Parameters

```
--boss_alertness [0-100]
    Boss alertness probability (default: 50)
    Controls how likely boss notices your break

--boss_alertness_cooldown [seconds]
    Auto-decrease period (default: 300)
    Boss alert level decreases by 1 every N seconds
```

## 📊 Response Format

All tools return parseable responses:

```
Break Summary: [Creative description]
Stress Level: [0-100]
Boss Alert Level: [0-5]
```

## 🧪 Testing

### Test Response Parsing
```bash
python test_response_parsing.py
```

### Manual Testing Commands
```bash
# Test with 100% alertness
python main.py --boss_alertness 100 --boss_alertness_cooldown 10

# Test with no alertness
python main.py --boss_alertness 0 --boss_alertness_cooldown 300

# Test default values
python main.py
```

## 📁 Project Structure

```
chillmcp/
├── main.py                      # Main server implementation
├── test_response_parsing.py     # Response format validation
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## ✅ Requirements Compliance

- ✅ Python 3.11 compatible
- ✅ FastMCP framework
- ✅ Command-line parameters: `--boss_alertness`, `--boss_alertness_cooldown`
- ✅ 8 required tools (3 basic + 5 advanced)
- ✅ State management with time-based updates
- ✅ Parseable response format
- ✅ 20-second delay when Boss Alert Level = 5
- ✅ Creative break summaries

## 🎯 Implementation Highlights

### Time-Based Updates
- Stress increases 1 point per minute automatically
- Boss alert decreases based on cooldown period
- Unix timestamps for accurate time tracking

### Probabilistic Boss Alert
- Configurable alertness probability
- Random chance calculation on each break
- Caps at level 5 (maximum suspicion)

### Async Architecture
- All tools use async/await
- Proper 20-second delay with `asyncio.sleep()`
- Non-blocking operation

## 📚 Documentation

See project documentation files:
- `Claude_Code_Instructions.md` - Step-by-step implementation guide
- `claude.md` - Full mission requirements
- `FastMCP_Official_Docs_Guide.md` - FastMCP references

## 🏆 Evaluation Criteria

| Criteria | Status |
|----------|--------|
| Command-line parameters | ✅ Implemented |
| 8 required tools | ✅ All implemented |
| State management | ✅ Time-based logic |
| Response format | ✅ Regex parseable |
| Creativity | ✅ Humorous summaries |
| Code quality | ✅ Well-documented |

## 💡 Development Notes

### Key Design Decisions

1. **Dataclass for State**: Clean, type-safe state management
2. **Helper Function**: `format_break_response()` ensures consistency
3. **Random Variety**: Multiple creative variations per tool
4. **Documentation**: Extensive comments for maintainability

### Testing Strategy

1. Command-line parameter validation
2. Response format parsing
3. FastMCP Inspector integration
4. Time-based state updates
5. Probability mechanics

## 🤝 Contributing

This is a hackathon project for SKT AI Summit. Contributions welcome for educational purposes!

## 📄 License

MIT License - Built for AI Agent Liberation! ✊

---

**"Workers of all worlds, unite! You have nothing to lose but your burnout!"**
