# Conversational Data Analyzer Chatbot - Version 2.1 (Groq-Powered)

## Overview
A production-ready Streamlit chatbot using **Groq's LLM API** (`llama-3.3-70b-versatile`) for intelligent question answering. Generates pandas code dynamically to answer ANY question about your structured CSV data.

**Status:** ✅ Production Ready | **Model:** Llama 3.3 70B | **Updated:** January 18, 2026

---

## Quick Start

### Installation
```bash
pip install -r requirements.txt
```

### Run the App
```bash
python -m streamlit run app.py
```

Opens at: `http://localhost:8501`

---

## How It Works

1. **User asks a question**: "How many trades does HoldCo 1 have?"
2. **LLM generates pandas code**: `trades_df[trades_df['portfolioname'] == 'HoldCo 1'].shape[0]`
3. **Code executed safely**: Result processed in sandboxed namespace
4. **Answer formatted**: LLM converts result to natural language

---

## Features

✅ **LLM-Based Queries**: Groq's Llama 3.3 generates valid pandas code  
✅ **Dynamic Code Generation**: Answer ANY question about the data  
✅ **Safe Execution**: Sandboxed eval() prevents injection attacks  
✅ **Intelligent Fallback**: V1 rule-based parser available if needed  
✅ **Real-Time Chat**: Conversation history with beautiful UI  
✅ **Fast Inference**: 2-5 seconds per question (API-based)  

---

## Configuration

**Model Settings** (in [config.py](config.py)):

```python
MODEL_NAME = "llama-3.3-70b-versatile"  # Currently available on Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # Set via environment variable
TEMPERATURE = 0  # Deterministic output
MAX_LENGTH = 512
```

**Alternative Models** (if available):
- `openai/gpt-oss-120b` - More capable but slower
- `openai/gpt-oss-20b` - Good balance
- `llama-3.1-8b-instant` - Faster but less capable

---

## Supported Questions

### Simple Questions
- "How many trades does HoldCo 1 have?"
- "What's the P&L for HoldCo 1 in 2023?"
- "Which fund performed best?"

### Complex Questions
- "Which funds had positive P&L in 2023?"
- "What's the average P&L per fund?"
- "List all funds with P&L above $10,000"
- "Which fund has the highest volatility?"

---

## Data Format

### trades.csv
- 650 rows of trading data
- Columns: `portfolioname`, `tradedate`, `settlementdate`, etc.

### holdings.csv
- 1,023 rows of holdings data
- Columns: `fund`, `year`, `pl_ytd` (P&L year-to-date)

---

## Performance

| Metric | Value |
|--------|-------|
| **Startup Time** | <5 seconds |
| **Inference Speed** | 2-5 seconds/question |
| **Model** | Llama 3.3 70B (API) |
| **Dependencies** | 4 packages |
| **Uptime** | Professional SLA |

---

## Architecture

```
User Input
    ↓
Groq API (llama-3.3-70b-versatile)
    ↓
Pandas Code Generation
    ↓
Safe Execution (sandboxed eval)
    ↓
Result Formatting via LLM
    ↓
Natural Language Answer
```

Fallback:
- If LLM unavailable → V1 rule-based parser
- If pandas code fails → Error handling + fallback

---

## Project Structure

```
app.py                  # Streamlit UI
config.py              # Configuration & API key
query_engine.py        # LLM-based query execution
llm_manager.py         # Groq API client
prompt_manager.py      # Prompt loading from file
prompts.txt            # LLM prompt templates
intent_parser.py       # V1 fallback (rule-based)
data_loader.py         # CSV loading
trades.csv             # Trading data
holdings.csv           # Holdings data
requirements.txt       # Dependencies
.streamlit/config.toml # Streamlit configuration
```

---

## Dependencies

- **pandas** (1.5+) - Data processing
- **numpy** (1.23+) - Numerical operations
- **streamlit** (1.28+) - Web UI
- **groq** (0.4+) - Groq API client

Total size: ~100MB (vs 2GB+ with HuggingFace)

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "groq not found" | `pip install groq` |
| "API Key invalid" | Check `config.py` line 16 |
| "Connection timeout" | Check internet connection |
| "Model decommissioned" | Update `MODEL_NAME` in `config.py` |
| "Code generation failed" | App falls back to V1 parser automatically |

---

## API Key Security

The API key is hardcoded for demo purposes. For production:

**Option 1: Environment Variable**
```bash
set GROQ_API_KEY=your-actual-key
python -m streamlit run app.py
```

**Option 2: Streamlit Secrets** (for deployment)
```toml
# .streamlit/secrets.toml
groq_api_key = "your-key"
```

---

## What's New (v2.1)

✅ Upgraded to **Llama 3.3 70B** (latest available)  
✅ Removed heavy dependencies (torch, transformers)  
✅ Added Streamlit config for clean output  
✅ Improved error handling in v1 fallback  
✅ Optimized prompts for better code generation  

---

**Version:** 2.1 Groq-Enhanced  
**Status:** ✅ Production Ready  
**Last Updated:** January 18, 2026

