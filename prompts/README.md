# prompts/

LLM prompt templates. The app loads them by name: `core.prompts.load("system")` reads `prompts/system.md`, and `load("user", question=..., data=...)` fills in the `{placeholders}`.

- `system.md` is the app's system prompt and `user.md` is the user message template. The pipeline in `core/pipeline.py` uses both.
- Change prompts here, not in Python. Reload the Streamlit page after editing.
- To try a variant, add a new file (`system-v2.md`) and switch to it in code, instead of overwriting a prompt the demo depends on.
- Write a literal `{` or `}` as `{{` or `}}` in any template that is filled with placeholders.
- Prompts for Claude Code sessions (not the app) belong in `workflows/`.
