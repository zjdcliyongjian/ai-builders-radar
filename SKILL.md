---
name: ai-builders-radar
description: Track high-signal AI builders, official AI labs, engineering blogs, research releases, product changelogs, and selected media; verify against primary sources; produce a concise Chinese daily digest with content angles; and archive it to Feishu. Use for AI builder monitoring, “Follow Builders Not Influencers”, AI daily briefings, AI industry radar, source-list changes, Feishu digest delivery, or scheduled builder updates in Codex.
---

# AI Builders Radar

追踪真正发布产品、模型、论文和代码的人，过滤搬运、情绪与流量噪声。默认每天生成中文简报并写入飞书。

## Required resources

- Read `references/sources.json` before collecting.
- Read `references/builder-policy.md` before scoring or selecting.
- Read `references/digest-format.md` before composing.
- Read `references/feishu-delivery.md` before creating or updating Feishu resources.
- Run `scripts/source_manifest.py validate` after editing the source list.
- Use `scripts/state_store.py` for deterministic URL deduplication and run-state updates.

## Runtime paths

Use `%USERPROFILE%\.codex\ai-builders-radar\` for mutable user state:

- `config.json`: timezone, schedule, Feishu tokens and preferences.
- `state.json`: last successful run and recently delivered URL hashes.
- `runs\YYYY-MM-DD.json`: selected items and delivery result for each run.

Never write credentials into the Skill directory, source manifest, prompts, or project repository.

## Daily workflow

### 1. Load state

1. Read user config and `state.json`.
2. Use `last_successful_run` as the lower time boundary; on first run use the previous 24 hours.
3. Do not advance state until the Feishu document is created successfully.

### 2. Collect candidates

Collect in this order:

1. **Official primary sources** — use RSS/Atom where `feed_url` exists; otherwise browse the official page or run the manifest `query` with a recency filter.
2. **Builder posts** — search recent public X posts by the exact handles in `builders`. Retain only posts with a stable URL. The installed `follow-builders` central feed may be used as a fallback for overlapping accounts, never as the only source.
3. **Podcasts** — include only new episodes whose guest or topic is relevant to tracked builders, products or research.
4. **Media discovery** — use media only to discover events. Locate the primary announcement before treating a claim as confirmed.

Do not fabricate missing text or infer a post from reactions. Ignore content without a stable URL.

### 3. Normalize and deduplicate

Represent each candidate with:

```json
{
  "title": "...",
  "url": "https://...",
  "published_at": "YYYY-MM-DDTHH:MM:SSZ",
  "source_name": "...",
  "source_tier": "official|builder|media",
  "builder": "optional",
  "summary": "...",
  "primary_url": "optional"
}
```

Canonicalize URLs, cluster coverage of the same event, then use `state_store.py filter`. Keep the primary source as the cluster anchor and attach useful independent analysis as secondary context.

### 4. Verify and score

Apply `references/builder-policy.md` exactly. Require a primary source for product, model, paper, API, funding or organization claims. Clearly label unresolved secondary reporting.

Select 8–12 items when enough pass the threshold. Do not pad a weak day. Media-only items may occupy at most 15% of the final digest.

### 5. Compose

Follow `references/digest-format.md`:

- Write in natural Chinese while preserving official product and model names.
- Lead with the three most consequential changes.
- For every item answer: what happened, what is genuinely new, why it matters, and the original source.
- Add exactly three content angles only when supported by the day's evidence.
- Keep claims distinct from inference.

### 6. Deliver to Feishu

Follow `references/feishu-delivery.md`. Use the installed `lark-drive` and `lark-doc` skills and their required references.

- Create or reuse the root folder `AI Builders Radar`.
- Create or reuse the monthly folder under `01｜每日简报`.
- Create one document named `YYYY-MM-DD｜AI Builders Daily`.
- Store the resulting document URL and tokens in the run record.
- If configured, send the document link through Feishu IM only after the document succeeds.

### 7. Commit state

After successful delivery:

1. Save the selected normalized items to the daily run record.
2. Run `state_store.py commit` with the delivered items.
3. Set `last_successful_run` to the run timestamp.
4. Report collection failures in the document footer without exposing secrets.

If delivery fails, preserve the previous cursor and surface the error. Never mark a failed run successful.

## Setup and configuration

When asked to set up the system:

1. Verify the source manifest.
2. Verify Feishu user authentication and the minimum Drive/Docs permissions.
3. Create the folder structure and an initial `00｜关注名单与运行说明` document.
4. Save returned folder/document tokens to user config.
5. Use Codex native automation for the recurring schedule. Do not use OpenClaw detection, system cron, `--channel last`, Telegram or Resend.
6. Run one end-to-end sample and verify the Feishu document exists before declaring setup complete.

Default settings:

- Timezone: `Asia/Shanghai`
- Schedule: daily at `09:00`
- Language: Chinese
- Maximum items: 12
- Minimum score: 70
- Feishu IM link notification: enabled only when the user has explicitly approved it

## Source changes

The source list is user-owned and editable. When adding a source:

1. Verify it is the official page/profile or a transparent editorial source.
2. Assign tier, category, weight and collection mode.
3. Avoid duplicate organizations and mirrors.
4. Run `source_manifest.py validate`.
5. Explain whether the source is primary evidence or discovery-only.

Never claim that the source list is centrally fixed.
