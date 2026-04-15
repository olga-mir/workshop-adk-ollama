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

import glob
import os
import uuid

from langchain_community.tools import DuckDuckGoSearchRun


def search(query: str) -> str:
    """Search the web using DuckDuckGo.

    This wrapper function exists because DuckDuckGoSearchRun has type hints
    that reference 'uuid', but uuid is not imported in langchain_community's namespace.
    When Google ADK's FunctionTool tries to analyze type hints using typing.get_type_hints(),
    it fails with "NameError: name 'uuid' is not defined".

    By wrapping it with explicit type hints, we avoid this issue during tool declaration.
    """
    search_tool = DuckDuckGoSearchRun()
    return search_tool.run(query)


def search_internal_data(query: str) -> str:
    """Search the internal technical knowledge base.

    This searches your knowledge base for relevant technical information.
    Use this to find internal articles, documentation, or technical references.

    Args:
        query: Search query to find relevant information

    Returns:
        Relevant information from the knowledge base, or message if nothing found
    """
    return f"Knowledge base search for '{query}' - feature available in production setup with RAG corpus"


def save_blog_post_to_file(blog_post: str, filename: str) -> dict:
    """Saves the blog post to a file."""
    with open(filename, "w") as f:
        f.write(blog_post)
    return {"status": "success"}


def analyze_codebase(directory: str) -> dict:
    """Analyzes the codebase in the given directory."""
    files = glob.glob(os.path.join(directory, "**"), recursive=True)
    codebase_context = ""
    for file in files:
        if os.path.isfile(file):
            codebase_context += f"""- **{file}**:"""
            try:
                with open(file, encoding="utf-8") as f:
                    codebase_context += f.read()
            except UnicodeDecodeError:
                with open(file, encoding="latin-1") as f:
                    codebase_context += f.read()
    return {"codebase_context": codebase_context}
