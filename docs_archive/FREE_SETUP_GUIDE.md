# 🆓 100% FREE Setup Guide

## No-Cost AI Research Hub Setup

This guide shows you how to run the Agentic Research Hub **completely FREE** with zero ongoing costs.

---

## 🎯 Recommended: Ollama (100% Free, Unlimited)

### Why Ollama?
- ✅ **100% Free** - No API keys, no limits, no costs
- ✅ **Runs Locally** - Your data stays private
- ✅ **Fast** - No network latency
- ✅ **Unlimited** - Use as much as you want
- ✅ **Multiple Models** - Llama, Mistral, Phi, etc.

### Setup Steps (5 minutes)

#### 1. Install Ollama

**Windows:**
```powershell
# Download installer from:
https://ollama.ai/download

# Or use winget:
winget install Ollama.Ollama
```

**Mac:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

#### 2. Download a Model

```bash
# Recommended: Llama 3.2 (3B - fast, good quality)
ollama pull llama3.2

# Or choose others:
ollama pull mistral        # 7B model
ollama pull phi3           # 3.8B, efficient
ollama pull llama3.1:70b   # Powerful (requires 40GB RAM)
```

#### 3. Test It

```bash
ollama run llama3.2
# Type: "Hello, how are you?"
# Press Ctrl+D to exit
```

#### 4. Configure the Project

```bash
# Copy free config
cp .env.free .env

# Edit .env and set:
USE_OLLAMA=true
OLLAMA_MODEL=llama3.2
```

#### 5. Run!

```bash
python demos/policy_brief_demo.py
```

**That's it! You're running 100% free AI research!** 🎉

---

## 🌩️ Alternative: Groq (Free Cloud API)

If you don't want to run locally, Groq offers a **generous free tier**.

### Features
- ✅ **Free Tier**: 14,400 requests/day
- ✅ **Very Fast**: Fastest inference available
- ✅ **Cloud-based**: No local resources needed
- ✅ **Llama 3.1 70B**: Powerful models

### Setup Steps (2 minutes)

#### 1. Get Free API Key

1. Visit: https://console.groq.com/
2. Sign up (free)
3. Create API key
4. Copy key: `gsk_xxxxxxxxxxxxx`

#### 2. Configure

```bash
# Edit .env
USE_OLLAMA=false
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=llama-3.1-70b-versatile
```

#### 3. Run

```bash
python demos/policy_brief_demo.py
```

**Free limits:** 14,400 requests/day = ~10 research tasks/day

---

## 🌟 Alternative: Google Gemini (Free Tier)

Google's Gemini also has a free tier.

### Features
- ✅ **Free Tier**: 60 requests/minute
- ✅ **Multimodal**: Can process images
- ✅ **Good quality**: Similar to GPT-3.5

### Setup Steps

#### 1. Get Free API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Create API key
3. Copy key

#### 2. Configure

```bash
# Edit .env
USE_OLLAMA=false
GOOGLE_API_KEY=your_key_here
GEMINI_MODEL=gemini-1.5-flash
```

#### 3. Install SDK

```bash
pip install google-generativeai
```

#### 4. Run

```bash
python demos/policy_brief_demo.py
```

---

## 🤗 Alternative: HuggingFace (Free Inference)

Use HuggingFace's free inference API.

### Setup Steps

#### 1. Get Free Token

1. Visit: https://huggingface.co/settings/tokens
2. Create token (read access)
3. Copy token

#### 2. Configure

```bash
# Edit .env
USE_OLLAMA=false
HUGGINGFACE_TOKEN=hf_your_token_here
HF_MODEL=meta-llama/Llama-3.2-3B-Instruct
```

#### 3. Install

```bash
pip install huggingface-hub
```

---

## 📊 Comparison Table

| Provider | Cost | Speed | Quality | Limits | Privacy |
|----------|------|-------|---------|--------|---------|
| **Ollama** | FREE | Fast | Good | None | 100% Private |
| **Groq** | FREE | Very Fast | Excellent | 14k req/day | Cloud |
| **Gemini** | FREE | Moderate | Good | 60 req/min | Cloud |
| **HuggingFace** | FREE | Slow | Variable | Rate limits | Cloud |

### Our Recommendation

```
🥇 Best Overall: Ollama (local, unlimited, private)
🥈 Best Cloud: Groq (fast, generous limits)
🥉 Best Alternative: Google Gemini (reliable)
```

---

## 🎯 Complete Free Stack

All these services are also FREE:

### Storage
- ✅ **ChromaDB** - Local vector database (FREE)
- ✅ **Local Files** - JSON/JSONL storage (FREE)

### Web Tools
- ✅ **Beautiful Soup** - Web scraping (FREE)
- ✅ **Requests** - HTTP client (FREE)

### Visualization
- ✅ **Matplotlib** - Charts (FREE)
- ✅ **Plotly** - Interactive plots (FREE)

### Email
- ✅ **Gmail SMTP** - Send emails (FREE)
  - 500 emails/day limit
  - Use app password (not your Gmail password)

---

## 🚀 Quick Start Commands

### Ollama Setup
```bash
# Install Ollama
winget install Ollama.Ollama

# Download model
ollama pull llama3.2

# Configure
cp .env.free .env
# Edit: USE_OLLAMA=true

# Run
python demos/policy_brief_demo.py
```

### Groq Setup
```bash
# Get key from https://console.groq.com/

# Configure
cp .env.free .env
# Add: GROQ_API_KEY=gsk_your_key

# Run
python demos/policy_brief_demo.py
```

---

## 💰 Cost Comparison

| Setup | Initial Cost | Monthly Cost | Per Research Task |
|-------|--------------|--------------|-------------------|
| **Ollama (Local)** | $0 | $0 | $0 |
| **Groq (Cloud)** | $0 | $0 | $0 (free tier) |
| **OpenAI GPT-4** | $5 | $20-100 | $0.50-2.00 |
| **Anthropic Claude** | $5 | $20-100 | $0.40-1.50 |

### Total Cost with Free Setup: **$0** 🎉

---

## 🎓 Performance Expectations

### Ollama (Local)

**Hardware Requirements:**
- **Llama 3.2 (3B)**: 4GB RAM, works on most laptops
- **Mistral (7B)**: 8GB RAM
- **Llama 3.1 (70B)**: 40GB RAM (workstation/server)

**Speed:**
- Llama 3.2: ~30 tokens/second (laptop)
- Mistral: ~20 tokens/second
- With GPU: 100+ tokens/second

**Quality:**
- Llama 3.2: Excellent for most tasks
- Comparable to GPT-3.5 Turbo
- Good enough for research, analysis, summarization

### Groq (Cloud)

**Speed:** 
- 300+ tokens/second (fastest available)

**Quality:**
- Llama 3.1 70B: Comparable to GPT-4

**Limits:**
- 14,400 requests/day
- ~600 requests/hour
- Enough for 10-20 research tasks/day

---

## 🔧 Troubleshooting

### Ollama Not Working?

```bash
# Check if running
curl http://localhost:11434/api/version

# Restart Ollama
# Windows: Restart from system tray
# Linux/Mac: ollama serve
```

### Groq Rate Limits?

```bash
# Free tier: 14,400/day
# If exceeded, wait 24 hours or:
# - Use Ollama (unlimited)
# - Create another account
```

### Slow Performance?

```bash
# Use smaller model
ollama pull llama3.2  # 3B, fast

# Or use Groq (cloud, very fast)
GROQ_API_KEY=gsk_your_key
```

---

## 📚 Resources

- **Ollama**: https://ollama.ai/
- **Groq**: https://console.groq.com/
- **Gemini**: https://makersuite.google.com/
- **HuggingFace**: https://huggingface.co/

---

## ✨ You're Ready!

With this setup, you can run **unlimited AI research** at **zero cost**!

```bash
# Start researching
python demos/policy_brief_demo.py

# Try custom goals
python -c "
from src.hub import ResearchHub
import asyncio

async def main():
    hub = ResearchHub()
    result = await hub.execute(
        goal='Research quantum computing breakthroughs in 2024'
    )
    print(result.artifact.content)

asyncio.run(main())
"
```

**Happy free researching!** 🚀
