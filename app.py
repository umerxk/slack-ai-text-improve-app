from flask import Flask, request, jsonify
from slack_bolt import App
from slack_bolt.adapter.flask import SlackRequestHandler
from slack_sdk.errors import SlackApiError
import openai
import os
from dotenv import load_dotenv
import json
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Initialize Slack app
slack_app = App(
    token=os.environ.get("SLACK_BOT_TOKEN"),
    signing_secret=os.environ.get("SLACK_SIGNING_SECRET")
)

# Initialize OpenAI client
openai.api_key = os.environ.get("OPENAI_API_KEY")

# Initialize Slack handler
handler = SlackRequestHandler(slack_app)

# Store user preferences (in production, use a proper database)
user_preferences = {}

@slack_app.message(".*")
def handle_message(message, say, client):
    """Handle incoming messages and offer text improvements"""
    try:
        # Skip bot messages to avoid loops
        if message.get("bot_id"):
            return
        
        user_id = message.get("user")
        text = message.get("text")
        channel = message.get("channel")
        
        # Skip if no text content
        if not text or text.strip() == "":
            return
        
        # Check if user wants improvement (can be enhanced with NLP)
        if should_offer_improvement(text, user_id):
            improvements = get_text_improvements(text)
            present_improvements(improvements, text, channel, say, client, user_id)
            
    except Exception as e:
        logger.error(f"Error handling message: {e}")

@slack_app.command("/improve")
def improve_command(ack, command, say, client):
    """Manual command to improve text"""
    ack()
    
    text = command.get("text", "").strip()
    if not text:
        say("Please provide some text to improve. Usage: `/improve your text here`")
        return
    
    channel = command.get("channel_id")
    user_id = command.get("user_id")
    
    # Get improvements and present them
    improvements = get_text_improvements(text)
    present_improvements(improvements, text, channel, say, client, user_id)

@slack_app.command("/settings")
def settings_command(ack, command, say):
    """Configure user preferences"""
    ack()
    
    user_id = command.get("user_id")
    text = command.get("text", "").strip()
    
    if not text:
        # Show current settings
        prefs = user_preferences.get(user_id, {})
        settings_text = "Current settings:\n"
        settings_text += f"• Auto-improve: {prefs.get('auto_improve', 'enabled')}\n"
        settings_text += f"• Style preference: {prefs.get('style', 'professional')}\n"
        settings_text += f"• Improvement types: {', '.join(prefs.get('types', ['grammar', 'tone', 'clarity']))}\n"
        say(settings_text)
        return
    
    # Parse settings (simple implementation)
    if "auto_improve:off" in text.lower():
        user_preferences[user_id] = user_preferences.get(user_id, {})
        user_preferences[user_id]["auto_improve"] = "disabled"
        say("Auto-improve disabled. Use `/improve` command to manually improve text.")
    elif "auto_improve:on" in text.lower():
        user_preferences[user_id] = user_preferences.get(user_id, {})
        user_preferences[user_id]["auto_improve"] = "enabled"
        say("Auto-improve enabled. I'll suggest improvements for your messages.")
    else:
        say("Available settings:\n• `auto_improve:on/off` - Enable/disable automatic improvements\n• `style:professional/casual` - Set writing style preference")

@slack_app.command("/help")
def help_command(ack, say):
    """Show available commands and features"""
    ack()
    
    help_text = """
*Text Improvement Bot Commands:*

• `/improve <text>` - Manually improve specific text
• `/settings` - View and configure your preferences
• `/help` - Show this help message

*Features:*
• Automatic text improvement suggestions
• Multiple improvement options with explanations
• Grammar, tone, and clarity improvements
• Professional and casual writing styles
• Context-aware suggestions

*How it works:*
1. Type a message in any channel
2. I'll offer improvement options if enabled
3. Choose an improvement or keep your original text
4. Use `/improve` for manual improvements anytime
    """
    
    say(help_text)

def should_offer_improvement(text, user_id):
    """Determine if we should offer improvement for this message"""
    prefs = user_preferences.get(user_id, {})
    
    # Check if auto-improve is disabled
    if prefs.get("auto_improve") == "disabled":
        return False
    
    # Simple heuristics - can be enhanced with NLP
    text_lower = text.lower()
    
    # Skip very short messages
    if len(text.strip()) < 10:
        return False
    
    # Skip URLs, commands, etc.
    if text.startswith("/") or text.startswith("http"):
        return False
    
    # Skip if it's just emojis or very short
    if len(text.strip()) < 15:
        return False
    
    return True

from openai import OpenAI

# Initialize client once
client_ai = OpenAI()  # this automatically picks up OPENAI_API_KEY from env


def get_text_improvements(user_text: str) -> str:
    response = client_ai.chat.completions.create(
        model="gpt-4o-mini",  # or gpt-4o, gpt-4.1, etc.
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that fixes grammar, spelling, and clarity. "
                           "Return only one improved version of the input text. Do not explain."
            },
            {"role": "user", "content": user_text},
        ],
        max_tokens=200
    )

    # return just the improved sentence
    return response.choices[0].message.content.strip()



def present_improvements(improved_text, original_text, channel, say, client, user_id):
    """Present a single improved version of the text"""
    try:
        if not improved_text:
            say("Sorry, I couldn't generate an improvement for your text.")
            return

        blocks = [
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*Improved:* {improved_text}"}
            },
            {
                "type": "context",
                "elements": [
                    {"type": "mrkdwn", "text": f"_Original:_ {original_text}"}
                ]
            }
        ]

        client.chat_postMessage(
            channel=channel,
            blocks=blocks,
            text="Improved text"
        )

    except Exception as e:
        logger.error(f"Error presenting improvements: {e}")
        say("Sorry, I encountered an error while showing improvements.")


@slack_app.action("use_improvement_0")
def use_improvement_0(ack, body, client):
    """Use first improvement option"""
    ack()
    use_improvement(0, body, client)

@slack_app.action("use_improvement_1")
def use_improvement_1(ack, body, client):
    """Use second improvement option"""
    ack()
    use_improvement(1, body, client)

@slack_app.action("use_improvement_2")
def use_improvement_2(ack, body, client):
    """Use third improvement option"""
    ack()
    use_improvement(2, body, client)

@slack_app.action("keep_original")
def keep_original(ack, body, client):
    """Keep original text"""
    ack()
    
    # Update the message to show user kept original
    try:
        client.chat_update(
            channel=body["channel"]["id"],
            ts=body["message"]["ts"],
            text="✅ User chose to keep original text",
            blocks=[]
        )
    except Exception as e:
        logger.error(f"Error updating message: {e}")

def use_improvement(option_index, body, client):
    """Apply the selected improvement"""
    try:
        # Get the original message text from the button value
        button_value = body["actions"][0]["value"]
        original_text = button_value.split("_", 2)[2] if "_" in button_value else "Original text"
        
        # Get improvements again to get the selected text
        improvements_data = get_text_improvements(original_text)
        improvements = improvements_data.get("improvements", [])
        
        if option_index < len(improvements):
            improved_text = improvements[option_index].get("text", "Improved text")
            
            # Update the message to show the selected improvement
            client.chat_update(
                channel=body["channel"]["id"],
                ts=body["message"]["ts"],
                text=f"✅ Applied improvement: {improved_text}",
                blocks=[
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*✅ Applied Improvement:*\n{improved_text}\n\n*Original:* {original_text}"
                        }
                    }
                ]
            )
        else:
            client.chat_update(
                channel=body["channel"]["id"],
                ts=body["message"]["ts"],
                text="❌ Error: Improvement option not found",
                blocks=[]
            )
            
    except Exception as e:
        logger.error(f"Error applying improvement: {e}")
from flask import request, jsonify
import requests

@app.route("/slack/commands", methods=["POST"])
def slack_commands():
    data = request.form
    user_text = data.get("text")
    response_url = data.get("response_url")

    # Call OpenAI to improve text
    completion = client_ai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that improves sentences. Fix grammar, spelling, and clarity while keeping the meaning the same. Return only the improved sentence."},
            {"role": "user", "content": user_text}
        ],
        temperature=0
    )
    improved = completion.choices[0].message.content.strip()

    # Respond back in Slack using response_url
    requests.post(response_url, json={
        "response_type": "in_channel",  # everyone sees it; use "ephemeral" for private reply
        "text": improved
    })

    # Acknowledge Slack
    return "", 200



@app.route("/slack/actions", methods=["POST"])
def slack_actions():
    return handler.handle(request)


@app.route("/slack/events", methods=["POST"])
def slack_events():
    data = request.get_json()

    # URL Verification challenge
    if data.get("type") == "url_verification":
        return data.get("challenge"), 200

    # Handle actual Slack events (messages, etc.)
    if data.get("type") == "event_callback":
        event = data.get("event", {})
        print("New Slack Event:", event)

        # Example: only respond to messages
        if event.get("type") == "message" and "subtype" not in event:
            user = event.get("user")
            text = event.get("text")
            print(f"User {user} said: {text}")

    return "", 200

@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "slack-text-improvement-bot"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port, debug=True)
