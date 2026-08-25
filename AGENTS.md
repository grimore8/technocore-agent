# AGENTS.md - Technocore Agent

This file provides context for Claude Code and other AI coding assistants working with the Technocore Agent codebase.

## Project Overview

**Technocore Agent** is an enhanced tool for Technocore DID management with Twitter integration. It extends the original `technocore-did-starter` by zunmax with automatic Twitter posting, retry logic, and contribution templates.

## Architecture

### Core Modules

1. **technocore_core.py** - Core DID and API functionality
   - Ed25519 key management
   - Message signing with did:key protocol
   - Technocore API integration with retry logic
   - Enhanced error handling with exponential backoff
   
2. **twitter_integration.py** - Twitter posting automation
   - Integrates with existing Selenium-based Twitter client
   - Single tweet and thread support
   - Automatic metadata appending (DID, room, sequence)
   
3. **cli.py** - Command-line interface
   - Main entry point for all operations
   - Command routing and argument parsing
   - User-facing feedback and error messages

4. **templates/** - Contribution templates
   - thread.json - Twitter thread structure
   - article.json - Article/blog post structure
   - tool.json - Tool/code project structure

## Key Design Decisions

### 1. Not a Fork
This is a standalone enhanced version that credits the original author but is clearly different:
- New features (Twitter integration, templates, retry logic)
- Different repository structure
- Bilingual documentation
- Enhanced error handling

### 2. Integration Pattern
Uses existing Twitter Selenium client at `/root/scripts/twitter-client/` rather than reimplementing:
- Reuses proven Selenium automation
- Avoids Twitter API rate limits
- Maintains separation of concerns

### 3. Retry Logic
Network operations use exponential backoff:
- Handles HTTP 500 errors from Technocore API
- Configurable retry attempts (default: 3)
- User feedback on retry attempts

### 4. Template System
JSON-based templates provide:
- Structured guidance for different contribution types
- Easy to extend with new templates
- Language-agnostic format

## Common Tasks

### Adding a New Command

1. Add command parser in `cli.py`:
```python
new_parser = subparsers.add_parser('newcmd', help='Description')
new_parser.add_argument('--arg', help='Argument help')
```

2. Add command handler:
```python
def cmd_newcmd(args):
    # Implementation
    return 0  # Success
```

3. Register in command routing:
```python
commands = {
    # ...
    'newcmd': cmd_newcmd,
}
```

### Adding a New Template

1. Create JSON file in `templates/`:
```json
{
  "name": "Template Name",
  "description": "What this template is for",
  "type": "template-type",
  "sections": {
    "section1": ["content", "lines"],
    "section2": ["more", "content"]
  },
  "instructions": [
    "Step 1",
    "Step 2"
  ]
}
```

2. Update template command choices in `cli.py`:
```python
template_parser.add_argument('template', 
    choices=['thread', 'article', 'tool', 'newtype'])
```

### Modifying Twitter Integration

The Twitter integration is in `twitter_integration.py` and uses the external client:
```python
from twitter_selenium import TwitterSeleniumClient
```

To modify posting behavior:
1. Edit `TwitterPoster.post_contribution_announcement()` for single tweets
2. Edit `TwitterPoster.post_contribution_thread()` for threads
3. Test with the Twitter client separately first

## Error Handling

### Error Types

- `IdentityError` - Identity file or passphrase issues
- `ProtocolError` - Invalid input or protocol violations
- `NetworkError` - API communication failures

### Retry Logic

Network errors in `post_signed_message()` use exponential backoff:
- Attempt 1: immediate
- Attempt 2: 2 second delay
- Attempt 3: 4 second delay

Users can configure via `--retries` flag.

## Testing

### Manual Testing

```bash
# Test API connectivity
python cli.py status

# Test DID display (requires identity.pem)
python cli.py did --key /path/to/identity.pem

# Test templates
python cli.py template thread
python cli.py template article
python cli.py template tool

# Test recording (without tweet)
python cli.py record "https://test.com" --description "test" --no-tweet
```

### Integration Testing

To test Twitter integration:
1. Ensure Twitter cookies are at `/root/.hermes/credentials/twitter_cookies.json`
2. Test Twitter client separately:
   ```bash
   cd /root/scripts/twitter-client
   python twitter_selenium.py
   ```
3. Then test with `--tweet` flag

## Dependencies

Required Python packages (requirements.txt):
- cryptography>=48.0.0 - Ed25519 key operations
- selenium>=4.0.0 - Twitter automation (via external client)

External dependencies:
- Firefox browser (for Selenium)
- Twitter cookies file

## File Structure

```
/root/scripts/technocore-agent/
├── technocore_core.py      # Core DID/API module
├── twitter_integration.py  # Twitter posting module
├── cli.py                  # CLI entry point
├── templates/
│   ├── thread.json         # Thread template
│   ├── article.json        # Article template
│   └── tool.json           # Tool template
├── README.md               # English documentation
├── README_ID.md            # Indonesian documentation
├── AGENTS.md               # This file
├── requirements.txt        # Python dependencies
└── LICENSE                 # MIT license

External integration:
/root/scripts/twitter-client/
└── twitter_selenium.py     # Twitter Selenium client
```

## Known Issues

1. **Technocore API HTTP 500**: The API occasionally returns HTTP 500 errors. Retry logic handles this gracefully.

2. **Twitter Cookie Expiration**: Twitter cookies may expire. Users need to refresh them periodically.

3. **Selenium Headless Mode**: Firefox headless mode may have display issues on some systems.

## Future Enhancements

Potential improvements:
- [ ] Support for contribution proof files (from original tool)
- [ ] Interactive contribution builder
- [ ] Multi-language templates (beyond EN/ID docs)
- [ ] Contribution history tracking
- [ ] Integration with other social platforms (LinkedIn, Medium, etc.)
- [ ] Web UI for non-CLI users

## Credits

**Original Tool**: zunmax/technocore-did-starter
- Core DID implementation
- Technocore protocol
- Message signing

**Enhancements**: grimore8
- Twitter integration
- Retry logic
- Templates
- Bilingual docs

## Support

For issues or questions:
1. Check README.md for usage examples
2. Review error messages (they're designed to be actionable)
3. Test components separately (API, Twitter, templates)
4. File issues on GitHub repository

---

**Last Updated**: 2026-08-25
**Version**: 2.0.0
