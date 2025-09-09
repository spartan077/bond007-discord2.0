# 🔍 Misinformation Detection Bot

A Discord bot that detects multimodal misinformation using a two-stage AI pipeline with Google Gemini models and real-time web search via Brave Search API.

## 🚀 Features

### 🤖 AI-Powered Analysis
- **Two-Stage Pipeline**: 
  - Stage 1: Content analysis with Gemini 2.0 Flash
  - Stage 2: Fact-checking with Gemini 2.5 Pro + Brave Search
- **Multimodal Support**: Analyzes images, videos, audio, and text content
- **Real-time Verification**: Live web search for up-to-date fact-checking

### 🎨 Rich Response System
- **Color-coded Risk Levels**: 🟢 Low, 🟡 Medium, 🔴 High
- **Detailed Analysis**: Confidence scores, evidence sources, explanations
- **Professional Embeds**: Clean, informative response formatting
- **Thread Creation**: Detailed discussions in threads to avoid channel spam

### ⚙️ Server Customization
- **Configurable Thresholds**: Set sensitivity levels (Low/Medium/High)
- **Channel Management**: Choose which channels to monitor
- **Auto-Analysis**: Enable/disable automatic content scanning
- **Output Channels**: Designate specific channels for results

### 📊 Slash Commands
```
/analyze [attachment] - Manually analyze specific media
/scan-message [message_id] - Analyze a specific message
/settings - Configure bot behavior for this server
/channels [add/remove] [channel] - Manage monitored channels
/stats - Show bot usage statistics
/help - Display all commands and features
```

## 🛠️ Setup Instructions

### 1. Get Discord Bot Token

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to the "Bot" tab and click "Add Bot"
4. Enable these **Privileged Gateway Intents**:
   - Message Content Intent
   - Server Members Intent
5. Copy the **Bot Token** (keep this secret!)

### 2. Enable OAuth2 for Bot Invitation

1. Go to "OAuth2" → "URL Generator"
2. Select these scopes:
   - `bot`
   - `applications.commands`
3. Select these bot permissions:
   - Read Messages/View Channels
   - Send Messages
   - Embed Links
   - Attach Files
   - Read Message History
4. Copy the generated URL and use it to invite the bot to your server

### 3. Get Google Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the API key

### 4. Get Brave Search API Key

1. Go to [Brave Search API](https://api.search.brave.com/)
2. Sign up for an account
3. Get your API key from the dashboard

### 5. Deploy to Replit

1. **Create a new Repl**:
   - Go to [replit.com](https://replit.com)
   - Click "Create Repl"
   - Choose "Python" as the template
   - Give it a name

2. **Upload Files**:
   - Upload all files from this repository to your Repl
   - Or use the "Import from GitHub" feature if you've pushed to GitHub

3. **Set Environment Variables**:
   - Create a `.env` file with your API keys:
   ```
   DISCORD_TOKEN=your_discord_bot_token_here
   GEMINI_API_KEY=your_gemini_api_key_here
   BRAVE_SEARCH_API_KEY=your_brave_search_api_key_here
   BOT_PREFIX=!
   BOT_OWNER_ID=your_discord_user_id_here
   BOT_VERSION=1.0.0
   ```

4. **Install Dependencies**:
   - Replit will automatically install from `requirements.txt`
   - If not, run `pip install -r requirements.txt` in the shell

5. **Configure Always-On**:
   - Go to your Repl's "Tools" → "Always On"
   - Enable the "Always On" feature
   - This keeps your bot running 24/7

6. **Run the Bot**:
   - Click the "Run" button
   - Your bot should come online in Discord!

## 🎯 How to Use

### Initial Setup
1. Invite the bot to your server using the OAuth2 URL
2. Use `/settings` to configure the bot for your server
3. Use `/channels add` to add channels you want to monitor
4. Set your preferred sensitivity level

### Automatic Monitoring
- Once configured, the bot will automatically analyze uploaded media in monitored channels
- Results are posted in the same channel (or designated output channel)
- Risk assessments are color-coded for quick identification

### Manual Analysis
- Use `/analyze` with an attachment to manually check content
- Use `/scan-message` with a message ID to analyze existing messages
- Great for checking suspicious content on demand

### Server Management
- Use `/stats` to see usage statistics
- Use `/help` to see all available commands
- Only administrators can change settings

## 🏗️ Architecture

### File Structure
```
├── bot.py                 # Main bot file
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── keep_alive.py         # Replit always-on functionality
├── commands/             # Slash command implementations
│   ├── analyze.py        # /analyze command
│   ├── settings.py       # /settings and /channels commands
│   ├── scan.py          # /scan-message command
│   ├── stats.py         # /stats command
│   └── help.py          # /help command
└── README.md            # This file
```

### Key Components

#### Two-Stage AI Pipeline
1. **Stage 1 (Gemini 2.0 Flash)**:
   - Fast content analysis
   - Extracts claims and identifies potential issues
   - Handles different media types appropriately

2. **Stage 2 (Gemini 2.5 Pro)**:
   - Deep fact-checking analysis
   - Uses Brave Search API for verification
   - Generates comprehensive risk assessment

#### Rate Limiting
- Discord API: 60 calls per minute
- Gemini API: 60 calls per minute
- Brave Search: 60 calls per minute
- Graceful degradation when limits are reached

#### Server Configuration
- Per-server settings stored in JSON
- Channel whitelisting for monitoring
- Configurable sensitivity thresholds
- Output channel customization

## 🔧 Troubleshooting

### Common Issues

**Bot won't start:**
- Check that all environment variables are set correctly
- Verify your Discord bot token is valid
- Ensure all dependencies are installed

**Commands not working:**
- Make sure the bot has the necessary permissions
- Check that slash commands are synced (they sync automatically on startup)
- Verify you have admin permissions for configuration commands

**API errors:**
- Check your API keys are valid and not expired
- Monitor rate limits and usage quotas
- Ensure you have enabled the correct API services

**Replit sleep issues:**
- Enable "Always On" in Replit settings
- Use the keep_alive.py web server
- Monitor your Repl's uptime

### Getting Help
- Check the Discord Developer Portal for bot setup issues
- Review Google AI Studio documentation for API problems
- Contact Brave Search API support for search-related issues
- Use the `/help` command in Discord for quick reference

## 📊 API Usage & Costs

### Discord API
- Free tier with generous rate limits
- No cost for bot usage

### Google Gemini API
- Free tier available with usage limits
- Paid tier for higher usage
- Monitor usage in Google AI Studio

### Brave Search API
- Free tier with limited searches per month
- Paid plans for higher volume
- Track usage in Brave API dashboard

## 🔒 Security & Privacy

### Data Handling
- No persistent storage of analyzed content
- Temporary in-memory processing only
- API calls made directly to services

### Privacy Features
- Configurable ephemeral responses
- Optional private analysis results
- No logging of user content

### Security Measures
- Rate limiting to prevent abuse
- Admin-only configuration changes
- Secure API key storage

## 🎯 Future Enhancements

### Planned Features
- [ ] Support for more media formats
- [ ] Advanced threat detection
- [ ] Custom alert systems
- [ ] Integration with more fact-checking APIs
- [ ] Machine learning model improvements
- [ ] Web dashboard for administration

### Contributing
Feel free to submit issues and enhancement requests!

## 📄 License

This project is provided as-is for educational and research purposes. Please ensure compliance with Discord's Terms of Service and all API terms of use.

---

**Note**: This bot is designed for defensive security purposes only. It should be used responsibly to help identify and combat misinformation in Discord communities.