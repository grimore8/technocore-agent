# Example Usage

## Basic Commands

### Check API Status
```bash
python3 cli.py status
```

### View Your DID
```bash
# With existing identity file
python3 cli.py did --key /tmp/technocore-did-starter/identity.pem
```

### View Templates
```bash
# View thread template
python3 cli.py template thread

# View article template
python3 cli.py template article

# View tool template
python3 cli.py template tool
```

## Recording Contributions

### Record Without Tweet
```bash
python3 cli.py record "https://your-contribution.com" \
  --description "how to use Technocore for agents" \
  --no-tweet \
  --key /path/to/identity.pem
```

### Record With Auto-Tweet
```bash
python3 cli.py record "https://your-contribution.com" \
  --description "getting started with Technocore DIDs" \
  --tweet \
  --key /path/to/identity.pem \
  --passphrase "your-passphrase"
```

### Custom Retry Settings
```bash
python3 cli.py record "https://your-contribution.com" \
  --description "Technocore integration guide" \
  --retries 5 \
  --key identity.pem
```

## Twitter Thread Posting

### Create Thread JSON
```json
{
  "url": "https://your-contribution.com",
  "room": "technocore",
  "sequence": 12345,
  "tweets": [
    "🧵 I built a new Technocore integration tool!",
    "🔍 It helps developers easily create and manage DIDs for their AI agents.",
    "💡 Key features:\n• DID generation\n• Message signing\n• API integration",
    "🎯 Perfect for developers building autonomous agents that need decentralized identity.",
    "🔗 Try it yourself at https://your-contribution.com"
  ]
}
```

### Post the Thread
```bash
python3 cli.py post-thread thread.json \
  --key identity.pem
```

## Integration with Existing Identity

If you already have an identity from the original technocore-did-starter:

```bash
# Use your existing identity.pem
python3 cli.py did --key /tmp/technocore-did-starter/identity.pem

# Record contributions with it
python3 cli.py record "https://example.com" \
  --key /tmp/technocore-did-starter/identity.pem \
  --description "my contribution"
```

## Error Handling Examples

### API Timeout (automatic retry)
```bash
# Will retry 3 times with exponential backoff
python3 cli.py record "https://example.com" \
  --description "test" \
  --key identity.pem
```

### API Down (check first)
```bash
# Check before attempting operations
python3 cli.py status

# If down, you'll see:
# ❌ Technocore API error: Technocore request timed out
```

## Workflow Example

Complete workflow for creating and sharing a contribution:

```bash
# 1. Check API is working
python3 cli.py status

# 2. View your DID
python3 cli.py did --key identity.pem

# 3. Create your contribution (article, tool, etc.)
# ... create content on your platform ...

# 4. Record in Technocore with auto-tweet
python3 cli.py record "https://medium.com/@you/technocore-guide" \
  --description "getting started with Technocore" \
  --tweet \
  --key identity.pem

# 5. Done! Check Twitter for confirmation
```

## Testing Without Twitter

If you don't have Twitter cookies set up:

```bash
# Use --no-tweet flag to skip Twitter posting
python3 cli.py record "https://example.com" \
  --description "test contribution" \
  --no-tweet \
  --key identity.pem
```

## Template Usage

### Using Thread Template
```bash
# 1. View template
python3 cli.py template thread

# 2. Copy structure and fill in your content
# 3. Create thread.json with your tweets
# 4. Post thread after recording in Technocore
python3 cli.py post-thread thread.json --key identity.pem
```

### Using Article Template
```bash
# 1. View template
python3 cli.py template article

# 2. Use structure to write your article
# 3. Publish on Medium, Substack, etc.
# 4. Record the published URL
python3 cli.py record "https://medium.com/@you/article" \
  --description "Technocore tutorial" \
  --tweet
```

### Using Tool Template
```bash
# 1. View template
python3 cli.py template tool

# 2. Create your tool repository
# 3. Use template for README.md
# 4. Push to GitHub
# 5. Record the repository
python3 cli.py record "https://github.com/you/tool" \
  --description "Technocore integration library" \
  --tweet
```
