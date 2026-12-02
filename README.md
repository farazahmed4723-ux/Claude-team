# AI by Faraz — 5-agent research office

A Claude Code project with five actual project subagent definitions and a dependency-free Python review dashboard. No n8n required. This is an on-demand starter, not a hosted CRM, voice meeting application, email sender, or always-on service.

## Setup
1. Extract the ZIP. Open a terminal in the `ai_by_faraz_team` folder (show hidden files if needed).
2. Install Python 3 and Claude Code if you do not already have them. Sign in to Claude Code using your own eligible account. Run `claude` from this folder. If the agents are not loaded, restart the session; inspect `/agents` in Claude Code.
3. Paste the command below into Claude Code (not your shell):

> Coordinate the five project subagents defined in .claude/agents in order using CLAUDE.md. Start with a small research batch of up to 5 businesses in Toronto and Mississauga in the restaurant and limousine niches. Look for public, evidence-backed website redesign, booking, video editing, or AI automation needs. Distinguish explicit demand from inferred opportunity. Verify identities and cite sources. Do not send messages or collect personal contact details. Produce data/leads.json and data/research-notes.md; keep permission unconfirmed unless I have explicitly documented it. Run the local workflow to produce a review dashboard and CSV. Show me the results and blockers.

Change region/niche to any lawful business market. Use authorized public sources; no bulk Google Maps data exports, scraping restricted sites, or guesses at private searches. If web access is unavailable in your Claude Code environment, use manually supplied authorized source URLs or a permitted search connector. Search and Claude usage may incur charges depending on plan/provider.

4. To generate the local report independently, run `python workflow.py --input data/leads.json` (on some systems `python3` instead). Open `output/dashboard.html` in your browser. The initial example is fictional and intentionally held. No live leads are included.
5. Review verified candidates and permission evidence manually. Edit JSON only with confirmed information; set `permission_confirmed` to true only with documented explicit consent or an inbound request, `permission_basis` to `explicit_consent` or `inbound_request`, and `permission_evidence` to a reference to your record. A publicly posted email alone is not permission. Use your authorized email client to review and send any lawful correspondence yourself. The software does not connect to Gmail or send email/SMS. Never insert secrets into project files.
6. After a real send, manually record `initial_sent_on` (YYYY-MM-DD), and after an actual follow-up append the date to `followup_sent_dates`. Update `status` to replied, opted_out, bounced, paused or closed when appropriate. Rerun the workflow to see weekday follow-up review dates. Holidays/time zones are not automated; do not contact anyone who opted out. Keep existing suppression history across batches.

## Files
- `.claude/agents/` — five Claude Code subagents with scoped tools
- `CLAUDE.md` — coordinator instructions and sequential handoffs
- `data/services.json` — owner-supplied service list, editable
- `data/leads.example.json` — schema example, fictional
- `workflow.py` — deterministic review gates, deduplication, weekday follow-up review dates, HTML and CSV reports
- `output/` — sample output generated locally

## Limitations
Claude Code performs research when you explicitly start a session; the five agent definitions are configuration, not a permanently running service. Search availability and permissions depend on your setup. A verification pass is not proof of deliverability or legal consent. Python validates fields and format, not factual truth. The dashboard is a static report. Voice meetings, live map visualization, email sending and real-time Gmail reply sync are not included. This conservative design avoids unauthorized outreach. For real outreach, review jurisdiction-specific laws and provider policies, and include required business identity, address and opt-out mechanism. No promise of lead volume, accuracy or revenue.
