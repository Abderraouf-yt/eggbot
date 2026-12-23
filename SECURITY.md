# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| 1.1.x (latest) | :white_check_mark: |
| < 1.1 | :x: |

## Reporting a vulnerability

Use the repository's **Security → Report a vulnerability** tab (GitHub Security Advisory). Please do not open a public issue for a security problem.

## Scope

Eggbot is a skill: Markdown instructions, templates and stdlib-only Python scripts. It ships no credentials — secrets are referenced by environment-variable name only. In scope: a script that writes outside the paths it documents, a template that asks for a plain-text secret, or an instruction that could exfiltrate data.
