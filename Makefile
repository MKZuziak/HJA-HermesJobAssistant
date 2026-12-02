# Hermes Job Assistant: one entry point for setup and operations.
# Run `make` (or `make help`) to list the targets.

SHELL := /bin/bash
.DEFAULT_GOAL := help

# Read .env (HJA_TIMEZONE etc.) if present.
-include .env

COMPOSE := docker compose
EXEC    := docker exec -u hermes hermes
EXEC_IT := docker exec -it -u hermes hermes
PAPERS_DIR ?= $(or $(SCOUT_MATERIALS),$(HOME)/scout/materials)/papers

.PHONY: help init build up down restart ps logs shell sandbox-shell sandbox-test wizard login configure install \
        profile voice papers framework jobs run brief strategy radar calls mobility status bootstrap backup update lint

help: ## List targets
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS = ":.*## "}; {printf "  \033[36m%-11s\033[0m %s\n", $$1, $$2}'

# --- Lifecycle -------------------------------------------------------------

init: ## One-time host setup: folders, templates, .env, secrets.env
	@bash scripts/init-host.sh

build: ## Build the image (Hermes + Claude Code)
	$(COMPOSE) build

up: ## Start Hermes in the background
	$(COMPOSE) up -d
	@echo "Dashboard: http://localhost:9119 (admin / DASH_PASS from .env)"

down: ## Stop and remove the container (data is kept)
	$(COMPOSE) down

restart: ## Restart (cancels a scheduled run in progress)
	$(COMPOSE) restart

ps: ## Container status and health
	$(COMPOSE) ps

logs: ## Follow the logs (Ctrl-C stops following, not Hermes)
	$(COMPOSE) logs -f --tail 100

shell: ## Open a shell inside the container
	$(EXEC_IT) sh

sandbox-shell: ## Open a shell in the agent's sandbox (what the agent's commands see)
	docker exec -it hermes-sandbox bash

sandbox-test: ## Check that Hermes can log in to the sandbox and compile LaTeX there
	docker exec -u hermes hermes ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new \
	  -i /opt/data/sandbox/id_ed25519 -p 2222 agent@sandbox \
	  'id -un && cd /tmp && printf "%s\n" "\\documentclass{article}" "\\begin{document}ok\\end{document}" > t.tex && latexmk -pdf -quiet t.tex >/dev/null && ls -l t.pdf'

# --- Setup -----------------------------------------------------------------

wizard: ## First-run setup wizard (answers in docs/setup.md)
	$(COMPOSE) run --rm hermes setup

login: ## Connect your Claude subscription and choose the model
	$(EXEC_IT) claude auth login
	$(EXEC_IT) hermes plugins install claude-subscription-directsdk
	$(EXEC_IT) hermes model

configure: ## Apply secrets.env and project settings (idempotent)
	@test -f secrets.env || { echo "secrets.env missing: run make init"; exit 1; }
	docker exec -i -u hermes hermes python3 /opt/hja/scripts/apply_config.py < secrets.env

install: ## Install repo skills, cron script and SOUL.md into Hermes
	$(EXEC) sh /opt/hja/scripts/install.sh

profile: ## Build the scout-profile skill from your materials
	$(EXEC) hermes chat -Q --query-file /opt/hja/prompts/build-profile.md

voice: ## Measure your writing samples and (re)build the my-voice skill
	docker exec -u hermes hermes sh -c 'mkdir -p /opt/data/scout/voice && python3 /opt/data/scripts/style_stats.py > /opt/data/scout/voice/stats.md'
	docker exec -u hermes hermes head -20 /opt/data/scout/voice/stats.md
	$(EXEC) hermes chat -Q --query-file /opt/hja/prompts/build-voice.md

papers: ## Read your papers in full (digest each new or changed one) and rebuild research-knowledge
	@if [ -n "$(PAPERS_REPO)" ]; then \
	  if [ -d "$(PAPERS_DIR)/.git" ]; then git -C "$(PAPERS_DIR)" pull --ff-only; \
	  elif [ -n "$$(ls -A "$(PAPERS_DIR)" 2>/dev/null)" ]; then \
	    echo "$(PAPERS_DIR) has files but is not a git clone: move them away, then make papers"; exit 1; \
	  else git clone "$(PAPERS_REPO)" "$(PAPERS_DIR)"; fi; \
	fi
	@set -e; pending=$$(docker exec -i hermes-sandbox python3 - < agent/scripts/paper_text.py); \
	for slug in $$pending; do \
	  echo "== digest: $$slug"; \
	  sed "s|{{SLUG}}|$$slug|g" agent/prompts/digest-paper.md \
	    | docker exec -i -u hermes hermes hermes chat -Q --query-file - || true; \
	  docker exec -i hermes-sandbox python3 - --done "$$slug" < agent/scripts/paper_text.py || true; \
	done
	$(EXEC) hermes chat -Q --query-file /opt/hja/prompts/build-knowledge.md

framework: ## Build the research-framework skill from your proposals
	$(EXEC) hermes chat -Q --query-file /opt/hja/prompts/build-framework.md

jobs: ## Create or update the scheduled jobs (idempotent)
	docker exec -u hermes -e HJA_TIMEZONE="$(or $(HJA_TIMEZONE),UTC)" hermes sh /opt/hja/scripts/jobs.sh

bootstrap: configure restart install profile voice papers framework jobs ## configure, restart, install, profile, voice, papers, framework, jobs

# --- Operations ------------------------------------------------------------

run: ## Run the scout now and wait for it (10-20 min)
	$(EXEC_IT) hermes cron run scout

brief: ## Produce this week's market brief now
	$(EXEC_IT) hermes cron run brief

strategy: ## Produce the three-month plan now
	$(EXEC_IT) hermes cron run strategy

radar: ## Run the research radar now
	$(EXEC_IT) hermes cron run radar

calls: ## Run the calls radar now
	$(EXEC_IT) hermes cron run calls

mobility: ## Run the mobility check now
	$(EXEC_IT) hermes cron run mobility

status: ## Scheduled jobs and recent runs
	$(EXEC) hermes cron list
	$(EXEC) hermes cron runs --limit 10

backup: ## Archive repo config, Hermes state and your scout folders
	@out=$$HOME/hja-backup-$$(date +%F).tgz; \
	tar czf "$$out" -C "$$HOME" \
	  "$$(realpath --relative-to="$$HOME" "$(CURDIR)")" .hermes scout && \
	chmod 600 "$$out" && echo "Backup: $$out (contains secrets; store it safely)"

update: ## Pull the newest base image, rebuild and restart
	$(COMPOSE) build --pull --no-cache
	$(COMPOSE) up -d

lint: ## Run the same checks as CI (needs Docker)
	docker run --rm -v "$(CURDIR):/mnt:ro,Z" -w /mnt koalaman/shellcheck:stable scripts/*.sh agent/scripts/*.sh sandbox/*.sh
	docker run --rm -i hadolint/hadolint < Dockerfile
	docker run --rm -i hadolint/hadolint < sandbox/Dockerfile
	python3 -m py_compile agent/scripts/*.py && rm -rf agent/scripts/__pycache__
	python3 -m unittest discover -s tests && rm -rf tests/__pycache__
	DASH_PASS=lint $(COMPOSE) --env-file .env.example config -q
	@echo "lint: ok"
