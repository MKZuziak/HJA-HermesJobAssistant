#!/usr/bin/env bash
# One-time host setup (make init). Safe to re-run: never overwrites existing files.
#  - creates the data folders outside the repo
#  - copies the templates into them
#  - creates .env (dashboard password, your UID/GID) and secrets.env (to fill in)
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
HERMES_DATA="${HERMES_DATA:-$HOME/.hermes}"
SCOUT_MATERIALS="${SCOUT_MATERIALS:-$HOME/scout/materials}"
SCOUT_OUT="${SCOUT_OUT:-$HOME/scout/out}"
UID_NOW="$(id -u)"
GID_NOW="$(id -g)"
if [ "$UID_NOW" -eq 0 ]; then
  echo "Run make init as your normal user, not root: Hermes refuses to run its gateway as root." >&2
  exit 1
fi

say() { printf '  %-10s %s\n' "$1" "$2"; }

echo "Folders"
mkdir -p "$HERMES_DATA" "$SCOUT_MATERIALS" "$SCOUT_OUT/drafts" "$SCOUT_OUT/briefs" "$SCOUT_OUT/plans" \
  "$SCOUT_OUT/radar/digests" "$SCOUT_OUT/mobility" "$SCOUT_OUT/outbox/done" "$SCOUT_OUT/voice"
say "state" "$HERMES_DATA"
say "materials" "$SCOUT_MATERIALS"
say "output" "$SCOUT_OUT"

echo "Templates (existing files are kept)"
copy_new() {  # copy_new SRC_DIR DEST_DIR: copy files that don't exist yet
  for src in "$1"/*; do
    dest="$2/$(basename "$src")"
    [ -e "$dest" ] || cp -R "$src" "$dest"
  done
}
# sources.md and calls.md are maintained by you and the agent, so they live in the
# writable output folder. Older installs kept them in materials: carry those over once.
for list in sources.md calls.md; do
  if [ ! -e "$SCOUT_OUT/$list" ] && [ -e "$SCOUT_MATERIALS/$list" ]; then
    cp "$SCOUT_MATERIALS/$list" "$SCOUT_OUT/$list"
    printf '\n## Change log\n' >> "$SCOUT_OUT/$list"
    say "moved" "$list → $SCOUT_OUT (the copy in materials is no longer read; delete it when convenient)"
  fi
done
copy_new "$REPO/templates/materials" "$SCOUT_MATERIALS"
copy_new "$REPO/templates/out" "$SCOUT_OUT"
find "$SCOUT_MATERIALS" -type d -exec chmod 755 {} +
find "$SCOUT_MATERIALS" -type f -exec chmod 644 {} +
say "copied" "criteria.md, radar.json, guides/, samples/, proposals/ → materials; sources.md, calls.md, applications.md, seen.md, preferences.md, debriefs.md → output"

echo "Sandbox key (Hermes logs in to the sandbox container with it)"
SANDBOX_AUTH="${SANDBOX_AUTH:-$HOME/.hja-sandbox}"
mkdir -p "$HERMES_DATA/sandbox" "$SANDBOX_AUTH"
chmod 700 "$HERMES_DATA/sandbox"
if [ ! -f "$HERMES_DATA/sandbox/id_ed25519" ]; then
  ssh-keygen -q -t ed25519 -N '' -C hja-sandbox -f "$HERMES_DATA/sandbox/id_ed25519"
  say "created" "$HERMES_DATA/sandbox/id_ed25519"
else
  say "kept" "$HERMES_DATA/sandbox/id_ed25519"
fi
cp "$HERMES_DATA/sandbox/id_ed25519.pub" "$SANDBOX_AUTH/authorized_keys"
chmod 755 "$SANDBOX_AUTH"
chmod 644 "$SANDBOX_AUTH/authorized_keys"
say "public" "$SANDBOX_AUTH/authorized_keys"

echo "Config files"
if [ ! -f "$REPO/.env" ]; then
  sed -e "s/^DASH_PASS=.*/DASH_PASS=$(openssl rand -hex 16)/" \
      -e "s/^HERMES_UID=.*/HERMES_UID=$UID_NOW/" \
      -e "s/^HERMES_GID=.*/HERMES_GID=$GID_NOW/" \
      "$REPO/.env.example" > "$REPO/.env"
  chmod 600 "$REPO/.env"
  say "created" ".env (dashboard: admin / DASH_PASS)"
else
  say "kept" ".env"
fi
if [ ! -f "$REPO/secrets.env" ]; then
  cp "$REPO/secrets.env.example" "$REPO/secrets.env"
  chmod 600 "$REPO/secrets.env"
  say "created" "secrets.env (fill in, then: make configure)"
else
  say "kept" "secrets.env"
fi

# Existing installs created for the default container user (10000) need one re-own,
# because Hermes now runs as you. The container re-owns its own subfolders, not top-level files.
for dir in "$HERMES_DATA" "$SCOUT_OUT"; do
  if [ -n "$(find "$dir" -maxdepth 2 ! -uid "$UID_NOW" -print -quit 2>/dev/null)" ]; then
    echo
    echo "Note: $dir contains files owned by another user. Take them over once with:"
    echo "  sudo chown -R $UID_NOW:$GID_NOW $dir"
  fi
done

echo
echo "Next: put your CV in $SCOUT_MATERIALS, edit criteria.md there and sources.md in $SCOUT_OUT, fill in secrets.env."
