# Sandbox for the agent's shell and code execution.
#
# Hermes reaches it over SSH (terminal backend "ssh"): every terminal command,
# execute_code script and file-tool call runs here, not in the Hermes container.
# It holds no secrets: no Hermes .env, no Claude login, no mailbox password.
# It sees only your materials (read-only) and the agent's output folder.
FROM debian:bookworm-slim

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# Tools the agent may use: LaTeX (latexmk, pdflatex, xelatex, lualatex, biber),
# Python, pandoc and poppler for document conversion, git, make.
# hadolint ignore=DL3008
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      openssh-server openssh-sftp-server ca-certificates curl git make \
      python3 python3-pip python3-venv \
      latexmk texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended \
      texlive-xetex texlive-luatex texlive-bibtex-extra texlive-science \
      biber lmodern fonts-lato pandoc poppler-utils \
 && rm -rf /var/lib/apt/lists/*

# The login user has your host UID/GID, so files it writes in ~/scout/out are yours.
ARG HERMES_UID=1000
ARG HERMES_GID=1000
RUN groupadd -g "${HERMES_GID}" agent \
 && useradd -l -m -u "${HERMES_UID}" -g agent -s /bin/bash agent \
 && mkdir -p /run/sshd /etc/hja-ssh/keys /etc/hja-ssh-auth /opt/data/scout /opt/data/materials \
 && chown agent:agent /etc/hja-ssh/keys /opt/data/scout

COPY sshd_config /etc/hja-ssh/sshd_config
COPY entrypoint.sh /usr/local/bin/sandbox-entrypoint
RUN chmod 644 /etc/hja-ssh/sshd_config && chmod 755 /usr/local/bin/sandbox-entrypoint

# sshd runs unprivileged on 2222 and can only log in as `agent`.
USER agent
WORKDIR /opt/data/scout
EXPOSE 2222
ENTRYPOINT ["/usr/local/bin/sandbox-entrypoint"]
HEALTHCHECK --interval=60s --timeout=5s --start-period=20s --retries=3 \
  CMD ["sh", "-c", "kill -0 \"$(cat /tmp/sshd.pid)\""]
