# hf-llm-uv-starter

A tiny Python starter project, managed with **uv**, for trying different Hugging Face LLMs from the same codebase.

This project is aimed at a student workflow:
- create a free Hugging Face account
- create a **read** token
- put the token into a `.env` file
- run prompts against different hosted models
- switch models either in code or on the command line

## Important note about “free”

This setup uses Hugging Face's hosted inference route, not local model execution.
That means:
- you **can** start with a free Hugging Face account
- usage is limited by Hugging Face's current free monthly inference credits and rate limits
- some models are **gated** or not available through Inference Providers at a given moment
- for heavier usage, you may need paid credits or local inference

So this is best understood as a **starter for free experimentation**, not unlimited free API usage.

---

## 1. Create a Hugging Face account

1. Open: https://huggingface.co/
2. Click **Sign Up**.
3. Verify your email if requested.
4. Log in.

## 2. Create your API token

1. Open: https://huggingface.co/settings/tokens
2. Click **New token**.
3. Give it a name such as `hf-llm-uv-starter`.
4. Choose the **read** role.
5. Create the token and copy it.

Why `read`?
For this project, you only need to call models and read model metadata. You do **not** need a write token.

---

## 3. Install uv

Official docs: https://docs.astral.sh/uv/getting-started/installation/

### macOS / Linux

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Windows (PowerShell)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

## 4. Set up the project

In the project folder:

```bash
cp .env.example .env
```

Open `.env` and paste your token:

```env
HF_TOKEN=hf_your_real_token_here
```

Then install dependencies and create the environment:

```bash
uv sync
```

If you want uv to install Python automatically when needed, see:
https://docs.astral.sh/uv/guides/install-python/

---

## 5. Run it

### Show the preset model aliases

```bash
uv run hf-llm list-models
```

### Ask one question

```bash
uv run hf-llm ask --model gpt-oss-20b --prompt "Explain recursion with a Python example."
```

### Interactive chat

```bash
uv run hf-llm chat --model qwen2.5-7b
```

### Use a full Hugging Face model id directly

```bash
uv run hf-llm ask \
  --model Qwen/Qwen2.5-Coder-7B-Instruct \
  --prompt "Write a Python function that merges overlapping intervals."
```

---


## 5b. Simplest possible one-file example

If you want to see the LLM call directly in a single file, open:

```text
one_file_example.py
```

Run it with:

```bash
uv run python one_file_example.py
```

Inside that file you will see these parts very clearly:
- `MODEL = ...` where you switch the model
- `prompt = ...` where you define the input string
- `response = client.chat_completion(...)` which is the actual LLM call
- `reply = ...` which gives you the model output as a normal Python string

That file is meant to be the easiest place to start before using the CLI project structure.

---

## 6. How to switch models

You have **two** easy options.

### Option A: switch in the command line

Examples:

```bash
uv run hf-llm ask --model mistral-7b --prompt "Summarize the quicksort algorithm."
uv run hf-llm ask --model qwen2.5-coder-7b --prompt "Write tests for a stack class."
```

### Option B: switch in the code

Open:

```text
src/hf_llm_uv_starter/models.py
```

You will see:

```python
DEFAULT_MODEL_ALIAS = "gpt-oss-20b"
```

Change that line to another alias, for example:

```python
DEFAULT_MODEL_ALIAS = "qwen2.5-7b"
```

You can also edit the `PRESET_MODELS` dictionary in the same file to add your own favorites.

---

## 7. Routing policy: cheapest / fastest / preferred

The CLI supports:

- `--routing cheapest`
- `--routing fastest`
- `--routing preferred`
- `--routing none`

Example:

```bash
uv run hf-llm ask \
  --model gpt-oss-20b \
  --routing cheapest \
  --prompt "Give me three ideas for a student software project."
```

Why this exists:
Hugging Face supports routing policies like `:cheapest` and `:fastest` by appending a suffix to the model id. This project applies that for you.

If you want total control, you can also pass a model id that already includes a suffix yourself, such as:

```text
openai/gpt-oss-20b:cheapest
```

---

## 8. How to find free/open LLMs to try

A good workflow is:

1. Open the Hugging Face models page: https://huggingface.co/models
2. Filter for **Text Generation** or chat-capable models.
3. Use the **Inference Providers** filter so you are looking at models available through hosted inference.
4. Open a model page and check:
   - whether it has a widget / playground
   - whether the model is gated
   - the license
   - context length and capabilities
5. Try the model in the browser first, then copy the repo id into this project.

Useful pages:

- Models page: https://huggingface.co/models
- Inference Providers docs: https://huggingface.co/docs/inference-providers/index
- Model pages with inference support: https://huggingface.co/models?inference_provider=all
- Supported inference models overview: https://huggingface.co/inference/models
- Chat completion task docs: https://huggingface.co/docs/inference-providers/tasks/chat-completion

### Good beginner checks before you pick a model

Look for these signals:
- **open weights** or open model card
- **not gated**, if you want the smoothest setup
- has an **Inference Providers** widget or playground
- task is clearly **text-generation** / chat
- license is acceptable for your use

### Example model ids to try

These are included in `models.py` as aliases:

- `openai/gpt-oss-20b`
- `Qwen/Qwen2.5-7B-Instruct`
- `Qwen/Qwen2.5-Coder-7B-Instruct`
- `mistralai/Mistral-7B-Instruct-v0.3`

Model availability through hosted inference can change, so if one stops working, try another supported model from the Hub.

---

## 9. Project structure

```text
hf-llm-uv-starter/
├── .env.example
├── .python-version
├── README.md
├── pyproject.toml
└── src/
    └── hf_llm_uv_starter/
        ├── __init__.py
        ├── __main__.py
        ├── cli.py
        └── models.py
```

---

## 10. Commands you will probably use most

```bash
# install dependencies
uv sync

# show aliases
uv run hf-llm list-models

# single prompt
uv run hf-llm ask --model gpt-oss-20b --prompt "What is a monad?"

# interactive chat
uv run hf-llm chat --model qwen2.5-7b
```

---

## 11. Troubleshooting

### 401 Unauthorized

Usually means:
- `HF_TOKEN` is missing
- the token is invalid
- the token was copied incorrectly

### 403 Forbidden

Often means:
- the model is gated and you must accept its terms on the model page
- your account does not currently have access to that model

### 404 or model/provider errors

Often means:
- the model id is wrong
- the model is not currently available through Inference Providers
- the routing/provider choice is not available for that model

### 402 / rate limit / quota problems

Usually means:
- you ran out of free monthly credits
- you hit a rate limit
- the free tier changed

In that case:
- try a smaller/cheaper model
- use `--routing cheapest`
- wait and retry later
- or move to paid credits / local inference

---

## 12. Why this project uses `huggingface_hub`

The project uses `huggingface_hub.InferenceClient`, which is the most direct official Python path for Hugging Face-hosted inference in a small project.

That keeps the code easy to read while still letting you:
- switch models quickly
- stay on Hugging Face auth
- use chat completions with a small amount of code

---

## 13. Official references

Hugging Face
- Hub quickstart: https://huggingface.co/docs/huggingface_hub/quick-start
- User access tokens: https://huggingface.co/docs/hub/security-tokens
- Inference Providers overview: https://huggingface.co/docs/inference-providers/index
- Inference pricing / free credits: https://huggingface.co/docs/inference-providers/pricing
- Inference client docs: https://huggingface.co/docs/huggingface_hub/package_reference/inference_client
- Model search / inference on model pages: https://huggingface.co/docs/hub/models-inference
- Hub integration for provider-filtered model search: https://huggingface.co/docs/inference-providers/hub-integration

uv
- Installation: https://docs.astral.sh/uv/getting-started/installation/
- Working on projects: https://docs.astral.sh/uv/guides/projects/
- Installing Python with uv: https://docs.astral.sh/uv/guides/install-python/
