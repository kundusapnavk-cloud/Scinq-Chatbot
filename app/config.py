"""Settings for the chatbot, read from environment variables.

Each setting has a sensible default, so the app runs locally without setup.
On Lambda, template.yaml can override them. No secrets go in this file:
AWS access comes from `aws configure` locally and the IAM role on Lambda.
"""

import os

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

# Main model: Claude Haiku 5.5 through the Global inference profile.
PRIMARY_MODEL_ID = os.getenv("PRIMARY_MODEL_ID", "global.anthropic.claude-haiku-5-5")

# Backup model: Amazon Nova. Paste its ID from the Bedrock console here
# (or set the BACKUP_MODEL_ID environment variable). Empty = no backup.
BACKUP_MODEL_ID = os.getenv("BACKUP_MODEL_ID", "amazon.nova-lite-v1:0")

# Longest answer the model may write, in tokens (~300 words).
MAX_OUTPUT_TOKENS = int(os.getenv("MAX_OUTPUT_TOKENS", "400"))

# If the model sends nothing for this many seconds, give up and use the backup.
FIRST_TOKEN_TIMEOUT_SECONDS = float(os.getenv("FIRST_TOKEN_TIMEOUT_SECONDS", "8"))

# How many recent messages of the chat we send to the model.
MAX_HISTORY_MESSAGES = 6

# Longest message a customer may send, in characters.
MAX_MESSAGE_CHARS = 500

# Most customer messages allowed in one conversation.
MAX_TURNS = 15

# Websites allowed to call the bot from a browser (CORS), comma-separated.
# Add the Shopify store domain (e.g. https://your-store.myshopify.com) when you know it.
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "https://scinq.in,https://www.scinq.in").split(",")
    if origin.strip()
]

# Also allow http://localhost:<any port>, for testing on your laptop.
# Set ALLOW_LOCALHOST=0 on Lambda so only the real websites can use the bot.
ALLOW_LOCALHOST = os.getenv("ALLOW_LOCALHOST", "1") == "1"

# USE_FAKE_MODEL=1 sends a pretend answer instead of calling Bedrock.
# Handy for building the widget without AWS (and without cost).
USE_FAKE_MODEL = os.getenv("USE_FAKE_MODEL", "0") == "1"
