# antigravity-export

[简体中文](README.zh-CN.md) · [codex-export](https://github.com/PeriChu/codex-export) · [claude-code-export](https://github.com/PeriChu/claude-code-export)

Archive local Google Antigravity conversations as **offline HTML, Markdown, JSON and CSV**. One Python file, standard library only, Python 3.9+. No running app or login required.

## Quick start

On macOS or Linux, install with pipx.

```bash
pipx install "git+https://github.com/PeriChu/antigravity-export.git@macos"
antigravity-export list
antigravity-export export latest --output ./exports
```

On Windows, use PowerShell.

```powershell
pipx install "git+https://github.com/PeriChu/antigravity-export.git@windows"
antigravity-export list
antigravity-export export latest --output .\exports
```

Both branches share the same implementation. You can also run `python3 antigravity_export.py list` from a checkout or use the installed alias `agy-export`.

## Choose what to keep

```bash
agy-export list --home /path/to/antigravity
agy-export export all --formats html md
agy-export export abc123 --artifacts --tools -o ./review
agy-export seed ./review/abc123-full-id --turns 3 > context.md
```

Replace abc123 and abc123-full-id with an actual prefix and full ID. The default home is `~/.gemini/antigravity`. Pass the same `--home` to list and export for another profile. It must contain a `conversations/` directory. Sessions are sorted by file modification time, including nonempty SQLite WAL files. Select by full ID, unique prefix, `latest` or `all`. Existing bundles are never overwritten. Use another output directory for a new snapshot.

| File in exports/&lt;id&gt;/ | Contents |
| --- | --- |
| session.html | Search with your browser, jump to prompts and expand tool calls. All text is escaped and styles are embedded. |
| session.md | Transcript with role and UTC time headings |
| session.json | Metadata and ordered messages |
| session.csv | One row per message, with a protective apostrophe for formula-like text |
| metadata.json, transcript.jsonl | Always included for readable sessions, even with selected formats |
| assets/ | With `--artifacts`, top-level Markdown files from the session's brain directory |

`seed` prints the last five user turns and replies by default. Review the text before pasting it into a fresh conversation. This provides context without modifying Antigravity's session index.

## Compatibility and privacy

- Reads local SQLite `conversations/<id>.db` files with protobuf user and planner steps. Only user and assistant text is included by default. Attachments, tool results, internal reasoning and non-text events are omitted. `--tools` includes recorded call names and arguments, which can contain private code and credentials.
- `agy-export list --raw` also shows legacy `.pb` sessions. `agy-export export all --raw -o ./backup` adds SQLite snapshots and copies legacy files as opaque backups. For duplicate IDs the database wins. Legacy-only bundles contain metadata and the original file, without a transcript or seed. Native restore is unverified.
- Keep backups private. Raw files can include sensitive settings and hidden events. Even ordinary transcripts can contain secrets. Review Markdown before rendering in a viewer that loads external resources.
- Storage layouts can change. If SQLite reports an active journal, close Antigravity and retry. A failed session returns a nonzero exit code while other exports continue.

Run `python3 -m unittest -v` for synthetic tests. The HTML theme is adapted from claude-code-export. MIT licensed. Independent project, unaffiliated with Google.
