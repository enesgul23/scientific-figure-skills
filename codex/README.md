# Codex Package

This directory contains the Codex distribution of the Scientific Figure Suite.
See the [repository README](../README.md) for capabilities, installation, and
usage.

```text
skills/scientific-figure-suite/   # the skill (discovered via SKILL.md; agents/openai.yaml interface)
quick_validate.py                 # full validation for this package
```

Install from the repository root with `bash install.sh --platform codex`
(Linux, macOS, WSL) or
`powershell -ExecutionPolicy Bypass -File .\install.ps1 -Platform codex`
(Windows). Validate with `python codex/quick_validate.py`.
