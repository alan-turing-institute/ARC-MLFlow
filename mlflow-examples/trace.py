"""Call an Azure Foundry model through the MLflow AI Gateway (OpenAI passthrough)
using the OpenAI SDK, with MLflow OpenAI autologging for client-side traces.
"""

import base64
import os

import mlflow
from openai import OpenAI

TRACKING_URI = os.environ["MLFLOW_TRACKING_URI"].rstrip("/")
USER = os.environ["MLFLOW_TRACKING_USERNAME"]
PASSWORD = os.environ["MLFLOW_TRACKING_PASSWORD"]
WORKSPACE = "jr-test"
ENDPOINT = "openai-gpt-5.4-nano-endpoint"

mlflow.set_workspace("jr-test")  # only needed with --enable-workspaces
mlflow.set_experiment("gateway-responses-demo")
mlflow.openai.autolog()  # patches the OpenAI client, incl. responses.create

# --- OpenAI client pointed at the gateway's OpenAI passthrough ---
basic = base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()
client = OpenAI(
    base_url=f"{TRACKING_URI}/gateway/openai/v1",
    api_key="unused",  # Azure key lives in the gateway endpoint config
    default_headers={
        # Overrides the SDK's "Bearer unused" so basic-auth accepts the call
        "Authorization": f"Basic {basic}",
        "X-MLFLOW-WORKSPACE": WORKSPACE,
    },
)

response = client.responses.create(
    model=ENDPOINT,
    input="Tell me a joke.",
)
print(response.output_text)
