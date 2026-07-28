# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 1.x     | ✅        |

## Reporting a Vulnerability

If you discover a security vulnerability, please **do not** open a public
issue. Instead, use GitHub's [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing/privately-reporting-a-security-vulnerability)
feature on this repository (Security tab → "Report a vulnerability"), or
contact the maintainer directly through their GitHub profile.

Please include:

- A description of the vulnerability and its potential impact
- Steps to reproduce
- Any suggested remediation, if known

You can expect an initial response within 5 business days.

## Handling of Secrets

This project reads SMTP credentials (`SENDER_EMAIL`, `SENDER_PASSWORD`)
exclusively from environment variables (optionally via a local, git-ignored
`.env` file) — never from source code or committed config. If you find a
credential or secret committed anywhere in this repository's history,
please report it via the process above rather than filing a public issue.

## Dependency Scanning

Dependencies are pinned with version ranges in `pyproject.toml` and kept
current via Dependabot (`.github/dependabot.yml`), which opens PRs for
outdated or vulnerable packages on a weekly schedule.
