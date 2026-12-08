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
