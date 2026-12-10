# LLM Conversation Tool Result Order Linter

**GOVIND AI LABS — Govind Singh Kushwah**

Validate fictional chat role sequences and match assistant tool-call identifiers to subsequent tool results.

## Quick Start

Python 3.10+; standard library only.

```sh
python main.py examples/input.json
python -m unittest discover -s tests -v
```

## Scope and Limitations

Simplified custom protocol, not a provider-specific API validator. Optional first system message, user/assistant turns, tool results must resolve pending IDs before another turn. No payloads, actual model calls or authorization enforcement.

## Research Context and Attribution

- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) — register #55, reported license: MIT; research reference only.
- [microsoft/autogen](https://github.com/microsoft/autogen) — register #57, reported license: CC-BY-4.0; research reference only.
- [ollama/ollama](https://github.com/ollama/ollama) — register #59, reported license: MIT; research reference only.

Independently written with AI assistance. No upstream source, assets, models or datasets copied or bundled. Upstream licenses remain unchanged. Original contribution: MIT, as authorized by the repository owner.

## Verification

See TEST_REPORT.txt. Remote GitHub CI not verified.

Original contribution: MIT (see LICENSE). Upstream licenses and attribution remain unchanged.
