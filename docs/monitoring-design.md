# Uptime Kuma monitoring design: monitors, status pages, and alert quality

> **Evidence boundary.** This page is design guidance written from the
> upstream Uptime Kuma model. It is not runtime-validated in this
> repository: the only runnable pattern here is the offline heartbeat
> fixture in `examples/pattern.py`, which needs no Docker, Uptime Kuma
> server, monitored service, or notification channel. Verify monitor types
> and settings against the release you pin before relying on an alert.

## Monitor what users experience, then monitor why

A useful monitoring set has two layers. The outer layer checks what a user
would experience: the public HTTPS endpoint returns success, with the
expected content, within an acceptable time. The inner layer checks the
components that explain a failure: the database port accepts connections,
the internal API answers, DNS resolves, the TLS certificate is not about to
expire. Alerting only on inner components produces green dashboards during
user-visible outages; alerting only on the outer check produces pages with
no diagnostic starting point. Uptime Kuma supports both styles — HTTP(S)
monitors with keyword or JSON-query assertions, TCP port monitors, ping,
DNS, Docker container state, and others — so the design work is choosing
checks and thresholds, not finding features.

Assertions matter. A plain HTTP 200 check passes when a reverse proxy serves
a maintenance page, a login redirect, or a cached error with a success
status. Keyword monitors that require expected text in the response, or
JSON-query monitors that check a health endpoint's reported status field,
catch the "up but wrong" class of failure. Pair that with a health endpoint
worth checking: one that verifies its own dependencies and reports degraded
state honestly, rather than a static route that only proves the web process
is alive. The offline fixture in this repository reduces a heartbeat to id,
name, up/down, and last-check time; that minimal record is a reminder that
every monitor ultimately produces a time series of such verdicts, and the
quality of the verdict is set by the assertion you configured.

## Intervals, retries, and flapping

Check interval and retry count decide how fast you learn about an outage and
how much noise you tolerate. A sixty-second interval with a couple of
retries before marking down is a sane starting point for user-facing
services; checking every few seconds mostly measures network jitter and
loads the target. Whatever you choose, do the arithmetic for detection
latency and write it down: interval times retries, plus notification delay,
is your real time-to-page. Maintenance windows exist so planned work does
not page anyone; use them, and treat "we muted it during the deploy and
forgot" as the process failure it is. Monitors that flap — alternating up
and down — usually indicate a marginal target, an overloaded monitor host,
or a check that crosses an unreliable network path. Investigate flapping
rather than widening retries until it stops, because a flapping check is
often the first symptom of the real incident.

Remember the vantage-point problem. Uptime Kuma checks from wherever it
runs. A monitor on the same host or LAN as the target proves the service is
up locally, not that users can reach it; DNS failures, TLS problems, and
routing issues outside that network stay invisible. For anything public,
run at least the outer checks from a different network than the service, and
be aware that a single monitoring instance is itself a single point of
failure: if it dies, silence looks exactly like health. A dead-man's-switch
arrangement — an external check that expects a periodic push heartbeat from
your monitoring host — closes that hole.

## Push monitors and internal jobs

Push monitors invert the model: instead of Uptime Kuma polling a target, the
target (or a cron job) periodically calls a unique heartbeat URL, and the
monitor goes down when calls stop arriving within the expected window. This
is the right tool for backups, batch jobs, certificate renewals, and
anything behind NAT that cannot be polled. Design the push to happen only
after the job's real work succeeds, not at job start, and set the expected
interval with headroom for normal runtime variance so a slow-but-successful
job does not page. The heartbeat URL contains a secret token; treat it like
a credential, because anyone holding it can fake health.

## Status pages and notifications

Status pages publish a curated subset of monitors with uptime history.
Curate deliberately: internal component monitors, hostnames, and
infrastructure detail do not belong on a public page, both for security and
because users care about services, not servers. Group monitors by
user-facing service, write incident updates in plain language with
timestamps, and decide in advance who may post them. Notification channels
— email, chat webhooks, push services, and many others — should be tested
end to end, including the recovery notification, and routed so that a page
reaches a human who can act. An alert that lands in an unmonitored channel
is worse than no alert, because it creates a record that you "knew". Test
the full path quarterly by forcing a monitor down in a controlled way.

## Data, backup, and security

Uptime Kuma stores its configuration and heartbeat history in a data volume
backed by SQLite in typical deployments. That volume is the asset: back it
up on a schedule, include it in restore rehearsals, and size retention of
heartbeat history to what you actually review, since years of per-minute
heartbeats grow quietly. Upgrades replace the container image against the
same volume; pin the version, read the release notes, and back up first.

Secure the instance like the sensitive system it is. It knows your service
topology, holds notification credentials and push tokens, and can be pointed
at internal addresses — a server-side request forgery primitive if an
attacker controls monitor definitions. Keep the UI behind TLS and network
restrictions, use strong admin credentials with two-factor authentication
where available, never commit notification tokens to a repository, and
review who has accounts. Monitoring that leaks topology or fakes health is
worse than no monitoring at all.
