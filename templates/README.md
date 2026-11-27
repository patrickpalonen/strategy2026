# templates/

Reusable skeletons for documents we produce more than once: a one-page strategy summary, an option comparison, a pitch outline, a submission checklist.

- To use a template, copy it into `drafts/` (or `outputs/`) and fill it in. Never fill in the template file itself.
- Use clear headings and `{placeholders}` so a Claude Code session can fill it from a prompt like *"Fill templates/one-pager.md using drafts/pp-analysis.md."*
- These are document templates. LLM prompt templates the app loads live in `prompts/`.
