# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from dataclasses import dataclass
from dotenv import load_dotenv

import google.auth

# Set this to "local" or "vertex" - controls which .env file loads
DEMO_MODE = os.getenv("DEMO_MODE", "local")

# Load the appropriate .env file based on DEMO_MODE
if DEMO_MODE == "local":
    env_file = os.path.join(os.path.dirname(__file__), ".env.ollama")
    load_dotenv(dotenv_path=env_file)
    print("🚀 Running in LOCAL mode with Ollama")
else:
    env_file = os.path.join(os.path.dirname(__file__), ".env.gemini")
    load_dotenv(dotenv_path=env_file)
    print("☁️ Running in VERTEX mode with Gemini")

# Handle GCP credentials gracefully
try:
    _, project_id = google.auth.default()
except Exception:
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "placeholder-project")

os.environ.setdefault("GOOGLE_CLOUD_PROJECT", project_id)
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "True")


def get_model_wrapper(model_name: str):
    """
    Returns the appropriate model wrapper based on DEMO_MODE.
    - For local mode: wraps in LiteLlm for Ollama compatibility
    - For vertex mode: returns the model name directly for Gemini

    Args:
        model_name (str): The model identifier from environment

    Returns:
        LiteLlm wrapped model for local mode, or model name string for vertex mode
    """
    if DEMO_MODE == "local":
        from google.adk.models.lite_llm import LiteLlm
        return LiteLlm(model_name)
    else:
        # For Vertex/Gemini, return the model name directly
        return model_name


@dataclass
class ResearchConfiguration:
    """Configuration for research-related models and parameters.

    Attributes:
        critic_model (str): Model for evaluation tasks.
        worker_model (str): Model for working/generation tasks.
        max_search_iterations (int): Maximum search iterations allowed.
    """

    critic_model: str = os.getenv("CRITIC_MODEL", "gemini-2.5-pro")
    worker_model: str = os.getenv("WORKER_MODEL", "gemini-2.5-flash")
    max_search_iterations: int = 5


config = ResearchConfiguration()
