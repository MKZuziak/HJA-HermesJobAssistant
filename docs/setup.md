# Setup

About 30 minutes. Every step is a `make` target; run `make` to list them.

## Prerequisites

- Linux with Docker Engine and the Compose plugin (developed on Fedora with SELinux enforcing).
- A model: a Claude Pro/Max subscription, or any provider in [models.md](models.md).
- Free accounts: a Telegram bot ([@BotFather](https://t.me/BotFather)), [Brave Search API](https://api-dashboard.search.brave.com), [Tavily](https://app.tavily.com).
- Optional: a dedicated mailbox with IMAP access for job alerts.

## 1. Clone and initialise

```sh
git clone https://github.com/MKZuziak/HJA-HermesJobAssistant.git ~/hja && cd ~/hja
make init
```

`make init` creates `~/.hermes`, `~/scout/materials` and `~/scout/out`, copies the templates, and writes two gitignored files: `.env` (random dashboard password, your UID/GID, image tag) and `secrets.env` (to fill in).

## 2. Your materials

The agent reads **only `~/scout/materials/`**. The repo's `templates/` folder is just the starting point `make init` copies from, once; editing it afterwards changes nothing, and anything you put there can be committed and published. Keep your real files in `~/scout/materials/`:

- Your CV: `.tex` and/or `.pdf`. Subfolders are fine.
- `samples/` (optional, recommended): 3 to 10 pieces you wrote yourself (cover letters, emails, research statements), about 3000 words in total. `make voice` builds your `my-voice` skill from them. If it is empty, other prose in materials is used instead (never the CV or criteria).
- `papers/` (optional, recommended): your most important papers: PDFs, or LaTeX source folders (one folder per paper; figures inside are ignored). Or set `PAPERS_REPO` in `.env` to a git repository and `make papers` clones it here. `make papers` reads them in full and builds your `research-knowledge` skill.
- `proposals/` (optional, recommended): your research proposals, fellowship research plans, research statements and any evaluations you received. `make framework` distils them into your `research-framework` skill.
- `criteria.md`: who you are, topics, roles, location priority, hard exclusions, scoring rubric and thresholds.
- `guides/` (optional): CV and application guides the career advisor should follow.
- `radar.json`: arXiv queries and categories for the research radar, and your OpenAlex author ID for citation tracking (find it by searching your name on openalex.org; it starts with `A`).
- The *Mobility facts* section of `criteria.md`: facts visa rules use (citizenship, degrees, experience, languages). Leave out anything you prefer; the mobility check lists what's missing.

Two lists live in `~/scout/out/` instead, because the agent helps maintain them:

- `sources.md`: the sites and search queries the scout checks each run.
- `calls.md`: programme pages, venues and queries for the calls radar (visits, short fellowships, schools, travel grants).

The agent may **add** entries it has verified (e.g. a lab's careers page once the radar has seen it active), logging each one in the file's *Change log* and mentioning it in its report. It never removes or rewrites entries; that's yours to do. Everything in `materials/` stays read-only to it.

Copying from another machine: `rsync -a ~/scout/materials/ <server>:~/scout/materials/`.

You can add and edit files here at any time, even while Hermes runs. Don't delete and recreate the `materials` or `out` folders themselves while it runs: the container stays attached to the old folder and sees it as empty until `make down && make up`.

## 3. Secrets and timezone

Fill in `secrets.env`. `TELEGRAM_HOME_CHANNEL` is where reports go; for a private chat with your bot it equals your user ID. `OPENALEX_API_KEY` (free, from openalex.org) turns on citation tracking in the research radar.

In `.env`, set `HJA_TIMEZONE` (e.g. `Europe/Rome`): the radar, briefs, plans and mobility checks run at fixed local times in that zone (see the schedule in [architecture.md](architecture.md#schedule)).

## 4. Build, first-run wizard, start

```sh
make build
make wizard
make up
```

Wizard answers: **Full setup**; model provider **skip** (step 5); terminal backend **local** (step 6 switches it to the sandbox); browser **local**; messaging **skip**. Tools and web backends are set in step 6, whatever you choose here.

## 5. Model

With a Claude subscription:

```sh
make login
```

This logs Claude Code in (open the printed link, approve, paste the code), installs the subscription plugin, and opens `hermes model`: choose **Claude Subscription DirectSDK (Experimental)**, then **sonnet**. Turn off "extra usage" in your Claude account if you never want to pay beyond the plan.

For any other provider, see [models.md](models.md).

## 6. Configure, install, build the profile, schedule

```sh
make bootstrap
```

which runs, in order:

| Target | Does |
|---|---|
| `make configure` | Writes `secrets.env` into Hermes' `.env` (update-in-place), sets search/extract backends, quiet Telegram output, cron behaviour, routes the shell, code execution and file tools to the sandbox container with command approval on |
| `make restart` | Loads the new settings |
| `make install` | Installs the shipped skills, the helper scripts (`fetch_alerts.py`, `research_radar.py`, `style_stats.py`, mail scripts) and `SOUL.md` |
| `make profile` | Has the agent build the `scout-profile` skill from your materials |
| `make voice` | Measures your writing samples (`style_stats.py` → `~/scout/out/voice/stats.md`) and has the agent build the `my-voice` skill |
| `make papers` | Extracts the full text of your papers (in the sandbox), has the agent digest each new or changed one, then builds the `research-knowledge` skill |
| `make framework` | Has the agent build the `research-framework` skill from your proposals |
| `make jobs` | Creates (or updates) all scheduled jobs: `scout`, `deadlines`, `radar`, `calls`, `brief`, `strategy`, `mobility` |

All of them are safe to re-run.

## 7. Check

1. Message your bot `hi`: it should answer.
2. Read the generated profile and confirm the rubric, thresholds and exclusions match `criteria.md`:
   ```sh
   cat ~/.hermes/skills/hja/scout-profile/SKILL.md
   ```
3. Run the scout once and wait for the Telegram report (10–20 min):
   ```sh
   make run
   ```
4. Open a few reported links and check the deadlines against the real pages.

## Optional: scout mailbox (drafts only)

A **dedicated** mailbox (never your personal one) that receives job alerts and holds email drafts the agent writes for you. Access is IMAP only: the agent can read, file and draft, and **nothing in this setup can send mail**.

1. Create the account. For Gmail: turn on 2-Step Verification, then create an app password at <https://myaccount.google.com/apppasswords>.
2. In `secrets.env`: `SCOUT_IMAP_HOST=imap.gmail.com` (Posteo: `posteo.de`), `SCOUT_IMAP_USER=<address>`, `SCOUT_IMAP_PASSWORD=<app password>`.
3. `make configure && make restart && make install && make jobs`. This attaches the collector to the scout job and adds the `mail-sync` job (every 5 min, script only, no tokens).
4. Put the address in `~/scout/out/preferences.md` under *Mailbox subscriptions*.
5. Test:
   ```sh
   docker exec -u hermes hermes python3 /opt/data/scripts/fetch_alerts.py   # NO_NEW_ALERTS = login works
   ```
6. Subscribe it to job alerts, by hand or by asking the bot: "subscribe the mailbox to EURAXESS alerts for federated learning postdocs".

Don't use the dashboard's *Configure Email* form for this mailbox: that is Hermes' email **chat** gateway, which treats incoming mail as instructions and can send.
