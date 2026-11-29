# Version log

All version updates and changes will be marked in here with a timestamp for time of commit to GitHub, brief description of what was changed or updated along with 'patch notes' and method of execution, review and steps taken.

**Rules** (rule 14 in [CLAUDE.md](../CLAUDE.md)):
- Version codes start at 1.00 and go up by 0.01 per update. Newest first.
- Add the entry **in the same commit** as the change. Label the newest version **Current** in place of its timestamp and commit hash: a commit can't contain its own hash. When the next version is added, replace the previous version's **Current** with its actual commit timestamp and hash.
- Each entry has: **Patch notes** (what changed), **Method** (how it was done), **Review / steps** (how it was checked).
- Revert: `git checkout <commit>` to look at a version, or `git revert <commit>` to undo it on `main`.

---

## 1.70: Current
- **Patch notes:** Removed obsolete pre-challenge wording ("revealed Saturday 10:00", "TBD", "once the challenge is known").
  - `README.md` now opens with a short InsightLabs / Atenos summary.
  - Edited: `CLAUDE.md` line 3, `resources/README.md`, `workflows/analyse-challenge.md`, and a comment in `.env.example`.
  - UI: "Obtaining insight" is now "Obtaining Insight" (app + test).
  - Added Patrick's presentation drafts (`drafts/pp-*` HTML/PNG/PPTX).
- **Method:** Text edits approved one by one with Patrick. No changes to `agents/` or any logic.
- **Review / steps:** `git grep` for the obsolete phrases; offline `pytest`.

## 1.69: 2026-11-29 13:30 +0200 · `8d19ab2`
- **Patch notes:** UI runs are now shared with every UI user through GitHub. Before this, a run started from InsightLabs existed only on the machine that ran it, so Patrick's run `srs-20261129T104606Z` didn't appear in Veikka's Recent insights.
  - `agents/records.py` (new): `publish` pushes a run's `simulation_rounds/<id>/` and `outputs/<id>/` to the branch **`srs-records`**; `sync` adds everyone's published runs to the local checkout.
    - Publishing builds the commit in a temporary index, so nobody's checkout, branch or staged files change. It runs the pre-commit secret check on exactly what it pushes, and retries if someone else pushed first.
    - Syncing only adds missing files. It moves a run's manifest and decision log forward in time only, and never touches a run that is live on this machine.
    - Mock runs stay local.
  - `agents/sim.py`: every real run shares itself when it releases its run lock (a round done, stopped or interrupted; COMP done; a whole agent-run), and after `approve`/`stop`. A failed publish never affects the run; it is retried with the next update.
  - `app/streamlit_app.py` (Workstream B, one marked hook): `shared_runs_synced()` runs `agents.records sync` at most once a minute, so teammates' runs appear in Recent insights.
  - `.gitignore`: new run folders (`simulation_rounds/srs-*/`, `outputs/srs-*/`) are ignored, so synced runs don't clutter `git status` or get committed to `main`. The two runs committed earlier stay tracked.
  - The skill and READMEs say records are shared automatically, no longer committed to `main`.
- **Method:** git plumbing (`read-tree`, `add -f`, `write-tree`, `commit-tree`, fast-forward push) on a dedicated branch, like the agents' own branches. No new dependencies.
- **Review / steps:** offline `pytest`: 119 passed, with 5 new tests on a local bare "GitHub" and two clones: publish then sync shows the run on the other machine, with the publisher's checkout untouched; both publish and nothing is lost; sync moves progress forward but never back or over a live run; mock runs stay local and failures never raise; the secret check blocks a leaked key.

## 1.68: 2026-11-29 12:42 +0200 · `b55f2d5`
- **Patch notes:** Home heading changed from "What strategic move are you weighing?" to "Simulate your next business decision."
- **Method:** `app/streamlit_app.py`: hero `<h1>` text, kept on two lines.
- **Review / steps:** Browser check of the home hero. `pytest`: 114 passed.

## 1.67: 2026-11-29 12:35 +0200 · `1fc0c65`
- **Patch notes:** Progress pages polished:
  - "Obtaining insight", "Your insight is ready" and the confirm card titles are exactly centred, with the dots hanging just outside the words.
  - The step chips stay on one line at equal height, with a check icon.
  - The progress label is centred.
  - Round cards no longer repeat the "Round N of 5 (…): srs-…" title; this also applies on the insight page.
  - The pop-up box no longer fades twice.
  - The stopped state shows one quiet "Last message" line instead of the raw log, with space before the round cards.
- **Method:** `app/streamlit_app.py`:
  - Hide Streamlit's 16 px `stHeaderActionElements` in `.obtain`, `.center` and `.hero`; absolutely positioned `.dots` inside `.ot`.
  - `.step` as nowrap flex with `CHECK_SM` SVG; centred `stProgress` label.
  - `round_md` drops the first `#` line.
  - `REVEAL_JS` skips `.pop` blocks.
  - `.lastlog` replaces `st.code`; `space(1.4)` after `needs_person`.
- **Review / steps:** Browser checks with a staged mid-run (rounds 1–2 copied from `srs-20261128T233124Z`), staged stopped and done logs, all deleted afterwards. Box, title, notify, chips, progress label, spend, alert and Resume all share one centre line; ready title, check and button 0 px off; chips 0 px overflow at 1024 px; no console errors. `pytest`: 114 passed.

## 1.66: 2026-11-29 12:31 +0200 · `bba72ba`
- **Patch notes:** The browser tab icon is now the IL mark on the blue gradient circle, replacing ◆.
- **Method:** New `app/assets/favicon.png` (256 px), rendered once with Pillow from the same paths and gradient as `LOGO_MARK`, drawn at 4× then downsampled. `st.set_page_config(page_icon=...)` points to it with a path relative to the app file (works on macOS and Windows).
- **Review / steps:** Checked the PNG by eye; the page's icon link serves it (200, image/png, 27 KB). `pytest`: 114 passed.

## 1.65: 2026-11-29 12:27 +0200 · `52e4f3e`
- **Patch notes:** New InsightLabs logo: a custom IL mark, an I with its foot sliced off and an L with its stem top sliced, along one diagonal with a thin gap. It's white on the blue gradient circle and exactly centred, replacing the typed "IL".
- **Method:** `app/streamlit_app.py`: `LOGO_MARK` inline SVG (two paths on a 100×100 grid, bounding box centred on 50,50, rounded joins), with `role="img"` and `aria-label="InsightLabs"` on the logo.
- **Review / steps:** Browser check with an enlarged preview; mark offset from the circle centre 0 px on both axes. `pytest`: 114 passed.

## 1.64: 2026-11-29 12:25 +0200 · `fe6bf66`
- **Patch notes:** Recent insights cards: smaller titles (15 px, at most three lines with the full text on hover), equal card heights, and the € change as a red or green pill labelled "3-year value" with room above the button. The ready-screen ✓ is now an exactly centred vector icon. A site-wide check found no other cramped or off-centre boxes.
- **Method:** `app/streamlit_app.py`: `.tile.recent .title` uses a line clamp with min-height, `.tile .stat` pill styles, and a `title` attribute for the full move; inline SVG check path drawn around the centre point.
- **Review / steps:** Measured in the browser: both recent cards 254 px tall, 18 px title→pill→button, the pill fits inside the card; check offset 0 px on a staged ready screen (log deleted afterwards). Insets on the insight page are 19–36 px; logo and info "i" within 0.4 px of centre. `pytest`: 114 passed.

## 1.63: 2026-11-29 12:21 +0200 · `3aa18aa`
- **Patch notes:** Suggested-move and recent-insight cards have more inner space: content starts 23 px from the edge instead of 7 px. The three suggested-move icons are now exactly centred in their boxes.
- **Method:** `app/streamlit_app.py`: card padding 8×6 px → 22 px. The ◈ ◎ ⬡ text glyphs (fallback fonts, off-centre shapes) are replaced by inline SVG icons drawn around the centre point (`ICONS`: diamond, target, hexagon) in the same blue.
- **Review / steps:** Measured in the browser: content inset 23 px on all five cards; SVG offset from the icon-box centre 0 px on both axes for all three. `pytest`: 114 passed.

## 1.62: 2026-11-29 12:19 +0200 · `a265e9b`
- **Patch notes:** The Back button is now level with the run date, and Settings is level with the logo, InsightLabs and "6 agents online". Both sat 8 px too high.
- **Method:** `app/streamlit_app.py`: Streamlit's -16 px bottom margin on markdown made the brand, pill and date blocks 16 px shorter than their text, so the rows' centre alignment was off. That margin is removed for those three blocks (`:has(> .brand)`, `:has(.pill)`, `:has(> .rundate)`); the date's inline style moved to a `.rundate` class.
- **Review / steps:** Measured centres in the browser: Back and date both 191.4 px; logo, brand, pill and Settings all 80.4 px; arrow and text inside Back within 0.5 px. `pytest`: 114 passed.

## 1.61: 2026-11-29 12:15 +0200 · `e240a9b`
- **Patch notes:** The Back button uses a proper arrow icon with space before the text. Suggested-move and recent-insight cards lift 6 px on hover with a deeper shadow and blue glow, and a thin blue gradient arc circles the card's edge (same style as the insight info icon). The cards' existing styles (top-edge hairline, icon glow) apply again.
- **Method:** `app/streamlit_app.py`: the card CSS targeted `stVerticalBlockBorderWrapper`, which Streamlit 1.67 no longer renders. The cards now use keyed containers (`tile-move-*`, `tile-recent-*`), styled through Streamlit's `st-key-*` class. The ring is a masked conic-gradient `::before` rotated by animating an `@property --ring` angle. Back button: `icon=":material/arrow_back:"`.
- **Review / steps:** Browser check: hover lifts the card (-6 px), the ring shows and rotates; Back has an 8 px gap between icon and text. `pytest`: 114 passed.

## 1.60: 2026-11-29 12:10 +0200 · `185dbef`
- **Patch notes:** Round by round headers (insight page and the progress screen): text vertically centred. The verdict is a small coloured badge in sentence case ("Pass with conditions") instead of all caps. Muted arrow that turns blue on hover, and a subtle border hover. Each round card fades in as one piece.
- **Method:** `app/streamlit_app.py`: expander `summary` CSS (padding, min-height, no inherited report line-height or paragraph margin); `round_label(n, verdict)` uses Streamlit `:colour-badge[...]`; `REVEAL_JS` treats expanders as single blocks.
- **Review / steps:** Browser check on `srs-20261128T233124Z`: label 18 px from top and bottom, badges render, a round opens with its full text. `pytest`: 114 passed.

## 1.59: 2026-11-29 12:04 +0200 · `e022d1e`
- **Patch notes:** Insight page metrics: the "?" tooltips showed engine method codes such as "param". Each now says what the number means and summarises how it moved: start to end, the biggest round, the likely end range, and that it is simulated, not a forecast. Hour changes show whole hours (+32 h/week).
- **Method:** `app/streamlit_app.py`: `MEANING` (one line per KPI), `metric_note(x)` built from `quantitative_results.json` (`initial`, `final`, `cumulative_change`, `per_round`), `delta_text` shared by the badge and the tooltip; €M values in tooltips use two decimals.
- **Review / steps:** Printed the notes for both recorded runs; hovered the tooltip on `srs-20261128T233124Z` in the browser. `pytest`: 114 passed.

## 1.58: 2026-11-29 11:19 +0200 · `4f2bddd`
- **Patch notes:** Switching report tabs (e.g. Action plan → Opportunities) now fades the new text in line by line, the same as scrolling.
- **Method:** `app/streamlit_app.py` `REVEAL_JS`: Streamlit reuses the same elements across tabs, so nothing left the screen. The MutationObserver now also watches `aria-selected`; on a tab switch it hides the new panel's blocks instantly and fades the on-screen ones in with the 70 ms stagger, before the browser paints.
- **Review / steps:** Browser check on `srs-20261128T233124Z`, switching Action plan, Opportunities, Risks and Summary: each switch reveals that tab's own text and everything on screen ends fully visible; no console errors. `pytest`: 114 passed.

## 1.57: 2026-11-29 11:16 +0200 · `0719499`
- **Patch notes:** Scroll-reveal animations across the app. Cards, blocks and report text fade in smoothly when they enter the screen and fade out once they leave it, so they fade back in on return. Report tabs reveal paragraphs and list items one by one, staggered; bordered cards fade as one unit.
- **Method:** `app/streamlit_app.py`: `REVEAL_JS` (IntersectionObserver plus a MutationObserver for blocks Streamlit adds later) sent once in the footer via `st.html(..., unsafe_allow_javascript=True)`. It sets `data-rv` = below/above/in, and CSS transitions opacity and an 18 px shift in the direction the block left; 70 ms stagger. Removed the old one-shot `fadeUp`. Off under prefers-reduced-motion.
- **Review / steps:** Browser checks on home, the recorded insight (all report tabs) and a staged running run: blocks reveal on scroll and tab switch, no re-fade on the 3-second refresh, no console errors; staged run deleted. Animation smoothness not judged by eye (browser pane was in the background). `pytest`: 114 passed.

## 1.56: 2026-11-29 11:01 +0200 · `4eccb7c`
- **Patch notes:** Insight page: the icon beside "Strategic move tested" is now an info "i" with a thin blue gradient ring turning around its edge, matching the Obtaining insight drum.
- **Method:** `app/streamlit_app.py`: ◆ replaced with a serif "i"; `.move .icon::before` conic-gradient arc masked to a ~2 px ring, reusing the `spin` keyframes (off under reduced motion).
- **Review / steps:** Browser check on the recorded insight `srs-20261128T185910Z`: icon and ring render, ring animates. `pytest`: 114 passed.

## 1.55: 2026-11-29 10:54 +0200 · `5be84fd`
- **Patch notes:** "Obtaining insight" box: the looping dots no longer push the heading down or wrap; a faint blue shimmer sweeps across the box while the agents work; the ripple rings around the drum stay inside the box.
- **Method:** `app/streamlit_app.py` CSS. Three fixed dots that only fade in (opacity keyframes) instead of changing `content`; `.obtain.working::after` gradient sweep (off under reduced motion); ripple max scale 1.55 → 1.2 and `overflow: hidden` on the box.
- **Review / steps:** Browser check with a staged running run: heading height constant across all dot frames, largest ripple 21 px inside the box top, shimmer animating; staged run deleted. `pytest`: 114 passed.

## 1.54: 2026-11-29 02:45 +0200 · `55bdb57`
- **Patch notes:** smaller, consistent headings in two simulation files written by `agents/sim.py`, after a UI check found them oversized in InsightLabs.
  - `round_summary.md`: the `# Round …` title and `##` sections are now bold labels, so an expanded round no longer repeats its title as a big heading.
  - `outputs/<sim_id>/monitoring_signals.md`: the page-size `# Monitoring signals` and per-signal `##` headings are now bold labels, matching the other deliverables in the Signals to watch tab.
  - Content is unchanged. Records written before this keep their old headings (write-once); the UI already shrinks the round summaries' headings.
- **Method:** a format-only change; a blank line after each label keeps lists and tables rendering.
- **Review / steps:** offline `pytest`: 114 passed. A fresh mock simulation was opened in the Streamlit UI (Signals to watch, Round by round) and looked right; it was deleted afterwards. No paid calls.

## 1.53: 2026-11-29 02:39 +0200 · `b16a122`
- **Patch notes:** records and deliverables of the first `agent-run` (no gates), `srs-20261128T233124Z`, started from the InsightLabs UI: "Planning to increase sales team funding to boost sales to US market amidst tariff changes".
  - All 5 rounds PASS WITH CONDITIONS; COMP-AGENT done, including the first `opportunities.md`. Cost $5.09.
  - The run stopped once in round 3 on gen-agent's daily call limit (fixed in 1.50) and resumed without repeating stages.
  - Headline [SIMULATED]: 3-year value EUR 82.86M → 81.43M. More than half of the loss is SEA margin, from sellers going US-first. Open-order delivery risk fell 1.03 → 0.59 EUR M, and Brno rose 376 → 408 h/week.
- **Method:** `python -m agents.sim auto`, run by the UI; all six gates are recorded in `decisions.jsonl` as `approved_by: agent-run (standing approval)`.
- **Review / steps:** every metric's per-round changes reconcile with initial → final; COMP's headline value matches the engine's final world state; no run lock left behind.

## 1.52: 2026-11-29 02:39 +0200 · `137b68b`
- **Patch notes:** `main` and `b/insight-ui` synced. The branch's UI work (1.48 "Obtaining insight" box, ready screen and completion alerts; 1.49 hidden form hint) joins `main`'s agent changes (1.50 daily call limit 60; 1.51 run lock). The InsightLabs UI now runs with the run lock.
- **Method:** `git merge --no-ff origin/main` on `b/insight-ui`, then `main` fast-forwarded to it. The only overlapping file was this log: entries ordered newest first, exactly one **Current**. App, agents and tests merged without conflicts.
- **Review / steps:** offline `pytest` on the merged tree before pushing; no force push.

## 1.51: 2026-11-29 02:35 +0200 · `fd82038`
- **Patch notes:** a run lock: only one orchestrator at a time per simulation. During the agent-run `srs-20261128T233124Z`, the UI and a terminal both resumed it. The fixed job ids prevented a double charge and the write-once guard stopped the duplicate, but only after it had started. Now the second run is refused up front.
  - `agents/sim.py`: `run`, `compare` and `auto` each hold `data/cache/srs-locks/<sim_id>.lock` (gitignored) and release it in `finally`. The lock is re-entrant inside one process (auto → run_round → compare), so clean runs behave exactly as before. A lock whose process is gone, or that is older than 12 hours, is stale and cleared automatically. The process check works on macOS and Windows; on Windows it doesn't use `os.kill`, which would end the process. Also new: `unlock <sim_id>` (refuses a live holder unless `--force`), and `status` shows `running_in`.
  - Docs: `agents/README.md` and the skill (what to do on "already running").
- **Method:** atomic create (`O_CREAT | O_EXCL`) with the holder's pid, host and start time.
- **Review / steps:** offline `pytest`: 113 passed, with 5 new tests: clean single-round and agent-run runs leave no lock; a second run is refused with nothing sent; stale locks (dead process, or too old) are cleared; the lock is released after an interruption and after an error; unlock. The UI uses this only once `b/insight-ui` picks up `main`.

## 1.50: 2026-11-29 01:52 +0200 · `b6ce51d`
- **Patch notes:** `MAX_CYCLES_PER_DAY` raised from 24 to **60** on all six agents. The agent-run `srs-20261128T233124Z` stopped in round 3 when gen-agent reached 24 calls for the day (13 loop cycles + 11 simulation jobs). The dollar limits are unchanged ($8 a day on gen, ver and coach; $5 on res, updater and comp), so spending stays capped; only the call count was limiting. `agents/README.md` is updated.
- **Method:** `maritime env set <agent> MAX_CYCLES_PER_DAY=60 --no-secret`, then a redeploy of all six. Only the README and this log change in git. (Numbered 1.50 because 1.48-1.49 are on `b/insight-ui`, not merged yet; on merge they go below this entry.)
- **Review / steps:** the new value was read back inside each running VM (`agents.common.MAX_CYCLES_PER_DAY`). No paid calls.

## 1.49: 2026-11-29 01:28 +0200 · `ee3e723`
- **Patch notes:** Hid Streamlit's "Press Enter to submit form" hint that appeared in the strategic-move search bar. Pressing Enter and clicking Get insight both still submit.
- **Method:** One CSS rule in `app/streamlit_app.py`: `[data-testid="InputInstructions"] {display: none}`. The element stays in the page, so form behaviour is unchanged.
- **Review / steps:** In the browser, the hint element is present with `display: none`, and pressing Enter in the search bar opened the live confirmation screen (cancelled, no run started). 109 offline tests passed (Get insight via the button).

## 1.48: 2026-11-29 01:25 +0200 · `0e2f78d`
- **Patch notes:** A clear journey from Get insight to the finished insight.
  - **Obtaining insight box:** after Get insight (and, in live mode, Start live simulation) a box pops up smoothly. It holds the spinning drum with three ripple rings pulsing out from it, and "Obtaining insight" with looping dots (none → . → .. → ...). The box is drawn once, outside the 3-second refresh, so it never re-pops. The round steps, progress bar, spend and round summaries update underneath it.
  - **Notify me button:** asks the browser for desktop-notification permission (shows "blocked" or "not supported" when that applies).
  - **Ready screen:** when the agents finish, the open page switches by itself within 3 s. A green check pops in with two light bursts, under "Your insight is ready" and a **View insight** button. At the same time:
    - a "Your insight is ready" toast appears
    - the browser tab title flashes "✓ Insight ready · InsightLabs" while the tab is in the background
    - a soft two-note chime plays
    - a desktop notification goes out if permission was given
    It announces once per run. The confirmation screen pops in the same way.
  - Routing: a finished run shows the ready screen until View insight is clicked (`seen=1` in the URL); opening an insight from Recent insights goes straight to it.
- **Method:** `app/streamlit_app.py`: `tracking_header()` (static box), the `tracking()` fragment (progress, switching on done), `ready_screen()` (CSS plus `st.html(..., unsafe_allow_javascript=True)` for title, chime and notification). Standard browser APIs only, no new dependencies.
- **Review / steps:** `tests/test_ui.py` adds the Obtaining insight box (staged running run) and extends the rehearsal test through the ready screen and View insight. 109 offline tests passed. In the browser: the dots cycle, the box stays the same element across refreshes, a staged run switched to the ready screen by itself (toast and tab title confirmed), View insight opened the insight, and a real click-through rehearsal ran Get insight → box → ready screen, with no console errors. Not checked: the desktop notification and the chime itself (the built-in browser blocks notifications and plays no sound), and a live paid run.

## 1.47: 2026-11-29 00:20 +0200 · `5ad9b99`
- **Patch notes:** Professional polish for the InsightLabs UI, plus an Opportunities tab.
  - **Vireon today orb:** a glossy ball with a reflection highlight, a breathing blue glow, a slow float and a light ring orbiting its edge. The 3-year value no longer wraps next to it.
  - **Surfaces:** a light hairline along the top edge of every card, KPI tile and move tile, plus soft depth shadows. On hover, cards lift with a blue edge and tile icons glow.
  - **Details:** a light sweep and a press effect on the primary button, a pulsing "agents online" dot, a gradient divider under the top bar, fade-up entrances, a slow sheen on the insight banner, blue text selection, a slim dark scrollbar and a footer ("InsightLabs · Strategic Response Simulation", "Simulated rehearsals, not forecasts · © year"). Every animation and transition switches off for users who prefer reduced motion.
  - **Opportunities tab** on the insight page, reading the new `opportunities.md` from 1.46. Tabs only appear when their file exists, so older runs show no empty tab.
- **Method:** CSS in `app/streamlit_app.py`, plus `footer()`, a divider in `top_bar()` and a data-driven tab list. `tests/test_ui.py` accepts 6 or more tabs. No new dependencies.
- **Review / steps:** 108 offline tests passed (the mock rehearsal now produces the Opportunities tab). Checked the orb, the card, the hover effect and the footer in the browser, with no console errors.

## 1.46: 2026-11-29 00:14 +0200 · `ab49051`
- **Patch notes:** COMP-AGENT now delivers **opportunities** next to risks: a new `outputs/<sim_id>/opportunities.md` (field `opportunities_md`).
  - It's evaluated like `contingencies_and_risks.md`, as its mirror image: the 3-6 most favourable opportunities the trajectory revealed or left unused (from reactions, feedback loops, alternatives not taken, its own recommendations, delayed consequences). Each one gives its evidence (round, reaction or event id); its potential value (engine figures where they exist, otherwise a provisional range tagged [ASSUMPTION], never invented numbers); what it takes to capture (prerequisites, owner, timing); what could stop it; and the trigger to act. They're ranked by value and feasibility, with no-regret moves named.
  - Changed: `agents/srs_instructions/comp.md`, the COMP output format (`agents/srs.py`), output validation (`core/srs_world.py`), deliverable writing (`agents/sim.py`), the test, and the COMP row in `agents/README.md`.
  - For Veikka: the Strategy Room UI shows deliverable tabs (`app/streamlit_app.py`); an "Opportunities" tab reading `opportunities.md` would show it. Not changed here (Workstream B).
- **Method:** the new field mirrors the existing risks deliverable end to end; comp-agent redeployed.
- **Review / steps:** offline `pytest` passed (a full mock run now checks for `opportunities.md`). Simulations already run (`srs-20261128T185910Z`) keep their 7 files; deliverables are never overwritten.

## 1.45: 2026-11-29 00:06 +0200 · `db1f047`
- **Patch notes:** The app is named **InsightLabs** (page title, brand and an "IL" logo). The subtitle is now "Our AI agents run simulations for your decision making." The insight tabs get more reading room: 1.9 line height, with larger gaps between paragraphs, bullets and lists.
- **Method:** Edited `app/streamlit_app.py` (copy and CSS). Also deleted a local mock rehearsal (`srs-20261128T213915Z-mock`: its records, outputs and run log) at Patrick's request. It was never committed.
- **Review / steps:** 4 UI tests passed. Checked the home page and the Summary tab in the browser: 31 px line height on 16 px text.

## 1.44: 2026-11-28 23:57 +0200 · `8e3d746`
- **Patch notes:** A simpler, more spacious UI with less text.
  - Removed the greeting, the live-run cost and time line under the search bar, the "5 rounds · 6 agents · ~60 min" tile labels, the cost and time paragraph on the confirmation screen, and several explanatory sub-lines (Vireon today card, progress caption, chart legend, coach card, footer).
  - "Frequently tested moves" is now "Suggested moves", and "Your recent insights" is now "Recent insights". The hero subtitle is one short sentence.
  - More whitespace: larger section gaps, roomier cards and tiles, and spacers between the insight page's blocks.
  - The confirmation click before a live run stays (rule: paid requests need a person's OK).
- **Method:** Edited `app/streamlit_app.py` (copy and CSS only). The agent-run route is unchanged.
- **Review / steps:** 4 UI tests passed. Checked the home and insight pages in the browser, with no console errors.

## 1.43: 2026-11-28 23:51 +0200 · `8cec608`
- **Patch notes:** The Strategy Room UI now runs the real agents and has a new look.
  - **Live by default:** Get insight now runs the six live Maritime agents. Before, it followed `USE_MOCK=1` in `.env` and silently ran a mock. The free mock is an explicit "Rehearsal mode" switch in Settings. A live run still needs one "Start live simulation" click on a confirmation screen showing about $5, the $15 cap and 45–75 min.
  - **Dark blue tech design**, inspired by a smart-home app reference: a navy gradient background, Plus Jakarta Sans, cyan-to-blue gradient buttons, glowing status dot ("6 agents online") and a spinning "drum" on the progress and confirmation screens.
  - **More personal:** a "Vireon Strategy Room" brand, a time-of-day greeting for the leadership team, a "Vireon today" card (3-year margin €82.9M, US duty, renewals, Brno hours), "Frequently tested moves" tiles and "Your recent insights" cards with their 3-year value change.
  - **Insight page:** the move with its final value and % change, the insight banner, a 3-year value chart with green (rose) and red (fell) segments, "Coach's next move" and "About this run" cards, 4 KPI tiles and the deliverable tabs.
  - **Laptop web:** a wide layout up to 1240 px that reflows below 900 px. Visible keyboard focus rings, the spin stops with reduced motion, and the colours keep readable contrast.
  - Replaced the deprecated `use_container_width` with `width="stretch"`.
- **Method:** Rewrote `app/streamlit_app.py` and `.streamlit/config.toml` (dark theme) with Claude Code. Same agent-run route and stops as 1.42, and no new requirements.
- **Review / steps:** `tests/test_ui.py` now checks that live is the default, that live Get insight shows the confirmation and starts nothing, a recorded insight, and a rehearsal end to end. 108 offline tests passed. Checked the home, settings, confirmation (then Cancel) and insight pages in the browser at 1440×900, with no console errors. No live run was started.

## 1.42: 2026-11-28 23:36 +0200 · `1529497`
- **Patch notes:** A leadership Streamlit UI ("Strategic Insight") for the six-agent SRS workflow.
  - One search bar ("What strategic move are you weighing?") and a blue **Get insight** button. There are example moves and an Options popover with live agents vs free rehearsal, an optional objective, the tariff-deal surprise and Maritime status.
  - Routed exactly like `agent-run "<action>"` in Claude Code: it starts `python -m agents.sim auto "<action>"` in the background and reads `simulation_rounds/<id>/` and `outputs/<id>/`. Live runs need a confirmation click (about $5, $15 cap). It stops for a person on the same events: PAUSED (accept and continue, or stop), INTERRUPTED (resume) and the spend cap (allow $25).
  - Progress: a round stepper, the current stage, spend so far and each finished round's summary. It refreshes every 3 s, and the URL keeps the run across page reloads.
  - Insight page: the move, the headline insight, 4 KPIs with their change, the 3-year value trajectory with its low–high band, and tabs for the summary, recommendations, action plan, risks, signals and round by round. Recent insights open from the home page.
  - Blue light theme in `.streamlit/config.toml`. `MARITIME_TOKEN` added to `.env.example`, so the `maritime` CLI works without an interactive login. `.claude/launch.json` previews on port 8503.
  - Supersedes the unmerged `b/srs-ui` branch (the earlier three-tab UI).
- **Method:** Rewrote `app/streamlit_app.py` with Claude Code (Streamlit and Altair, no new requirements). The UI imports only `core.config`. The CLI auth (`MARITIME_TOKEN`, `maritime whoami --json`) was taken from https://maritime.sh/docs/cli.md.
- **Review / steps:** `tests/test_ui.py` covers the home page, a recorded insight and a free rehearsal from Get insight to the insight page (it cleans up its records). 107 offline tests passed. Checked the home, options, progress (staged half-finished run) and insight pages in the browser at 1440×900, with no console errors. No live run was started and no paid calls were made.

## 1.41: 2026-11-28 23:10 +0200 · `393e4af`
- **Patch notes:** a general rule for all six agents: when a call's input would exceed a cost limit, the agent compacts the input step by step and calls as soon as it fits, instead of stopping.
  - `agents/common.py`: `fit_prompt()` runs inside every `ask_json` (the loop's gen, ver and coach cycles too). Steps: the original, then lossless whitespace compaction, then the caller's own steps. The output token cap and every budget stay unchanged.
  - `agents/srs.py`: `compact_levels()` gives simulation stages pivotal-data-safe steps: older history → all history to pivotal fields; world values only; secondary case sections dropped; long free text shortened. The action, objective, constraints, ids, numbers, parameters, metrics, pending consequences, decisions and the verifier's open conditions are never cut. The steps used are recorded in `meta.input_compaction`.
  - `agents/sim.py`: the orchestrator's `fit()` uses the same steps before upload and the VM's own estimate, so a job is refused only when no compaction fits (nothing is spent). COMP-AGENT is now covered too.
- **Method:** replayed the paid run's round 5 inputs: only GEN needed compaction ($0.451 → $0.446 of $0.45), by dropping older history detail.
- **Review / steps:** offline `pytest`: 105 passed, with new tests for least-harmful-first compaction that keeps pivotal data, refusal only when nothing fits, and the agent-level whitespace step. VMs redeployed.

## 1.40: 2026-11-28 23:03 +0200 · `fa283e3`
- **Patch notes:** two commands to run the Strategic Response Simulation:
  - **`agent-run "<strategic action>"`**: no gates. Rounds 1-5 and COMP-AGENT run back to back under one standing approval (`python -m agents.sim auto "<action>"`). Every gate is still written to `decisions.jsonl` with `approved_by: "agent-run (standing approval)"`. It stops for a person only when the verifier fails a round after its one correction (PAUSED), a stage can't finish (INTERRUPTED), or whole-simulation spend reaches the cap (`--max-cost`, default $15; typical full run ≈ $5). `python -m agents.sim auto <sim_id>` resumes; a resume never skips a pending human decision.
  - **`agent-run permissions "<strategic action>"`**: gated, as before. It stops after every round for approval (approve, modify, assumptions, more verification or stop) and asks again before COMP-AGENT. `agent: "<action>"` still works as its old name.
  - `agents/sim.py`: the new `auto` command; `approve(..., by=)` records who approved. The skill (`.claude/skills/srs-simulation/`) and `agents/README.md` document both commands.
- **Method:** `auto` drives the existing `start` / `run_round` / `approve` / `compare` functions from the manifest status, so the feedback loop, checkpoints and write-once records are unchanged.
- **Review / steps:** offline `pytest`: 103 passed, with 3 new tests (full no-gate run with recorded approvals and round inheritance; stop on a verifier FAIL and resume after a human accepts; spend cap). A mock `agent-run` through the command line completed all 5 rounds and COMP. No paid calls.

## 1.39: 2026-11-28 22:49 +0200 · `e13e487`
- **Patch notes:** COMP-AGENT's final analysis of `srs-20261128T185910Z` (approved in chat): 7 leadership deliverables in `outputs/srs-20261128T185910Z/`, plus `final_comparison.json`. COMP cost $0.35; total simulation cost $5.36 for 5 rounds + COMP. Headline: the surcharge held its governance but 3-year value fell EUR 82.86M → 81.40M; price protection rose 0.363 → 0.703, halving the surcharge recovery (EUR 0.47M → 0.22M); Brno stayed at the tripwire (376 → 379 h/week); SEA was untouched.
- **Method:** `python -m agents.sim approve` / `compare` on comp-agent's own VM. `quantitative_results.json` is computed by the engine, not by the model.
- **Review / steps:** COMP's headline figures checked against the final world state and engine metrics (all match); every metric's per-round changes reconcile with initial → final.

## 1.38: 2026-11-28 22:43 +0200 · `08415f3`
- **Patch notes:** round 5 (final) of `srs-20261128T185910Z`, approved in chat. Round cost $1.69, total $5.01. Awaiting approval for COMP-AGENT.
  - The first verification FAILED with 2 critical findings: RES understated the year-end Brno shutdown about 13-fold, and UPDATER's arithmetic left Brno at an invalid 408.5 h/week. The bounded correction redid RES, UPDATER and GEN once with the findings; the re-verification gave PASS WITH CONDITIONS, with Brno at 379 h/week (below its tripwire). Both attempts are kept (`*.attempt1.json`).
- **Method:** `python -m agents.sim approve` / `run` on the Maritime agents.
- **Review / steps:** first and final verification reports and the round summary read; 1 consequence (ACT-5) runs past the horizon.

## 1.37: 2026-11-28 22:31 +0200 · `098f2c7`
- **Patch notes:** round 4 of `srs-20261128T185910Z`, approved in chat. Verdict PASS WITH CONDITIONS; round cost $0.89, total $3.32. Brno is back above its tripwire (408 h/week). Awaiting approval for round 5.
  - Fix: COACH now gets the compact world view too (`agents/sim.py`). The `fit()` check from v1.34 refused its round 4 input at ~$0.301 of $0.30 before anything was sent; it now fits at ~$0.295.
- **Method:** `python -m agents.sim approve` / `run`; the round resumed at COACH after the fix, with no stage repeated.
- **Review / steps:** round summary read in full; offline `pytest`: 100 passed; the Python transition rejected 0 changes; 4 consequences are pending for round 5.

## 1.36: 2026-11-28 22:20 +0200 · `01b6d01`
- **Patch notes:** round 3 of `srs-20261128T185910Z`, approved in chat. Verdict PASS WITH CONDITIONS; round cost $0.87, total $2.43. Brno fell back below its tripwire (393 h/week) as the Tampere fitter was recalled. Awaiting approval for round 4.
- **Method:** `python -m agents.sim approve` / `run` on the Maritime agents, in one pass with no stops.
- **Review / steps:** round summary read in full; the Python transition rejected 0 changes; 3 consequences are pending for round 4.

## 1.35: 2026-11-28 22:08 +0200 · `1145b51`
- **Patch notes:** round 2 of `srs-20261128T185910Z`, approved in chat (`decisions.jsonl`). Verdict PASS WITH CONDITIONS; round cost $0.86, total $1.56. Round 1's open condition on the price-protection share was picked up and resolved by the updater (the verifier confirms the decomposition). Awaiting approval for round 3.
- **Method:** `python -m agents.sim approve` / `run` on the Maritime agents. The round resumed from GEN after the v1.34 fixes; RES and UPDATER were not re-run.
- **Review / steps:** round summary read in full; the Python transition rejected 0 changes; 3 consequences are pending for round 3.

## 1.34: 2026-11-28 21:37 +0200 · `4520752`
- **Patch notes:** fixes for two stops in round 2 of `srs-20261128T185910Z`. Neither cost anything; both were refused before the LLM call.
  - gen-agent's input (37.8k characters) hit its $0.45 job cap. GEN now gets a compact world view (`srs_world.brief(compact=True)`). A new `fit()` in `agents/sim.py` trims old history detail, then the fact sheet, to keep any job under its VM's cap, and refuses before uploading if it still won't fit. The caps are unchanged.
  - `agents/srs.py` built the mock reply even in real mode, so a mock-helper error could stop a paid job. Mocks are now built only in mock mode.
- **Method:** measured the round 2 GEN input by section: about $0.441 of $0.45 with full detail after the change.
- **Review / steps:** offline `pytest`: 100 passed, including a new test for `fit()`. VMs redeployed before round 2 resumes.

## 1.33: 2026-11-28 21:07 +0200 · `b377bae`
- **Patch notes:** round 1 of the first paid simulation, `srs-20261128T185910Z` (12% US separator surcharge), plus one fix.
  - `simulation_rounds/srs-20261128T185910Z/`: config, initial world, round 1 records. Verdict PASS WITH CONDITIONS; cost $0.71. Awaiting human approval for round 2.
  - Fix: the verifier's conditions and major findings from the last two rounds now reach the next round's agents (`history[].open_verifier_conditions` in `agents/sim.py`, plus a rule in `agents/srs_instructions/common.md`), so a questioned value can't be built on silently.
- **Method:** `python -m agents.sim run` on the five Maritime agents (Opus 5.5). The fix was found by reviewing round 1's verification report.
- **Review / steps:** round summary read in full; offline `pytest`: 99 passed. The VMs are redeployed so they get the instruction change before round 2.

## 1.32: 2026-11-28 20:25 +0200 · `ca673c1`
- **Patch notes:** a six-agent, five-round Strategic Response Simulation with one authoritative world state.
  - `agents/sim.py`: the orchestrator. `start` / `run` (one round: RES → UPDATER → Python transition → GEN → VER → one bounded correction → COACH → save) / `approve` / `stop` / `compare` / `status`. There is a human approval gate after every round and before COMP. Every stage is checkpointed, records are write-once, and decisions go to `decisions.jsonl`.
  - `core/srs_world.py`: `W(r+1) = T(W(r), A(r), R(r))` on the existing engine. Agents only propose changes. Python validates them (actor levers, unique ids, one change per source and parameter, action effects applied once), caps them, defers delayed effects to `pending` and recomputes every metric. It also produces `quantitative_results.json`, which reconciles initial to final.
  - `agents/srs.py` + `agents/srs_instructions/`: the stage jobs that run on each VM (`srs <job_id>` / `srs-status <job_id>` in `agents/server.py`). There are three new roles: `responder`, `updater` and `comparison`. gen, ver and coach keep their existing loop and instructions; VER also keeps its answer key, cited by number only.
  - `simulation_rounds/` (record layout), `.claude/skills/srs-simulation/` (`agent: "<action>"`), and updates to the docs in `agents/README.md` and `CLAUDE.md`.
- **Method:** reused `core/engine.py`, `srs_config.json`, `simulation.apply_shifts`/tripwires, and the agents' budget and LLM helpers. Agents talk over Maritime files and chat; GitHub holds only the record. GEN gets compact inputs, so its existing $0.45 job cap still fits.
- **Review / steps:** offline `pytest`: 99 passed, including 11 new tests in `tests/test_agents_sim.py`. They cover a full 5-round + COMP run, inheritance between rounds, pending effects that apply once, proposals that aren't realised early, a changed round 1 that changes round 2, the approval gate, no overwrite, resume without repeated stages, VER FAIL → one correction → pause, and double-counting rejection. No paid calls.

## 1.31: 2026-11-28 17:25 +0000 · `6161c15`
- **Patch notes:** CoachAgent promotes the generator prompt to version 6 (cycle `20261128T171854Z`, draft `drafts/agent-20261128T171854Z.md`). Changes: Tightened: shortened the job line and trimmed wording in rules 1-4, 6 and 7 without dropping any requirement or reason.; Tightened: merged rule 5's two sentences on internal actors into one and shortened its reason.; Tightened: compressed rule 8 into a single list of anchoring steps and shortened rule 11's reason.; Tightened rules 9 and 10 (rule 10 is the ending list) by cutting filler words.; Added to rule 5: flag any actor whose pay depends on which option wins (conflict of interest).; Added rule 12: when a key uncertainty may resolve within the horizon, test a staged alternative with a dated, observable release trigger that has a stated basis.; Added rule 13: rank on what differs. Name outcomes common to all options, and score the fixed variant of any option that fails on a fixable flaw.
- **Method:** Automated by coach-agent from a Verifier-APPROVED draft (11 of 15 criteria passed in all 3 runs (needs 10)).
- **Review / steps:** Pull request reviewed and merged by a human. Judged draft commit `f2e03d3`.

## 1.30: 2026-11-28 16:09 +0000 · `5d061f6`
- **Patch notes:** CoachAgent promotes the generator prompt to version 5 (cycle `20261128T160618Z`, draft `drafts/agent-20261128T160618Z.md`). Changes: Tightened: merged old rule 12 (inline arithmetic, inside/outside budget) into rule 4 (money recalculation), since both guard against wrong or hidden figures.; Tightened: merged the range and probability-basis part of old rule 10 into rule 9 (multi-world, overlap ranking), because they cover the same uncertainty handling.; Tightened: folded old rule 8 (break-evens, signals, limitations) and the switch-condition and no-regret parts of old rule 10 into one closing-output rule (new rule 10).; Tightened: shortened wording in rules 1-3 and 5-9 without dropping any intent or reason.; Added: extended rule 5 so actors include the company's own staff, executives and partners, whose incentives can oppose the move.; Added: new rule 11 on realistic lead times and fixed change windows, with effects shown in the round where they actually land.
- **Method:** Automated by coach-agent from a Verifier-APPROVED draft (10 of 15 criteria passed in all 3 runs (needs 10)).
- **Review / steps:** Pull request reviewed and merged by a human. Judged draft commit `002d819`.

## 1.29: 2026-11-28 18:01 +0200 · `1497e59`
- **Patch notes:** Daily spending limits (`DAILY_BUDGET_USD`) raised to $8 on all three agents: gen-agent from $3, ver-agent from $3, coach-agent from $2. ver-agent had used most of its $3 for the day. Cycle caps are unchanged (gen $0.45, ver $0.90, coach $0.30). At those caps, $8 is about 17 gen cycles, 8 verifications or 26 coach runs a day; `MAX_CYCLES_PER_DAY` (24) still applies. The `agents/README.md` table is updated.
- **Method:** `maritime env set`, then a redeploy of all three agents. Only the README changes in git.
- **Review / steps:** The new values were confirmed with `maritime env list` and inside each running agent after the redeploy.

## 1.28: 2026-11-28 17:50 +0200 · `414c995`
- **Patch notes:** Competitor facts in gen-agent's task, after two drafts in a row lost points over Tallgrass.
  - One draft had Tallgrass quoting separators and knowing which customers asked for price protection. The next (verdict `7225de2`, 8 of 15) tagged "Tallgrass has no 15% duty" as FACT.
  - `agents/generator/task.md` has a new "Competitors in the data" section, built from `us_pipeline_deals.csv` and `events_log.csv`:
    - Tallgrass, Keelson and Bramwell won only pump deals;
    - Cobalt Creek Process (8) and Northgate Separation (5) are the separator rivals;
    - the price rise and the second Tallgrass plant are listed;
    - the data says nothing on competitors' duty position, separator plans, quotes or knowledge.
  - One line in the lessons tells gen-agent that anything beyond those facts is an [ASSUMPTION], never a FACT.
  - The verifier gets the new section as part of its case data, so it can check correct citations. The lessons stay hidden from it.
- **Method:** Counted the pipeline deals by competitor and product line, and copied the two events. The answer key is unchanged.
- **Review / steps:** Offline `pytest`: 88 passed. Worst-case budgets still fit: gen-agent $0.428 of $0.45, ver-agent $0.879 of $0.90 for 3 runs. No paid calls.

## 1.27: 2026-11-28 17:31 +0200 · `910420e`
- **Patch notes:** `agents/generator/prompt.md` must always stay under 600 words.
  - `agents/coach_instructions.md` now tells the coach to tighten first: shorten and merge without losing meaning. Only then may it add at most two rules, and only if they're worth the words. Its change list must show what it tightened, then what it added.
  - `agents/coach.py` rejects any proposal of 600 words or more, counting the Version line, before it creates or pushes a branch.
  - A test checks that `prompt.md` on `main` is under 600 words, so hand edits are covered too.
  - The prompt is at 543 words (v4).
- **Method:** Rewrote the coach instructions; added a word check and `MAX_PROMPT_WORDS = 600` in `agents/coach.py`.
- **Review / steps:** Offline `pytest`: 88 passed, including 2 new tests (the current prompt is under 600 words; a 600+ word proposal is rejected and no branch is pushed).

## 1.26: 2026-11-28 15:21 +0000 · `c2875fc`
- **Patch notes:** CoachAgent promotes the generator prompt to version 4 (cycle `20261128T151757Z`, draft `drafts/agent-20261128T151757Z.md`). Changes: Added rule 11: test every alternative across the base world and at least one materially different world drawn from the data. Report results per world, and rank on downside and robustness when ranges overlap.; Added rule 12: show the inputs and arithmetic for each CALC and break-even inline, and state whether each cost is inside or outside the budget.; Rules 1-10 kept unchanged in substance. Rule 5 was split into two sentences for readability.
- **Method:** Automated by coach-agent from a Verifier-APPROVED draft (10 of 15 criteria passed in all 3 runs (needs 10)).
- **Review / steps:** Pull request reviewed and merged by a human. Judged draft commit `1515c02`.

## 1.25: 2026-11-28 15:10 +0000 · `7fa05ae`
- **Patch notes:** CoachAgent promotes the generator prompt to version 3 (cycle `20261128T143923Z`, draft `drafts/agent-20261128T143923Z.md`). Changes: Removed the Version line as instructed; kept rules 1-8 unchanged.; Added rule 9: date each baseline fact to its snapshot, tag post-snapshot developments SIMULATED, keep similar-looking series separate, and surface data conflicts instead of resolving them silently.; Added rule 10: give uncertain outcomes as ranges, state the basis of probabilities and thresholds, turn break-evens into dated switch conditions, and name actions that are robust across alternatives.
- **Method:** Automated by coach-agent from a Verifier-APPROVED draft (10 of 15 criteria passed in all 3 runs (needs 10)).
- **Review / steps:** Pull request reviewed and merged by a human. Judged draft commit `e4d6f2a`.

## 1.24: 2026-11-28 16:59 +0200 · `efc2c00`
- **Patch notes:** The coach no longer sees the answer key.
  - `agents/coach.py` used to send coach-agent each criterion's full text (the answer key) alongside the verifier's evidence. The first live promotion (branch `agent/coach-20261128T143923Z`, prompt v3) proposed a rule 9 that echoed the wording of answer-key criterion 4 ("final, flash or month-to-date").
  - The coach now gets only the verifier's quotes from the draft, without the approval-rule row.
  - The coach's version-log entry now labels the draft's commit "Judged draft commit". It used to call it the "Verifier result commit".
- **Method:** Changed the evidence line and the prompt heading in `agents/coach.py`.
- **Review / steps:** Offline `pytest`: 86 passed, including a new test. It approves a draft against a key with marker text, then checks that the coach's prompt has the draft quote but no key text and no approval rule. With the old code this test fails.

## 1.23: 2026-11-28 16:43 +0200 · `8e39bac`
- **Patch notes:** Token and budget settings tuned after live runs were cut off, plus two small fixes.
  - gen-agent: 20,000 tokens and a $0.45 cycle cap, up from 13,500 and $0.30 (worst case about $0.42), still at `medium` effort. The rejection lessons made drafts longer: one draft used $0.295 of the $0.30 cap, and the next was cut off at 13,500 tokens.
  - ver-agent: `medium` effort (was `high`), 12,000 tokens and a $0.90 cap, up from 10,000 and $0.75 (worst case about $0.87 for 3 runs). Its first verdict on draft `agent-20261128T143923Z` was cut off at 10,000 tokens, so no verdict was pushed. The verifier is now told to keep each evidence and note to at most 30 words, in its prompt and in `verifier_instructions.md`.
  - coach-agent: unchanged (`high`, 12,000 tokens, $0.30).
  - `python -m agents.loop --skip-gen` re-verifies the newest draft without paying for a new gen-agent cycle. The `agent-cycle` skill suggests it after a verifier failure.
  - `agents/README.md` matches all of the above.
- **Method:** Maritime env changes with `maritime env set`, confirmed with `maritime env list`. Code changes in `agents/verifier.py`, `agents/verifier_instructions.md`, `agents/loop.py` and the skill.
- **Review / steps:** Offline `pytest`: 85 passed, including a new test that `--skip-gen` never starts gen-agent. gen-agent's new settings were confirmed inside the running agent, and its first draft at 20,000 tokens completed for $0.352.

## 1.22: 2026-11-28 16:18 +0200 · `daec7be`
- **Patch notes:** Case data, sources and the answer key are read-only for every agent. `agents/common.py` has a write allowlist, checked in `commit_and_push()` before `git add` and again on everything staged:
  - gen-agent may commit only `drafts/agent-*.md` on `agent/generator`;
  - ver-agent only `draft-results/draft-results.md` on `agent/verifier`;
  - coach-agent only `agents/generator/prompt.md` and `versions/README.md` on `agent/coach-*`.
  
  `data/`, `resources/`, `agents/generator/task.md` and `agents/generator/rulebook.md` are always refused, as are paths containing `..` and any other branch, including `main`. Outside git: the answer key is now mode 444 on ver-agent's VM and locally. Its checksum matches between the two, so it is unchanged.
- **Method:** One allowlist and check function in `agents/common.py`. The three agents already wrote only these files, so nothing changes in normal use; the check turns that convention into a hard stop.
- **Review / steps:** Offline `pytest`: 84 passed, including 11 new tests: 8 refused writes (data/vireon, a resources brief, task.md, a `..` path, the wrong agent's file, the rulebook, data via the coach, `main`), the allowed writes, and an extra staged file being refused. The full mock gen → ver → coach cycle still passes.

## 1.21: 2026-11-28 16:08 +0200 · `0341a02`
- **Patch notes:** ver-agent now sees the case data. Alongside the answer key and the draft, it receives the facts gen-agent was given: `agents/generator/task.md` from `main`, minus gen-agent's writing guidance (the challenge intro, "Output requirements" and "Lessons"). A new instruction line tells it to check claims against that data. A claim found there isn't fabricated, but a missing citation still counts against traceability. The reason: the second live draft (verdict `e680f03`, 4 of 15) was failed partly for "unsourced" facts that are in the data, such as Tallgrass Pump Works (`events_log.csv`, `us_pipeline_deals.csv`) and SEA price parity (`spearhead_market_comparison.csv`). The verifier also misjudged the tariff-end duty, which it couldn't check.
- **Method:** `reference_data()` in `agents/verifier.py` splits `task.md` by section and drops the guidance sections; it is one prompt block. One line added to `agents/verifier_instructions.md`. The answer key is unchanged.
- **Review / steps:** Offline `pytest`: 74 passed, including 2 new tests (the reference data contains the facts but not the guidance; the prompt order is key → reference data → draft). Budget: about $0.251 per run worst case. A typical run 3 still fits the $0.75 cap (about $0.72), but if runs 1 and 2 both use their full allowance, run 3 would be blocked. No paid calls.

## 1.20: 2026-11-28 14:25 +0200 · `9d9382c`
- **Patch notes:**
  - `agents/generator/task.md` has a new "Lessons from verifier rejections" section, based on the first live rejection: draft `agent-20261128T121927Z`, 3 of 15 criteria passed in run 1, verdict commit `9159e3b`. The lessons:
    - cite the file for every figure, since the reviewer can't see the datasets;
    - give a basis for probabilities;
    - play the rounds in the world where tariffs stay, and state how each alternative fares if they end;
    - treat the alternatives alike, compared over 3 years with one method;
    - show actors who lose pay pushing back;
    - give every revenue change a trigger, a mechanism and a basis for its size;
    - shipped orders keep their duty in later rounds;
    - say who, when and what it costs for any capacity increase;
    - label each figure's time status;
    - list what wasn't simulated.
  - `agents/verifier.py`: the pass count is now taken over the runs that actually happened. An early stop used to show "0 of 15" even when the run passed 3. Approval still needs all 3 runs.
  - `agents/README.md`: gen-agent runs at `medium` effort. At `high`, its reasoning used up the 13,500-token cap before the draft was done (the Maritime env was changed this session).
- **Method:** Edited the task, which is the team-owned input; the rulebook and the coached prompt are unchanged. Made a small fix in the verifier tally.
- **Review / steps:** Offline `pytest`: 72 passed, including a new test for the early-stop pass count. The generator's worst-case cost is $0.294 of its $0.30 cap, leaving room for about 4,100 more prompt characters. No paid calls for this change.

## 1.19: 2026-11-28 14:00 +0200 · `3b11d6a`
- **Patch notes:** Sturdier JSON parsing in `core/llm.py`, after a live gen-agent cycle failed with "did not return valid JSON".
  - `ask_json()` now also accepts a JSON object with text before or after it.
  - A reply that stops partway through because of the token limit is now reported as "cut off … before the JSON was complete". Before, it was reported as invalid JSON. The new `last_finish_reason` records why the reply stopped.
  - `agents/README.md` lists the new token caps (gen 13,500, ver 10,000, coach 12,000), notes that the VMs use the real Opus 5.5 price of $4/$20 per million tokens, and adds two setup notes: an unset `AGENT_MOCK` means mock mode, and env changes need a redeploy (`--reload` doesn't reach the running server).
  - Not in git: the Maritime env on all three agents was fixed (`AGENT_MOCK=0`, the five model settings set separately, the new token caps).
- **Method:** Small change in `core/llm.py` (Workstream A). The SRS app also uses it, and replies that were already valid parse as before. No new dependencies.
- **Review / steps:** Offline `pytest`: 71 passed, including 2 new tests (text around the JSON, a cut-off reply). The token caps fit the cycle caps: gen ~$0.29 of $0.30, ver ~$0.71 of $0.75, coach ~$0.27 of $0.30.

## 1.18: 2026-11-28 13:59 +0200 · `ffcebd4`
- **Patch notes:** Fixed rulebook for gen-agent: `agents/generator/rulebook.md` sets its scope (one simulation of the task's move and alternatives, case data only, JSON only) and guidelines for speed (brief reasoning, reuse the task's figures, 2-3 actors per alternative per round, ~1,800 words, what to cut first) and effectiveness (priority order when short of tokens, a pre-return quality check). `agents/generator.py` sends it before the coached `prompt.md`; the CoachAgent can't change it (it still edits only `prompt.md`). If they conflict, the rulebook wins on scope and format, the task on facts.
- **Method:** One new file, one constant (`RULEBOOK_PATH` in `agents/common.py`), 3 lines in the generator. Missing rulebook falls back to the prompt alone. No new dependencies. ~380 words added to the system prompt.
- **Review / steps:** Offline `pytest`: 69 passed, including a new test that the rulebook is sent first. No paid calls; effect on draft quality and verifier pass rate not yet measured.

## 1.17: 2026-11-28 13:27 +0200 · `8e98d3d`
- **Patch notes:** One command runs a whole agent iteration. Typing "gen-agent: run one cycle" to Claude Code (the project skill `.claude/skills/agent-cycle/`) runs `python -m agents.loop`:
  - gen-agent runs, and its new draft must be on `agent/generator`;
  - ver-agent then judges that draft, and its verdict for that draft must be on `agent/verifier`;
  - REJECTED stops the iteration and links the verdict commit as the failure record on GitHub;
  - APPROVED checks the draft at the judged commit, runs coach-agent and prints the proposed prompt diff and version entry.
  
  Claude then judges the promotion and asks before merging. It never merges on its own. The paid "run one cycle" message is resent only if a free `status` check shows the first one never arrived, so Maritime timeouts can't start two cycles.
- **Method:** `agents/loop.py` uses the `maritime` CLI and git only (the `gh` token can't read pull requests). The skill describes the result handling and the merge procedure. No new dependencies.
- **Review / steps:** Offline `pytest`: 68 passed, including 4 tests on the resend guard and on waiting for a cycle to finish. The GitHub checks (`fetch`, `exists`, reading the verdict) were run against the real branches. The paid chain wasn't run.

## 1.16: 2026-11-28 12:54 +0200 · `4563c99`
- **Patch notes:** The generator agent now works on the Atenos/Vireon challenge, not the pre-challenge placeholder.
  - `agents/generator/task.md`: the Strategic Response Simulation task. It has the same move, alternatives A/B/C, actors and 3 rounds as `data/vireon/srs_config.json`, the reference figures for the US separator book, the starting state, output rules (FACT/CALC/ASSUMPTION/SIMULATED tags, break-evens, limitations, a length cap) and the case fact sheet. The figures, starting state and fact sheet are generated from `core/vireon.py` (`initial_state()` and `fact_sheet()`).
  - `agents/generator/prompt.md`: Version 2, with 8 rules (each with its reason) matched to the verifier's 15 criteria.
  - `agents/generator.py`: new draft format (move, baseline, alternatives, rounds per alternative, comparison, sensitivities, recommendation, signals, limitations) and a readable markdown renderer. The verifier still reads the JSON block.
  - `agents/common.py`: `valid_idea()` checks the new shape: at least 2 alternatives and 2 rounds, plus a comparison, sensitivities and limitations. Old drafts that are just a list of rules fail it.
  - Cycle budgets on the Maritime VMs (`CYCLE_BUDGET_USD`): gen-agent $0.25 → $0.30, ver-agent $0.60 → $0.75, coach-agent $0.25 → $0.30. The `agents/README.md` table is updated to match.
  - `agents/verifier.py` and `agents/coach.py`: the result records how many criteria passed, and the Coach's pull request and version-log text now say "N of 15 passed (needs 10)" instead of "every criterion passed".
- **Method:** Reused `core/vireon.py` and `srs_config.json` so the agent and the SRS app test the same move. No new dependencies.
- **Review / steps:** Offline `pytest`: 64 passed. The full mock cycle runs through to a promotion request, and a new test checks that old drafts that are just a list of rules are rejected. Worst-case budget estimates: generator $0.22 per cycle against a $0.25 cap; verifier $0.22 per run against $0.75 for 3 runs. New env values confirmed with `maritime env list`. No paid calls.

## 1.15: 2026-11-28 11:56 +0200 · `b3238ae`
- **Patch notes:** Verifier approval threshold. The answer key can now contain one "Approval rule" line ("N. Approval rule: ... at least K of ..."). With that line, a draft is approved when at least K of the judged criteria pass, instead of all of them. A criterion still counts as passed only when it passes in every run. The verifier code computes the rule; the model never judges it. The rule shows up as its own row in the result table. Early stopping now halts once fewer than K criteria can still pass. Without the line, every criterion must pass, as before. The Coach now quotes only the criteria that passed. The answer key on ver-agent (outside git) now has 15 verification criteria plus rule 16: approval needs at least 10 of criteria 1–15.
- **Method:** `split_approval_rule()` added to `agents/verifier.py`; small filter in `agents/coach.py`; 3 tests added to `tests/test_agents.py`. No new dependencies.
- **Review / steps:** offline `pytest`: 63 passed. Parsed the real answer key: 15 judged criteria, threshold 10, rule id 16. No paid calls.

## 1.14: 2026-11-28 11:38 +0200 · `6a37ba7`
- **Patch notes:** coordination board update (workspace only). T2–T5 are marked done and T6 mostly done; T1 is waiting for Veikka's review of the contract (now on main). Added the mock replay finding to the open questions.
- **Method:** edited `drafts/pp-coordination.md` after merging `a/srs-engine` into main (fast-forward).
- **Review / steps:** offline `pytest`; pre-commit hook.

## 1.13: 2026-11-28 11:36 +0200 · `f857be3`
- **Patch notes:** the Strategic Response Simulation backend (tasks T3–T5 from the blueprint).
  - `core/engine.py`: deterministic engine (parameters in, € out): open-order margin, US separators/pumps/service, SEA, Harbor Ridge rebate, Brno delivery risk, 3-year value, break-even scan.
  - `core/vireon.py`: the data pack loader (config, constants, starting state, the fact sheet the AI roles see).
  - `core/simulation.py`: the orchestrator. Alternatives run in parallel threads, rounds in sequence: surprise → GEN → VER (Python checks + LLM, medium effort) → engine → COACH; then COMPARE explains the engine's ranking. JSON is checked with one retry, the per-run spend cap is enforced, and failures become errors, never crashes. Can record live replies for replay.
  - `prompts/srs_gen.md`, `srs_ver.md`, `srs_coach.md`, `srs_compare.md`: the four role prompts.
  - `core/mock.py`: `simulate()` replays `data/fixtures/vireon_srs_script.json` (hand-written replies) through the real engine, with no API calls.
  - `core/llm.py`: `thread_usage()`, per-thread usage, so cost tracking works with parallel calls.
  - `tests/test_core_srs.py`: 12 tests (README facts, 31% → 18% margin, break-even, mock shape, 3×3 rounds with a stubbed LLM, VER rules, reserve trigger, spend cap, role settings).
- **Method:** built from `drafts/pp-srs-quant-spec.md` and `data/vireon/srs_config.json`. Reuses `llm.ask_json`, `prompts.load` and the reasoning-effort pattern from `agents/common.py`. No new dependencies.
- **Review / steps:** offline `pytest` (all pass). The mock replay ranks B ≈ C > A with the tariff deal and C > B > A without it; the on-paper break-even (B beats A below about 5.5% duty) matches the proposal's own tripwire (5%). No paid calls.

## 1.12: 2026-11-28 11:35 +0200 · `c7623ae`
- **Patch notes:** shared interface for the Strategic Response Simulation (shared files; Veikka to review).
  - `core/contract.py`: new types `Metric` (with a `kind` label: FACT / DERIVED / ASSUMPTION / AI_HYPOTHESIS / SIMULATED), `Reaction`, `Round`, `AlternativeRun`, `SimulationRequest`, `SimulationResult`, and `get_simulator()` (mock replay or live). `Query`/`Result`/`get_runner` are unchanged.
  - `core/config.py` + `.env.example`: `SRS_MODEL_GEN/VER/COACH/COMPARE` (empty = `OPENROUTER_MODEL`) and `SRS_MAX_COST_USD` (per-run spend cap, default 3).
- **Method:** implements blueprint §5 (`drafts/pp-srs-blueprint.md`), so the UI can be built against `get_simulator(mock=True)`.
- **Review / steps:** offline `pytest`; the existing contract tests still pass.

## 1.11: 2026-11-28 11:29 +0200 · `3de5c0c`
- **Patch notes:** the SRS data pack and quant spec (task T2 from the blueprint; workspace files only).
  - `data/vireon/srs_config.json`: alternatives A/B/C with policies and levers; 8 actors with briefs and evidence; 12 parameters with baseline, bounds and source; user assumption ranges (low/base/high); constants from the CSVs; 3 rounds with the scripted R2 tariff-deal surprise; 6 decision triggers mapped to `instruments.csv`.
  - `drafts/pp-srs-quant-spec.md`: the engine formulas, the data checks and the starting values per alternative.
- **Method:** derived from the Vireon CSVs and README with short Python checks. Spend-effectiveness ranges are marked as assumptions.
- **Review / steps:** checked that the margin formula reproduces 31.0% / 18.0% on the €6.2M open orders, and that the protection share (36.3%), Brno hours (376) and renewals (84.2%) match the CSVs; offline `pytest`; pre-commit hook.

## 1.10: 2026-11-28 11:25 +0200 · `22e0159`
- **Patch notes:** the Atenos SRS implementation blueprint and decisions (workspace files only, no code changes).
  - `drafts/pp-srs-blueprint.md`: the approved blueprint, covering scope, simulation method and architecture, AI roles and models, quant method, the proposed `contract.py` shape, UX and demo, tasks T1–T11, git strategy, cost, risks and session handoffs.
  - `drafts/pp-coordination.md`: decisions D5–D10 (Patrick approved the six defining questions; Veikka still has to confirm). Tasks T1–T11 added. The OpenRouter credit is marked approved, and the Maritime VM status is noted.
- **Method:** a read-only audit in the PM session (plan mode): the code in `core/` and `agents/`, the challenge PDF, the Vireon data README, the prompthack and Maritime MCPs (read-only), and OpenRouter pricing from a web search.
- **Review / steps:** offline `pytest` run; pre-commit hook ran; only workspace files and this log changed. No paid API calls.

## 1.09: 2026-11-28 10:52 +0200 · `9dace45`
- **Patch notes:** the Vireon mock dataset is now in the repo at `data/vireon/`: 31 CSV files plus the README (data dictionary) that came with them, so both teammates and the app read the same files.
  - `data/README.md`: dataset log row with the source.
- **Method:** Copied unchanged from the organisers' Vireon mock data ZIP (already downloaded to the gitignored `data/raw/vireon/`). 324 KB in total, under the 5 MB limit in `data/README.md`. Mock data (the ECB FX file is public), and the repo is private.
- **Review / steps:** Checked the file count (31 CSVs) and size; pre-commit hook ran; offline `pytest` run before the push.

## 1.08: 2026-11-28 10:50 +0200 · `b586d45`
- **Patch notes:** challenge pick and case research (workspace files only, no code changes).
  - `resources/atenos-brief.md`, `resources/viran-brief.md`, `resources/maritime-brief.md`: the three challenge briefs, saved word for word with prize and judges' notes.
  - `drafts/pp-challenge-analysis.md`: the three challenges scored on 5 criteria (Atenos 21, Viran 18, Maritime 14), with a one-screen brief for Atenos.
  - `drafts/pp-vireon-findings.md`: the Vireon case findings (eight hidden traps, with sources) and the recommended demo setup: the €6M Southeast Asia spearhead move, 3 alternatives, 6 actors, 3 rounds, and the value metric.
  - `drafts/pp-coordination.md`: decisions D3 (Atenos is the main challenge) and D4 (the demo move), both waiting for vk to confirm; task statuses updated.
- **Method:** Briefs and team status read from the prompthack MCP (read-only). The Vireon PDFs and mock data were downloaded from the organisers' links into `data/raw/vireon/` (gitignored, not committed), then read and analysed with shell tools.
- **Review / steps:** Checked that `data/raw/` is gitignored; pre-commit hook ran; only workspace files and this log changed. No paid API calls.

## 1.07: 2026-11-28 10:04 +0200 · `e23c22d`
- **Patch notes:**
  - **Model and effort:** all three agents are configured for `anthropic/claude-opus-5.5` with **high reasoning effort**, sent as OpenRouter's `reasoning.effort`.
    - The effort is set per agent with `AGENT_REASONING_EFFORT`.
    - `xhigh` and `max` need `AGENT_ALLOW_EFFORT_ESCALATION=1`.
  - **No temperature:** Opus 5.5 doesn't support it. The Verifier's `temperature=0` was removed.
  - **Cost saver:** the Verifier stops after the first run that fails a criterion, since approval is then impossible.
  - **Startup:** an agent refuses to start on a bad effort value, and logs its effort, token limit and budget.
  - **Per-VM settings** (Maritime env):

    | Agent | `AGENT_MAX_TOKENS` | `CYCLE_BUDGET_USD` | `DAILY_BUDGET_USD` |
    |---|---|---|---|
    | gen-agent | 8000 | 0.25 | 3 (was 10) |
    | ver-agent | 7000 | 0.60 | 3 |
    | coach-agent | 8000 | 0.25 | 2 |

    All three also get prices 4/20 USD per 1M tokens and a 180 s timeout.
- **Method:** Inspected the live setup:
  - **Runtime:** Maritime "custom" containers running our Dockerfile, with no framework.
  - **Instruction files:** sent as-is as the system prompt, and none had YAML frontmatter.
  - **Reasoning effort:** wasn't being sent.
  - **Mock mode:** all three agents were in it.
  - **Network allowlist:** Maritime reports `enforcement: active`.
  - **Model data:** OpenRouter lists Opus 5.5 with mandatory reasoning, efforts `low` to `max`, and no temperature support.

  Code changed only in `agents/common.py`, `agents/verifier.py` and `agents/server.py`, with no new dependencies.
- **Review / steps:**
  - Offline tests: 48 passed. New tests check the exact SDK call (`extra_body.reasoning.effort`, temperature omitted), the escalation opt-in, and the Verifier stopping early.
  - Paid API calls: none made.

## 1.06: 2026-11-28 09:24 +0200 · `41e54ea`
- **Patch notes:** PM kit for the day of the challenge reveal (workspace files only, no code changes).
  - `drafts/pp-coordination.md`: coordination board with the timeline and internal deadlines (EET), the default task split, a decision log (D1–D2) and a task board.
  - `workflows/analyse-challenge.md`: 45-minute process to save the briefs, score the challenges on 5 criteria, pick one and log the decision.
  - `templates/submission-checklist.md`: write-up fields from the platform's guide, final checks and a 5-minute demo script.
- **Method:** Planned in the PM session (plan mode). The schedule, team, credit status and write-up guide were read from the prompthack MCP (read-only).
- **Review / steps:** Offline `pytest` run; pre-commit hook ran; only workspace files and this log changed.

## 1.05: 2026-11-27 23:23 +0200 · `7fba3e2`
- **Patch notes:**
  - **README:** the project is now documented as cross-platform macOS + Windows.
    - Separate **macOS (Terminal)** and **Windows (PowerShell)** setup sections: install, venv, dependencies, git hook, `.env`, keys, connection check.
    - Windows run commands, and a fix for PowerShell's *"running scripts is disabled"* error.
  - **`.env` setup:** the command now never overwrites an existing `.env` on either system.
  - **Line endings:** added `.gitattributes` to keep `.githooks/*` and `Dockerfile` in Unix (LF) line endings, so Git for Windows can't break the hook.
  - **`CLAUDE.md`:** now states the project is cross-platform (Patrick on macOS, Veikka on Windows), with rules for both.
  - **Tests:** one test now reads files with an explicit `encoding="utf-8"`.
- **Method:** Edited `README.md`, `CLAUDE.md`, `tests/test_agents.py` and the new `.gitattributes`. Audited the hook and all Python code for macOS-only paths and commands. None found, apart from the Linux-VM default `/data` in `agents/common.py`, which can be overridden.
- **Review / steps:**
  - **Tested on macOS:** offline tests pass. The new `.env` command keeps an existing `.env`. A checkout with `core.autocrlf=true` (Windows behaviour) kept the hook at 0 CRLF lines, against 177 in README.
  - **Not yet verified on Windows** (no Windows machine or PowerShell available): the `winget` package IDs, `py -3.15`, venv activation and the execution-policy fix, `Copy-Item`, the hook running under Git for Windows' shell, and the test suite on Windows.

## 1.04: 2026-11-27 23:03 +0200 · `0a67c29`
- **Patch notes:**
  - Added the self-improving agent loop for Maritime (`agents/`).
    - `gen-agent` drafts one idea per cycle to `agent/generator`.
    - `ver-agent` judges it against the team's answer key, which is stored only on its own VM. Results go to `draft-results/draft-results.md` on `agent/verifier`.
    - `coach-agent` turns an approved draft into a pull request that updates the generator prompt and this log. A human merge is the promotion.
  - Spending limits per cycle and per day, a call limit and a STOP file.
  - Safeguards against false positives:
    - the Verifier refuses to run without an answer key
    - 3 runs that must all agree
    - evidence required for every pass
    - optional Eevo second judge
    - the draft is pinned to the exact commit judged
  - Added the `Dockerfile` (one image for all three agents) and `.dockerignore`.
  - `core/llm.py` now records each call's token usage (`last_usage`).
  - The pre-commit hook now also blocks GitHub fine-grained tokens and hackathon hub tokens.
- **Method:** Built on branch `a/self-improving-agent` with Claude Code, using only Python's standard library plus the existing `core/llm.py` and `core/eevo.py`. Maritime's custom-container rules (`/health`, `/chat` → `{"response"}`, `$PORT`, `/data`) were taken from its docs.
- **Review / steps:**
  - Tests: 45 offline tests passed, including a full mock Generator → Verifier → Coach cycle against a local git remote.
  - Manual mock cycle: inspected the draft, the result and the promotion branch.
  - Docker image: not built locally, because Docker isn't installed. The `python:3.15-slim` tag was confirmed to exist.
  - Real calls: no paid requests were made.

## 1.03: 2026-11-27 21:47 +0200 · `00744c0`
- **Patch notes:** Added rule 15 to the mandatory principles in `CLAUDE.md`: read the Maritime CLI instructions at https://maritime.sh before running `maritime` commands. Filled in 1.02's commit timestamp and hash.
- **Method:** Edited `CLAUDE.md` and `versions/README.md`.
- **Review / steps:** Checked the rule sits in the mandatory section after rule 14. The CLI reference URL was read earlier this session.

## 1.02: 2026-11-27 20:44 +0200 · `e9e4d48`
- **Patch notes:** The newest version in this log is now labelled **Current** instead of "pending". Added that rule to the Rules section above and to rule 14 in `CLAUDE.md`. Filled in 1.01's commit timestamp and hash.
- **Method:** Edited `versions/README.md` and `CLAUDE.md`.
- **Review / steps:** Checked that no "pending" label remains in the log.

## 1.01: 2026-11-27 20:42 +0200 · `b19d59b`
- **Patch notes:**
  - Added mandatory hackathon development principles to `CLAUDE.md`, checked by every AI session before each task: KISS, MVP first, no infrastructure without clear immediate benefit, preserve existing infrastructure, evidence vs assumptions, and this versioning rule.
  - Turned this version log into Markdown with the fields above.
  - Added `versions/` to the folder tables in `CLAUDE.md` and `README.md`.
- **Method:** Edited `CLAUDE.md` and `README.md`. Merged this file with the version created on GitHub (commits `964f1af`, `706429f`, `71a110f`), which had been saved as RTF: its description sentence is kept above as plain text. Local commit rebased onto `origin/main`. No force push.
- **Review / steps:** Offline tests 34 passed. Fetched remote before pushing and resolved the add/add conflict on this file. The pre-commit secret hook ran.

## 1.00: 2026-11-27 18:40 +0200 · `5069ea2`
- **Patch notes:** Initial shared hackathon workspace.
  - Python 3.15 + Streamlit app with mock mode.
  - OpenRouter LLM client (`core/llm.py`) and Eevo decision-model client (`core/eevo.py`), plus a generic data API client.
  - Secret-blocking pre-commit hook.
  - Workspace folders: `resources/`, `data/`, `workflows/`, `templates/`, `drafts/`, `outputs/`, `prompts/`.
  - README onboarding and CLAUDE.md rules.
- **Method:** Built with Claude Code. LLM and Eevo clients written from the official OpenRouter quickstart and Eevo OpenAPI spec.
- **Review / steps:**
  - Offline tests: 34 passed.
  - Live tests: one tiny OpenRouter request; Eevo key checked on its free endpoint.
  - Secret scan compared all files against the real `.env` values: no matches.
  - `.env`, `.venv/` and caches verified as excluded.
  - Pushed as a fast-forward, no force.
