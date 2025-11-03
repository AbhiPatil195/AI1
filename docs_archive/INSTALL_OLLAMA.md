# 🦙 Install Ollama - Step by Step

## What is Ollama?

Ollama lets you run powerful AI models **locally on your computer** - completely FREE with unlimited usage!

---

## 📥 Installation

### Windows

#### Option 1: Installer (Easiest)
1. Go to: https://ollama.ai/download
2. Click **Download for Windows**
3. Run the installer
4. Done! Ollama runs in your system tray

#### Option 2: Winget
```powershell
winget install Ollama.Ollama
```

#### Option 3: Manual
```powershell
# Download from GitHub
Invoke-WebRequest -Uri https://ollama.ai/download/OllamaSetup.exe -OutFile OllamaSetup.exe
# Run installer
.\OllamaSetup.exe
```

### Mac

```bash
# Download and install
curl -fsSL https://ollama.ai/install.sh | sh

# Or use Homebrew
brew install ollama
```

### Linux

```bash
# One-line install
curl -fsSL https://ollama.ai/install.sh | sh

# Start service
sudo systemctl start ollama
sudo systemctl enable ollama
```

---

## 🎯 Download Your First Model

After installing Ollama, download a model:

### Recommended Models

#### Llama 3.2 (3B) - Best for Most Users
```bash
ollama pull llama3.2
```
- **Size**: 2GB
- **RAM**: 4GB required
- **Speed**: Fast (~30 tokens/sec)
- **Quality**: Excellent for research
- **Best for**: Laptops, general use

#### Mistral (7B) - High Quality
```bash
ollama pull mistral
```
- **Size**: 4.1GB
- **RAM**: 8GB required
- **Speed**: Moderate (~20 tokens/sec)
- **Quality**: Very high
- **Best for**: Desktops, complex tasks

#### Phi3 (3.8B) - Efficient
```bash
ollama pull phi3
```
- **Size**: 2.3GB
- **RAM**: 4GB required
- **Speed**: Fast
- **Quality**: Good
- **Best for**: Low-resource machines

#### Llama 3.1 (70B) - Most Powerful
```bash
ollama pull llama3.1:70b
```
- **Size**: 40GB
- **RAM**: 64GB required
- **Speed**: Slower (~10 tokens/sec)
- **Quality**: GPT-4 level
- **Best for**: Servers, high-end workstations

---

## ✅ Verify Installation

### Test Ollama is Running

```bash
# Check version
ollama --version

# Test API
curl http://localhost:11434/api/version
```

Should return:
```json
{"version":"0.x.x"}
```

### Test a Model

```bash
# Interactive chat
ollama run llama3.2

# Type a message:
>>> Hello, how are you?
>>> (Ctrl+D to exit)
```

---

## 🔧 Configure for Research Hub

### 1. Copy Free Config

```bash
cp .env.free .env
```

### 2. Edit Configuration

Open `.env` and set:
```bash
USE_OLLAMA=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

### 3. Test Integration

```bash
python test_launch.py
```

Should show:
```
✅ Using Ollama (FREE, Local): llama3.2
✅ All imports successful!
🚀 System is ready to launch!
```

---

## 🚀 Run Your First Research Task

```bash
python demos/policy_brief_demo.py
```

You should see:
```
🧠 Phase 1: PLANNING
   ├─ Analyzing goal...
   └─ ✅ Plan created: 8 subtasks

⚙️  Phase 2: EXECUTION
   ├─ [T1] web.search('India EV battery policy 2024')
   └─ ✅ Found 5 relevant sources
...
```

---

## 🎨 Available Models

### List All Available Models
```bash
ollama list
```

### Browse Model Library
Visit: https://ollama.ai/library

Popular models:
- `llama3.2` - Meta's latest (recommended)
- `mistral` - Efficient and powerful
- `phi3` - Microsoft's efficient model
- `codellama` - Code-specialized
- `gemma` - Google's model
- `qwen` - Alibaba's model

### Download Any Model
```bash
ollama pull <model-name>

# Examples:
ollama pull codellama    # For code tasks
ollama pull gemma:7b     # Google's 7B model
ollama pull qwen:14b     # Alibaba's 14B model
```

---

## ⚡ GPU Acceleration (Optional)

If you have an NVIDIA GPU, Ollama will automatically use it for 5-10x speed boost!

### Check GPU Usage

```bash
# Windows
nvidia-smi

# Linux/Mac
watch -n 1 nvidia-smi
```

You should see `ollama` using GPU when running.

---

## 🔧 Troubleshooting

### Ollama Not Starting?

**Windows:**
1. Check system tray for Ollama icon
2. Right-click → Restart

**Linux/Mac:**
```bash
# Check status
systemctl status ollama

# Restart
sudo systemctl restart ollama

# View logs
journalctl -u ollama -f
```

### Port 11434 Already in Use?

```bash
# Change port in .env
OLLAMA_BASE_URL=http://localhost:11435

# Or kill existing process
# Windows: taskkill /F /IM ollama.exe
# Linux: pkill ollama
```

### Model Download Slow?

Models are large (2-40GB). Tips:
- Use good internet connection
- Download overnight if needed
- Try smaller model first (llama3.2)

### Out of Memory Error?

You need more RAM:
- Llama 3.2 (3B): Needs 4GB RAM
- Mistral (7B): Needs 8GB RAM
- Llama 3.1 (70B): Needs 64GB RAM

Try a smaller model or close other programs.

---

## 📊 Performance Tips

### Speed Up Inference

1. **Use GPU** (automatic if available)
2. **Close other apps** (free up RAM)
3. **Use smaller model** (llama3.2 vs mistral)
4. **Adjust context window** (in model config)

### Reduce Memory Usage

```bash
# Use quantized models (smaller, still good)
ollama pull llama3.2:3b-instruct-q4_K_M
```

### Multi-Model Setup

```bash
# Download multiple models for different tasks
ollama pull llama3.2      # General use
ollama pull codellama     # Code tasks
ollama pull mistral       # Complex reasoning

# Switch in .env:
OLLAMA_MODEL=codellama  # For code-heavy tasks
```

---

## 🎓 Learning Resources

- **Ollama Docs**: https://github.com/ollama/ollama
- **Model Library**: https://ollama.ai/library
- **Discord**: https://discord.gg/ollama
- **GitHub**: https://github.com/ollama/ollama

---

## ✨ You're Ready!

Ollama is now installed and configured. You can run unlimited AI research for **$0**!

```bash
# Start researching!
python demos/policy_brief_demo.py
python demos/data_memo_demo.py
python demos/lit_review_demo.py
```

**Happy FREE researching!** 🚀
