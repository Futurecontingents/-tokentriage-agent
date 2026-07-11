# M9 Allowlist Audit

The fixed parser accepts these representations, preserving first-seen exact IDs:

- scalar, quoted scalar, comma-separated, comma-plus-space, whitespace, and newline;
- JSON arrays (single or multi-line) and Python-style string lists;
- leading/trailing separators and duplicate entries.

Empty input, `null`, `None`, `[]`, and empty quoted values normalize to an empty
list. Unknown values are harmless: the existing verified production registry
intersection excludes them. No aliases, endpoint discovery, or additional model
IDs are accepted. The frozen production IDs remain Kimi K2P6, GLM 5.1, and
DeepSeek V4 Pro only.

The old parser handled only comma-separated values. Its JSON and whitespace
outputs were directly reproduced and had an empty verified intersection.
