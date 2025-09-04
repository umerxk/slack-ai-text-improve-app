# Slack Text Improvement Bot

A Slack bot that helps users improve their text messages using OpenAI's API. The bot provides intelligent suggestions to enhance writing quality, tone, clarity, and professionalism.

## Features

- **Automatic Text Analysis**: Analyzes messages for grammar, tone, clarity, and style
- **Multiple Improvement Options**: Provides 2-3 improved versions with explanations
- **Context Awareness**: Considers Slack channel context and message purpose
- **User Choice**: Presents improvement options that users can select from
- **Smart Filtering**: Only offers improvements for appropriate messages
- **Customizable Settings**: Users can configure auto-improve preferences

## Commands

- `/improve <text>` - Manually improve specific text
- `/settings` - View and configure your preferences
- `/help` - Show available commands and features

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- Slack workspace with admin permissions
- OpenAI API key

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Slack App Configuration

1. Go to [Slack API Apps page](https://api.slack.com/apps)
2. Click "Create New App" → "From scratch"
3. Name your app (e.g., "Text Improvement Bot")
4. Select your workspace

#### Bot Token Scopes
Add these OAuth scopes:
- `chat:write` - Send messages
- `commands` - Add slash commands
- `channels:history` - Read channel messages
- `groups:history` - Read private channel messages
- `im:history` - Read direct messages
- `mpim:history` - Read group DMs

#### Event Subscriptions
Subscribe to these bot events:
- `message.channels` - Channel messages
- `message.groups` - Private channel messages
- `message.im` - Direct messages
- `message.mpim` - Group DMs

#### Slash Commands
Create these slash commands:
- `/improve` - Text improvement command
- `/settings` - User preferences
- `/help` - Help information

#### Interactivity & Shortcuts
Enable interactivity and set the request URL to:
```
https://your-domain.com/slack/events
```

### 4. Environment Configuration

1. Copy `env.example` to `.env`
2. Fill in your API keys:

```bash
# Slack Bot Configuration
SLACK_BOT_TOKEN=xoxb-your-actual-bot-token
SLACK_SIGNING_SECRET=your-actual-signing-secret
SLACK_APP_TOKEN=xapp-your-actual-app-token

# OpenAI Configuration
OPENAI_API_KEY=your-actual-openai-api-key

# Server Configuration
PORT=3000
FLASK_ENV=development
```

### 5. Install App to Workspace

1. Go to "OAuth & Permissions" in your Slack app
2. Click "Install to Workspace"
3. Copy the "Bot User OAuth Token" (starts with `xoxb-`)

### 6. Run the Bot

```bash
python app.py
```

The bot will start on port 3000 (or the port specified in your `.env` file).

## Usage

### Automatic Improvements
1. Type a message in any Slack channel
2. The bot will automatically offer improvement suggestions for appropriate messages
3. Choose an improvement option or keep your original text

### Manual Improvements
1. Use `/improve your text here` to manually improve specific text
2. The bot will provide multiple improvement options
3. Select the option you prefer

### Settings
- `/settings` - View current preferences
- `/settings auto_improve:off` - Disable automatic improvements
- `/settings auto_improve:on` - Enable automatic improvements

## How It Works

1. **Message Detection**: Bot monitors all messages in channels it's added to
2. **Smart Filtering**: Only offers improvements for messages that would benefit from them
3. **AI Analysis**: Uses OpenAI GPT-3.5-turbo to analyze and improve text
4. **Multiple Options**: Presents 2-3 different improvement approaches
5. **User Choice**: Users can select an improvement or keep their original text
6. **Context Awareness**: Considers channel context and message purpose

## Improvement Categories

- **Grammar & Punctuation**: Fix spelling, grammar, and punctuation errors
- **Tone & Professionalism**: Adjust formality and professional tone
- **Clarity & Conciseness**: Make messages clearer and more concise
- **Business Style**: Improve business communication effectiveness
- **Language Flow**: Enhance natural language flow and readability

## Security Features

- Secure API key management using environment variables
- Input validation and sanitization
- Error handling and logging
- Rate limiting considerations (can be enhanced)

## Production Deployment

For production deployment, consider:

1. **Database**: Replace in-memory storage with a proper database
2. **Rate Limiting**: Implement API rate limiting
3. **Monitoring**: Add application monitoring and alerting
4. **HTTPS**: Ensure all endpoints use HTTPS
5. **Scaling**: Use a production WSGI server like Gunicorn
6. **Environment**: Use production environment variables

## Troubleshooting

### Common Issues

1. **Bot not responding**: Check if the bot is added to the channel
2. **API errors**: Verify your OpenAI API key and quota
3. **Permission errors**: Ensure the bot has the required OAuth scopes
4. **Webhook errors**: Verify your Slack app configuration

### Debug Mode

Enable debug mode by setting `FLASK_ENV=development` in your `.env` file.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review Slack API documentation
3. Check OpenAI API documentation
4. Open an issue in this repository
