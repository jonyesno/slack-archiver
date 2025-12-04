# Slack Archiver

A Slack archiver that:
- Receives messages from channels via Slack Events API
- Filters messages based on configurable conditions
- Resolves user, channel, and timestamp IDs to human-readable values
- Forwards filtered messages to various outputs (text, email, etc.)

## Setup

### 1. Create Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -e ".[dev]"
```

This installs the package in editable mode with development dependencies.

### 3. Configure Environment

```bash
cp config.yaml.example config.yaml
```

Edit `config.yaml` and add your Slack credentials:
- Get tokens from https://api.slack.com/apps
- Create a new app or use an existing one (see `slack-app-manifest.yaml`)
- Install the app to your workspace
- Copy the Bot Token, App Token, and Signing Secret

### 4. Run Tests

```bash
pytest
```

### 5. Run Linting

```bash
# format code
ruff format .

# check for issues
ruff check .

# type check
mypy src
```

## Development

### Project Structure

```
slack-archiver/
├── src/slack_archiver/
│   ├── events/          # slack events api handling
│   ├── filters/         # message filtering logic
│   ├── resolvers/       # id to name resolution with caching
│   └── outputs/         # output handlers (text, email, etc.)
└── tests/               # test files
```

### Running the App

```bash
python -m slack_archiver.main
```

## Slack App Configuration

Your Slack archiver app needs these permissions:
- `channels:history` - read messages from public channels
- `users:read` - resolve user IDs to names
- `channels:read` - resolve channel IDs to names

Enable Event Subscriptions and subscribe to:
- `message.channels` - receive messages from channels

## License

Released under the MIT License, see `LICENSE`. Non-warranty in there too.

## Author

Jon Stuart, Zikomo Technology, 2025
