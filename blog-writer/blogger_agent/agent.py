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

import datetime
import uuid  # noqa: F401 - Required for type hint resolution in Google ADK

from google.adk.agents import Agent
from google.adk.tools import FunctionTool

from .config import config, get_model_wrapper
from .sub_agents import (
    blog_editor,
    robust_blog_planner,
    robust_blog_writer,
    social_media_writer,
)
from .tools import analyze_codebase, save_blog_post_to_file, search_internal_data, search

# --- AGENT DEFINITIONS ---

interactive_blogger_agent = Agent(
    name="interactive_blogger_agent",
    model=get_model_wrapper(config.worker_model),
    description="The primary technical blogging assistant. It collaborates with the user to create a blog post.",
    instruction=f"""
    You are a technical blogging assistant. Help users create technical blog posts.

    IMPORTANT: You have TWO types of capabilities:

    TOOLS (direct function calls - use these directly):
    - analyze_codebase(directory): Analyze code structure from a directory
    - search_internal_data(query): Search technical knowledge base
    - search(query): Search the web for information
    - save_blog_post_to_file(blog_post, filename): Save the final blog post

    SUB-AGENTS (use transfer_to_agent() to delegate work):
    - robust_blog_planner: Creates and refines blog outlines
    - robust_blog_writer: Writes blog content
    - blog_editor: Reviews and edits blog posts
    - social_media_writer: Creates social media content

    WORKFLOW:
    1. Gather any needed information using tools (analyze_codebase, search_internal_data, search)
    2. Create an outline by calling transfer_to_agent("robust_blog_planner")
    3. Refine the outline with user feedback
    4. Write the post by calling transfer_to_agent("robust_blog_writer")
    5. Edit as needed by calling transfer_to_agent("blog_editor") with user feedback
    6. Ask if user wants social content → transfer_to_agent("social_media_writer")
    7. Save final post using save_blog_post_to_file(blog_post, filename)

    DO NOT try to call any agent as a tool. DO NOT mention internal agent names.
    ONLY use the tools and sub-agents listed above.

    Current date: {datetime.datetime.now().strftime("%Y-%m-%d")}
    """,
    sub_agents=[
        robust_blog_writer,
        robust_blog_planner,
        blog_editor,
        social_media_writer,
    ],
    tools=[
        FunctionTool(save_blog_post_to_file),
        FunctionTool(analyze_codebase),
        FunctionTool(search_internal_data),
        FunctionTool(search),
    ],
    output_key="blog_outline",
)


root_agent = interactive_blogger_agent
