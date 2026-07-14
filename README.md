# AI Builders Radar

AI Builders Radar is a Codex skill for tracking high-signal AI builders, official AI labs, engineering blogs, research releases, product changelogs, selected media sources, and relevant podcasts. It prioritizes primary sources, deduplicates previously delivered URLs, scores candidates, writes a compact Chinese daily digest, and delivers it to Feishu.

## What it does

- Tracks official AI lab, product, research, and engineering sources.
- Tracks selected builders by public X handles.
- Uses media and podcasts for discovery and context, not as unverified final evidence.
- Scores candidates with a primary-source-first policy.
- Produces a Chinese daily digest with practical implications and content angles.
- Creates or reuses the Feishu folder and document structure.
- Stores mutable user state outside the skill directory.

## Directory layout

```text
.
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── builder-policy.md
│   ├── digest-format.md
│   ├── feishu-delivery.md
│   └── sources.json
└── scripts/
    ├── source_manifest.py
    └── state_store.py
```

## Runtime state

Mutable state belongs in:

```text
%USERPROFILE%\.codex\ai-builders-radar\
```

Expected files:

- `config.json`: timezone, schedule, Feishu tokens, and user preferences.
- `state.json`: last successful run and recently delivered URL hashes.
- `runs\YYYY-MM-DD.json`: selected items and delivery result for each run.

Do not commit runtime state, Feishu tokens, authorization output, or generated run records.

## Validate the source list

```powershell
python scripts/source_manifest.py validate
```

The validator checks source IDs, URLs, feed URLs, weights, builder handles, priorities, and podcast URLs.

## URL deduplication

`state_store.py` canonicalizes URLs before hashing. It removes common tracking parameters and treats `twitter.com`, `www.twitter.com`, and `www.x.com` as `x.com`, so the same builder post is not delivered twice under different host aliases.

Common commands:

```powershell
python scripts/state_store.py status --state "$env:USERPROFILE\.codex\ai-builders-radar\state.json"
python scripts/state_store.py filter --state "$env:USERPROFILE\.codex\ai-builders-radar\state.json" --input candidates.json --output fresh.json
python scripts/state_store.py commit --state "$env:USERPROFILE\.codex\ai-builders-radar\state.json" --input delivered.json
```

## Feishu delivery

Read `references/feishu-delivery.md` before creating or updating Feishu resources. The skill expects Codex Feishu/Lark skills to handle authentication, Drive folders, documents, and optional IM notification.

Feishu IM notification should only be enabled when the user explicitly approves it.

## Security

- Keep credentials in user runtime config, not in this repository.
- Do not commit `%USERPROFILE%\.codex\ai-builders-radar\`.
- Do not expose raw authorization output in generated digests or logs.
- Treat media-only claims as discovery unless a primary source confirms them.

## Release checklist

1. Run `python scripts/source_manifest.py validate`.
2. Run a syntax check for scripts.
3. Confirm no runtime state, credentials, or generated documents are committed.
4. Review `references/sources.json` for duplicate or stale sources.
5. Run one sample end-to-end delivery before enabling automation.
