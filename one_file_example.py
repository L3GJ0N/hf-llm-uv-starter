from __future__ import annotations

import os

from dotenv import load_dotenv
from huggingface_hub import InferenceClient


# Load variables from .env
load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    raise SystemExit(
        "Missing HF_TOKEN. Copy .env.example to .env and paste your Hugging Face token there."
    )

# Switch the model here.
# You can use any Hugging Face model id that works with Inference Providers.
# Examples:
#   "openai/gpt-oss-20b:cheapest"
#   "Qwen/Qwen2.5-7B-Instruct:cheapest"
#   "mistralai/Mistral-7B-Instruct-v0.3:cheapest"
MODEL = "openai/gpt-oss-20b:cheapest"

# This is the exact user prompt string you send to the LLM.
prompt = "Explain recursion in simple words and include a tiny Python example."

# Optional system instruction.
system_prompt = "You are a helpful assistant for computer science students."

client = InferenceClient(api_key=HF_TOKEN)


# Small helper: make sure we always end up with a normal Python string.
def content_to_text(content: object) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            text = getattr(item, "text", None)
            if text:
                parts.append(str(text))
            elif isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
        if parts:
            return "\n".join(parts)

    return str(content)


# This is the LLM call itself.
response = client.chat_completion(
    model=MODEL,
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt},
    ],
    max_tokens=300,
    temperature=0.7,
)

# This is now a plain Python string containing the model's reply.
reply = content_to_text(response.choices[0].message.content)

print("=== MODEL ===")
print(MODEL)
print()
print("=== PROMPT ===")
print(prompt)
print()
print("=== REPLY ===")
print(reply)
print()

# From here on, reply behaves like any normal string.
another_string = f"The reply has {len(reply)} characters."
print("=== ANOTHER STRING ===")
print(another_string)
print()

# Example: use the first reply inside a second prompt.
follow_up_prompt = f"Turn the following answer into 3 bullet points:\n\n{reply}"
print("=== FOLLOW-UP PROMPT EXAMPLE ===")
print(follow_up_prompt)
