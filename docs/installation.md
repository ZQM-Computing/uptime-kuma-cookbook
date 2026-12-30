# Installation and runtime prerequisites

## Current offline pattern

The repository's offline monitor-heartbeat fixture uses the Python standard library. It does not require Docker, Uptime Kuma, live services, notification credentials, or network access. Use the bundled `examples/pattern.py` fixture and standard-library tests.

## Optional Uptime Kuma service

Live monitoring requires Docker and an Uptime Kuma release. This repository does not pin a release, include a Compose file, or provide a validated service quickstart.

Use the official [Uptime Kuma installation documentation](https://github.com/louislam/uptime-kuma) and follow the instructions for one release. Review volume persistence, port binding, admin setup, notification secrets, backups, and update/rollback behavior. Keep the UI private until authentication and network exposure are reviewed. Never commit notification tokens or API credentials.

**Status: offline fixture runnable; live Uptime Kuma service and notification integrations not implemented or validated.**
