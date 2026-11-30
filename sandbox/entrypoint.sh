#!/bin/sh
# Start the sandbox's unprivileged sshd. The host key is kept in a named volume,
# so Hermes sees the same key after a rebuild.
set -eu

KEYS=/etc/hja-ssh/keys
mkdir -p "$KEYS"
if [ ! -f "$KEYS/ssh_host_ed25519_key" ]; then
  ssh-keygen -q -t ed25519 -N '' -f "$KEYS/ssh_host_ed25519_key"
fi

if [ ! -s /etc/hja-ssh-auth/authorized_keys ]; then
  echo "sandbox: no authorized_keys mounted; run 'make init' on the host" >&2
  exit 1
fi

exec /usr/sbin/sshd -D -e -f /etc/hja-ssh/sshd_config
