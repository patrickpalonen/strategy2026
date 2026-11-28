# Submission checklist: {project name}

Copy this to `drafts/<initials>-submission.md` and fill it in. The platform write-up **is** the submission. Partners judge it for every challenge we pick.
Deadline: **Sun 15:00 EET (strict)**. Target: submitted by **14:30**.

## Write-up fields (platform: team → project)

- [ ] **Project name:** {name}
- [ ] **Tagline (one line):** {tagline}
- [ ] **Story**, in the platform's 4-part outline:
  - **The problem:** {who has it and why it matters, 1–2 sentences}
  - **What we built:** {what works today, concretely; partners judge what's built, not the roadmap}
  - **How it works (and what's AI about it):** {pipeline in plain words; name the data sources}
  - **What's next:** {2–3 bullets}
- [ ] **Cover photo:** a product screenshot (uploaded on the website)
- [ ] **Links:** Demo {url} · Repo {url} · Video {url, optional} · Slides {url, optional}
- [ ] **Challenge(s) picked** on the team page: {challenge}
- [ ] Claims marked as evidence vs assumption; sources named

## Final checks

- [ ] `main` runs: `pytest` passes; `streamlit run app/streamlit_app.py` works on a fresh pull
- [ ] Demo works offline with `USE_MOCK=1` (fallback if the Wi-Fi or API fails)
- [ ] No keys visible in the UI, repo, screenshots or slides
- [ ] Marked as submitted on the platform before 14:30 (`get_submission_status` confirms it)

## 5-minute demo script

1. Problem and who it's for (30 s)
2. Live demo: input → AI step → output with the value metric (2.5 min)
3. Business value: the number, and how we measured it (1 min)
4. What's next and the ask (30 s)
5. Q&A buffer

Presenter: {name} · Driver at the laptop: {name} · Fallback: mock mode / screenshots
