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
from dotenv import load_dotenv
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.core.node_parser import SimpleNodeParser
from llama_index.embeddings.ollama import OllamaEmbedding

# Load environment variables from .env file
env_path = os.path.join(os.path.dirname(__file__), ".env.ollama")
if os.path.exists(env_path):
    load_dotenv(dotenv_path=env_path)


def _get_embedding_model() -> OllamaEmbedding:
    """Get the configured embedding model.

    Reads from EMBEDDING_MODEL environment variable and removes 'ollama/' prefix if present.
    Falls back to default if not configured.
    """
    embedding_model = os.environ.get("EMBEDDING_MODEL", "mxbai-embed-large:335m")
    # Remove 'ollama/' prefix if present (from environment variable)
    if embedding_model.startswith("ollama/"):
        embedding_model = embedding_model[7:]
    return OllamaEmbedding(model_name=embedding_model)


def _build_rag_index():
    """Build the RAG index from documents in the internal-data directory.

    Reads all documents from internal-data folder, splits them into chunks,
    and creates a vector index using Ollama embeddings.

    Returns:
        VectorStoreIndex if successful, None if no documents found or directory doesn't exist
    """
    data_dir = os.path.join(os.path.dirname(__file__), "..", "..", "internal-data")
    if not os.path.exists(data_dir):
        return None

    documents = SimpleDirectoryReader(data_dir).load_data()
    if not documents:
        return None

    # Configure the embedding model before creating the index
    embed_model = _get_embedding_model()
    Settings.embed_model = embed_model

    # Use SimpleNodeParser to split documents into smaller chunks
    # that fit within the model's context window (usually 512 tokens)
    parser = SimpleNodeParser.from_defaults(chunk_size=256, chunk_overlap=20)
    nodes = parser.get_nodes_from_documents(documents)

    # Return the index without creating a query engine
    # (query engines require an LLM to be configured)
    return VectorStoreIndex(nodes)


# Lazy initialization of RAG index
_rag_index = None


def _get_rag_index() -> VectorStoreIndex | None:
    """Get or create the RAG index (lazy initialization).

    Creates the index on first call and caches it for subsequent calls.
    """
    global _rag_index
    if _rag_index is None:
        try:
            _rag_index = _build_rag_index()
        except Exception as e:
            print(f"Warning: Failed to initialize RAG: {e}")
    return _rag_index


def search_internal_data(query: str) -> str:
    """Search the internal knowledge base using LlamaIndex RAG.

    This function queries the local vector store indexed with documents
    from the internal-data directory. It uses Ollama embeddings to find
    semantically similar documents.

    Args:
        query: The search query to execute against the knowledge base.

    Returns:
        The search results as a string containing relevant document chunks,
        or a message if no index is available or no documents are found.
    """
    index = _get_rag_index()
    if index is None:
        return "Internal knowledge base is not available. Please add markdown files to the internal-data folder."

    # Use retriever to get relevant nodes without requiring an LLM
    retriever = index.as_retriever()
    nodes = retriever.retrieve(query)

    if not nodes:
        return "No relevant documents found for the query."

    # Combine the retrieved node contents
    results = []
    for node in nodes:
        results.append(node.get_content())

    return "\n\n---\n\n".join(results)
