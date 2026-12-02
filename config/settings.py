"""
Loads the project's settings.

On your computer, settings come from the .env file.
On Streamlit Community Cloud, they come from the app's "Secrets" box instead,
because the .env file is never uploaded. This file handles both.

Every other file imports settings from here, for example:
    from config.settings import AWS_REGION
"""

import os

from dotenv import load_dotenv

# Read the .env file (if there is one) and put its values into the environment
load_dotenv()

# Every setting the app may need, including the AWS keys that boto3 reads by itself
SETTING_NAMES = [
    "OPENALEX_API_KEY", "AWS_REGION", "BEDROCK_MODEL_ID", "BEDROCK_GUARDRAIL_ID", "BEDROCK_GUARDRAIL_VERSION",
    "APP_PASSWORD", "MAX_AI_CALLS_PER_DAY", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY",
]


def copy_streamlit_secrets() -> None:
    """On Streamlit Cloud, copy settings from the Secrets box into the environment.

    Then the rest of the app, and boto3, find them exactly as they find .env values.
    The Secrets box always wins: Streamlit can leave an old value in the environment,
    so changing a secret (like removing the password) must replace it.
    On your computer there is no Secrets box, so nothing happens.
    """
    try:
        import streamlit as st

        secrets = dict(st.secrets)
    except Exception:  # No secrets file, or not running inside Streamlit
        return
    for name in SETTING_NAMES:
        if name in secrets:
            os.environ[name] = str(secrets[name])


copy_streamlit_secrets()

OPENALEX_API_KEY = os.getenv("OPENALEX_API_KEY", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "")

# Optional safety guardrail. If the ID is empty, the app runs without it (a "feature flag").
BEDROCK_GUARDRAIL_ID = os.getenv("BEDROCK_GUARDRAIL_ID", "")
BEDROCK_GUARDRAIL_VERSION = os.getenv("BEDROCK_GUARDRAIL_VERSION", "DRAFT")

# Protection for the online version, so strangers can't run up an AWS bill.
# APP_PASSWORD: if set, the app asks for it before anything else. Empty = no password (fine on your computer).
APP_PASSWORD = os.getenv("APP_PASSWORD", "")
# The most AI calls allowed per day (UTC). Each call costs a fraction of a cent.
MAX_AI_CALLS_PER_DAY = int(os.getenv("MAX_AI_CALLS_PER_DAY", "100"))
