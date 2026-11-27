# workflows/

Reusable, step-by-step processes, written in Markdown so that a teammate or a Claude Code session can follow them. Examples: "analyse a challenge brief", "evaluate options with Eevo", "prepare the final submission".

- One workflow per file, named for what it does: `analyse-challenge.md`, `prepare-pitch.md`.
- Each workflow says what it needs as input (usually files in `resources/` or `data/`), lists numbered steps, and names where its output goes (`drafts/` or `outputs/`).
- To run one with Claude Code: *"Follow workflows/analyse-challenge.md for the Upright challenge."*
- Improve a workflow when it fails you. Don't fork a copy.
