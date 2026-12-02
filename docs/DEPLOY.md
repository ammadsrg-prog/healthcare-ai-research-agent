# Deploying to Streamlit Community Cloud

The online demo is protected so that strangers cannot run up an AWS bill:

| Protection | How |
|---|---|
| 🔒 Password screen | `APP_PASSWORD`: nothing is shown until the right password is entered |
| 💷 Daily AI limit | `MAX_AI_CALLS_PER_DAY`: the app stops **before** calling AWS once the limit is reached |
| 🔑 Least-privilege AWS user | A separate IAM user that can only call one model and one guardrail ([policy](../scripts/iam-policy-streamlit.json)) |
| 🙈 No secrets in the code | Keys live only in Streamlit's Secrets box; `config/settings.py` reads them from there |

## 1. Create a limited AWS user (AWS Console)

1. **IAM → Users → Create user**, name it `streamlit-healthcare-agent`. Do **not** give it console access.
2. **Permissions → Attach policies directly → Create policy → JSON**, paste
   [`scripts/iam-policy-streamlit.json`](../scripts/iam-policy-streamlit.json), replace `YOUR_GUARDRAIL_ID` with your
   guardrail's ID, name it `HealthcareAgentBedrockOnly`, and attach it.
3. Open the user → **Security credentials → Create access key → "Application running outside AWS"**.
   Copy the two values straight into Streamlit's Secrets box (step 2). Don't save them anywhere else.

## 2. Deploy (share.streamlit.io)

1. Sign in with GitHub → **Create app → Deploy a public app from GitHub**.
2. Repository `ammadsrg-prog/healthcare-ai-research-agent`, branch `main`, main file `app.py`.
3. **Advanced settings → Python version 3.12**, and paste the secrets:

```toml
AWS_ACCESS_KEY_ID = "the new user's access key"
AWS_SECRET_ACCESS_KEY = "the new user's secret key"
AWS_REGION = "us-east-1"
BEDROCK_MODEL_ID = "mistral.mistral-large-3-675b-instruct"
BEDROCK_GUARDRAIL_ID = "your guardrail ID"
BEDROCK_GUARDRAIL_VERSION = "1"
OPENALEX_API_KEY = "your OpenAlex key"
APP_PASSWORD = "a password you give to recruiters"
MAX_AI_CALLS_PER_DAY = "100"
```

4. **Deploy**. The first start takes a few minutes while packages install.

## Good to know

- The app sleeps when unused; the first visitor clicks "wake up" and waits about 30 seconds.
- The audit log is stored on the app's temporary disk and resets when the app restarts.
- To stop all AI costs at once: delete the IAM user's access key, or set `MAX_AI_CALLS_PER_DAY = "0"`.
