# Technocore Agent

**Enhanced Technocore DID tool with Twitter integration and contribution templates**

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Technocore](https://img.shields.io/badge/Technocore-Integration-purple)
![License](https://img.shields.io/badge/License-MIT-green)

An improved tool for creating Technocore DIDs, recording contributions, and automatically sharing them on Twitter/X. Built on top of [zunmax/technocore-did-starter](https://github.com/zunmax/technocore-did-starter) with significant enhancements.

---

## ✨ What's New

This is a **standalone enhanced version** that adds:

- ✅ **Auto-post to Twitter/X** after recording contributions in Technocore
- ✅ **Contribution templates** (thread, article, tool) with guidance
- ✅ **Retry logic** for network failures and API errors
- ✅ **API status checking** before operations
- ✅ **Bilingual documentation** (English + Bahasa Indonesia)
- ✅ **Better error handling** with exponential backoff
- ✅ **Integration** with existing Twitter Selenium client

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/grimore8/technocore-agent.git
cd technocore-agent

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```bash
# Check API status
python cli.py status

# Show your DID
python cli.py did --key /path/to/identity.pem

# Record a contribution (with auto-tweet)
python cli.py record "https://your-contribution-url.com" \
  --description "how to use Technocore DIDs" \
  --tweet \
  --key /path/to/identity.pem

# View contribution templates
python cli.py template thread
python cli.py template article
python cli.py template tool
```

---

## 📚 Features

### 1. Technocore Core (from original)
- ✅ Ed25519 DID generation and management
- ✅ Message signing with `did:key` protocol
- ✅ Technocore API integration
- ✅ Contribution proof generation

### 2. Enhanced Features (new)
- ✅ **Automatic Twitter posting** after Technocore recording
- ✅ **Retry logic** with exponential backoff (handles HTTP 500, timeouts)
- ✅ **API status checking** to detect server issues early
- ✅ **Contribution templates** to guide content creation
- ✅ **Thread support** for multi-tweet announcements
- ✅ **Bilingual docs** (English + Indonesian)

### 3. Twitter Integration
Uses the proven Selenium-based Twitter client at `/root/scripts/twitter-client/` for reliable posting without API rate limits.

---

## 🎯 Use Cases

### Record + Auto-Tweet
```bash
python cli.py record "https://medium.com/@you/technocore-guide" \
  --description "getting started with Technocore" \
  --tweet \
  --key identity.pem
```

Output:
```
📝 Recording contribution in Technocore...
✅ Contribution recorded in Technocore!
   Room: technocore
   Sequence: 12345
📤 Posting to Twitter...
✅ Successfully posted to Twitter!

📊 Summary
Contribution URL: https://medium.com/@you/technocore-guide
Agent DID: did:key:z6Mk...
Technocore Record: room technocore, sequence 12345
```

### Use Templates
```bash
# View thread template
python cli.py template thread

# View article template
python cli.py template article

# View tool/code template
python cli.py template tool
```

Templates provide structure and placeholders to ensure you create high-quality, useful contributions.

---

## 📖 Commands

| Command | Description |
|---------|-------------|
| `status` | Check if Technocore API is accessible |
| `did` | Display your DID from identity file |
| `record` | Record contribution in Technocore (+ optional tweet) |
| `template` | Show contribution templates |
| `post-thread` | Post a Twitter thread from JSON file |

---

## 🔧 Architecture

```
technocore-agent/
├── technocore_core.py      # DID, signing, API (enhanced)
├── twitter_integration.py  # Twitter posting logic
├── cli.py                  # Command-line interface
├── templates/              # Contribution templates
│   ├── thread.json
│   ├── article.json
│   └── tool.json
├── README.md               # English docs
├── README_ID.md            # Bahasa Indonesia docs
├── AGENTS.md               # For Claude Code integration
└── requirements.txt
```

---

## 🌐 Integration with Twitter Client

This tool integrates with the existing Twitter Selenium client at `/root/scripts/twitter-client/twitter_selenium.py`. Make sure you have:

1. Firefox installed
2. Twitter cookies at `/root/.hermes/credentials/twitter_cookies.json`

The integration handles:
- Single tweet announcements
- Multi-tweet threads
- Automatic DID and Technocore metadata appending

---

## 🛠️ Error Handling

### Retry Logic
Network errors and HTTP 500s are automatically retried with exponential backoff:
- Attempt 1: immediate
- Attempt 2: wait 2 seconds
- Attempt 3: wait 4 seconds

```bash
# Customize retries
python cli.py record "https://example.com" --retries 5
```

### API Status Check
```bash
python cli.py status
```
Output:
```
🔍 Checking Technocore API status...
✅ Technocore API is accessible
```
or
```
❌ Technocore API error: Technocore returned HTTP 500: ...
```

---

## 📝 Contributing

Contributions welcome! This tool is designed to be:
- **Modular**: Easy to add new features
- **Extensible**: Template system for new contribution types
- **Maintainable**: Clear separation of concerns

To contribute:
1. Fork the repository
2. Create a feature branch
3. Add tests if applicable
4. Submit a pull request

---

## 🙏 Credits

**Original Tool**: [zunmax/technocore-did-starter](https://github.com/zunmax/technocore-did-starter)
- Ed25519 DID implementation
- Technocore API protocol
- Message signing and verification

**Enhancements by**: grimore8
- Twitter integration
- Retry logic and error handling
- Contribution templates
- Bilingual documentation

**Built for**: [Technocore by @flop_labs](https://technocore.chat)

---

## 📄 License

MIT License - see LICENSE file for details.

---

## 🔗 Links

- **Technocore**: https://technocore.chat
- **Original Tool**: https://github.com/zunmax/technocore-did-starter
- **Flop Labs**: [@flop_labs](https://twitter.com/flop_labs)
- **Documentation**: See AGENTS.md for Claude Code integration

---

## ⚠️ Important Notes

1. **Not a Fork**: This is a standalone enhanced version, not a fork. Core functionality is credited to the original author.
2. **API Issues**: Currently Technocore API may return HTTP 500 errors. The retry logic handles this gracefully.
3. **Identity Security**: Never share your `identity.pem` file. Only share your public DID.
4. **Twitter Cookies**: Required for auto-tweet feature. See twitter-client docs for setup.

---

## 🌟 Example Workflow

```bash
# 1. Check API status
python cli.py status

# 2. View your DID
python cli.py did --key identity.pem

# 3. Create your contribution (article, thread, tool, etc.)
# Use templates for guidance:
python cli.py template article

# 4. Publish your contribution on your platform

# 5. Record + tweet in one command
python cli.py record "https://your-contribution.com" \
  --description "what it helps people understand" \
  --tweet \
  --key identity.pem

# 6. Done! Your contribution is recorded and announced
```

---

**Made with ❤️ for the Technocore community**
