from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from typing import List

from dotenv import load_dotenv
from huggingface_hub import InferenceClient
from huggingface_hub.utils import HfHubHTTPError, InferenceTimeoutError
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .models import DEFAULT_MODEL_ALIAS, PRESET_MODELS, ROUTING_POLICIES, resolve_model_id

console = Console()


@dataclass
class GenerationSettings:
    model: str
    routing: str
    max_tokens: int
    temperature: float
    system_prompt: str | None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hf-llm",
        description="Try multiple Hugging Face LLMs from one small uv-managed Python project.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list-models", help="Show the preset model aliases from models.py")

    ask = subparsers.add_parser("ask", help="Send one prompt and print one answer")
    add_shared_generation_args(ask)
    ask.add_argument("--prompt", required=True, help="The user prompt to send")

    chat = subparsers.add_parser("chat", help="Run an interactive chat session")
    add_shared_generation_args(chat)

    return parser


def add_shared_generation_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL_ALIAS,
        help=(
            "Model alias from models.py or a full Hugging Face model id. "
            f"Default: {DEFAULT_MODEL_ALIAS}"
        ),
    )
    parser.add_argument(
        "--routing",
        default="cheapest",
        choices=ROUTING_POLICIES,
        help="Provider routing policy appended to the model id. Default: cheapest",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=400,
        help="Maximum number of output tokens to request. Default: 400",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Sampling temperature. Default: 0.7",
    )
    parser.add_argument(
        "--system",
        dest="system_prompt",
        default="You are a helpful assistant.",
        help="Optional system prompt",
    )


def get_token() -> str:
    load_dotenv()
    token = os.getenv("HF_TOKEN")
    if token:
        return token

    console.print(
        Panel(
            "Missing [bold]HF_TOKEN[/bold]. Copy [.env.example] to [.env] and paste your token there.\n"
            "You can create a token at: https://huggingface.co/settings/tokens",
            title="Token required",
            border_style="red",
        )
    )
    raise SystemExit(1)


def make_client(token: str) -> InferenceClient:
    return InferenceClient(api_key=token)


def list_models() -> None:
    table = Table(title="Preset models")
    table.add_column("Alias", style="bold")
    table.add_column("Model id")
    table.add_column("Description")

    for alias, spec in PRESET_MODELS.items():
        table.add_row(alias, spec.repo_id, spec.description)

    console.print(table)
    console.print(
        "\nPass [bold]--model full/owner-model-id[/bold] to try a model that is not in models.py."
    )


def build_messages(system_prompt: str | None, user_prompt: str) -> List[dict[str, str]]:
    messages: List[dict[str, str]] = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})
    return messages


def extract_text(response: object) -> str:
    try:
        content = response.choices[0].message.content
    except (AttributeError, IndexError, TypeError) as exc:
        raise RuntimeError(f"Unexpected response shape: {response!r}") from exc

    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: List[str] = []
        for item in content:
            text = getattr(item, "text", None)
            if text:
                parts.append(text)
            elif isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
        if parts:
            return "\n".join(parts)
    return str(content)


def run_completion(
    client: InferenceClient,
    *,
    settings: GenerationSettings,
    messages: List[dict[str, str]],
) -> str:
    model_id = resolve_model_id(settings.model, settings.routing)
    response = client.chat_completion(
        model=model_id,
        messages=messages,
        max_tokens=settings.max_tokens,
        temperature=settings.temperature,
    )
    return extract_text(response)


def print_hf_error(exc: Exception, model: str, routing: str) -> None:
    model_id = resolve_model_id(model, routing)
    body = (
        f"Request failed for [bold]{model_id}[/bold].\n\n"
        "Common causes:\n"
        "• the model is gated and you must accept its terms on the model page\n"
        "• the model is not currently available through Inference Providers\n"
        "• your token is missing/invalid\n"
        "• you hit free-tier credit or rate limits\n\n"
        f"Original error:\n{exc}"
    )
    console.print(Panel(body, title="Hugging Face error", border_style="red"))


def ask_command(client: InferenceClient, settings: GenerationSettings, prompt: str) -> None:
    model_id = resolve_model_id(settings.model, settings.routing)
    console.print(f"[bold]Using model:[/bold] {model_id}\n")

    try:
        answer = run_completion(
            client,
            settings=settings,
            messages=build_messages(settings.system_prompt, prompt),
        )
    except (HfHubHTTPError, InferenceTimeoutError, RuntimeError) as exc:
        print_hf_error(exc, settings.model, settings.routing)
        raise SystemExit(1)

    console.print(Panel(answer, title="Model response", border_style="green"))


def chat_command(client: InferenceClient, settings: GenerationSettings) -> None:
    model_id = resolve_model_id(settings.model, settings.routing)
    console.print(
        Panel(
            f"Interactive chat started with [bold]{model_id}[/bold].\n"
            "Type /exit to quit or /reset to clear the conversation.",
            title="Chat mode",
            border_style="blue",
        )
    )

    messages: List[dict[str, str]] = []
    if settings.system_prompt:
        messages.append({"role": "system", "content": settings.system_prompt})

    while True:
        try:
            user_prompt = console.input("\n[bold cyan]You[/bold cyan]> ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\nBye.")
            return

        if not user_prompt:
            continue
        if user_prompt == "/exit":
            console.print("Bye.")
            return
        if user_prompt == "/reset":
            messages = []
            if settings.system_prompt:
                messages.append({"role": "system", "content": settings.system_prompt})
            console.print("Conversation cleared.")
            continue

        messages.append({"role": "user", "content": user_prompt})

        try:
            answer = run_completion(client, settings=settings, messages=messages)
        except (HfHubHTTPError, InferenceTimeoutError, RuntimeError) as exc:
            print_hf_error(exc, settings.model, settings.routing)
            messages.pop()
            continue

        messages.append({"role": "assistant", "content": answer})
        console.print(f"\n[bold green]Assistant[/bold green]> {answer}")


def args_to_settings(args: argparse.Namespace) -> GenerationSettings:
    return GenerationSettings(
        model=args.model,
        routing=args.routing,
        max_tokens=args.max_tokens,
        temperature=args.temperature,
        system_prompt=args.system_prompt,
    )


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "list-models":
        list_models()
        return

    token = get_token()
    client = make_client(token)
    settings = args_to_settings(args)

    if args.command == "ask":
        ask_command(client, settings, args.prompt)
        return
    if args.command == "chat":
        chat_command(client, settings)
        return

    raise SystemExit(f"Unsupported command: {args.command}")
