from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ModelSpec:
    repo_id: str
    description: str


# Change this alias to pick a different default model for the whole project.
DEFAULT_MODEL_ALIAS = "gpt-oss-20b"

# These are examples of open-weight chat models that are easy to try on the Hub.
# Availability through Inference Providers can change over time, so you can always
# pass a full model id on the CLI instead of using one of these aliases.
PRESET_MODELS: Dict[str, ModelSpec] = {
    "gpt-oss-20b": ModelSpec(
        repo_id="openai/gpt-oss-20b",
        description="Strong reasoning-oriented open-weight model.",
    ),
    "qwen2.5-7b": ModelSpec(
        repo_id="Qwen/Qwen2.5-7B-Instruct",
        description="Solid general-purpose instruct model with lower cost than larger models.",
    ),
    "qwen2.5-coder-7b": ModelSpec(
        repo_id="Qwen/Qwen2.5-Coder-7B-Instruct",
        description="Code-focused model for programming help and code generation.",
    ),
    "mistral-7b": ModelSpec(
        repo_id="mistralai/Mistral-7B-Instruct-v0.3",
        description="Compact instruct model that is widely used for experimentation.",
    ),
}

ROUTING_POLICIES = ("cheapest", "fastest", "preferred", "none")


def resolve_model_id(model_or_alias: str, routing: str = "cheapest") -> str:
    """Resolve an alias to a Hugging Face model id.

    `routing` controls Hugging Face provider selection. According to the docs,
    suffixes like `:cheapest` and `:fastest` can be appended to a model id.
    We only append a suffix if the caller passed a plain model id or an alias.
    """
    spec = PRESET_MODELS.get(model_or_alias)
    model_id = spec.repo_id if spec else model_or_alias

    # Keep explicit provider/routing choices untouched, e.g.
    # `openai/gpt-oss-20b:cheapest` or `openai/gpt-oss-20b:sambanova`.
    if routing != "none" and ":" not in model_id:
        return f"{model_id}:{routing}"
    return model_id
