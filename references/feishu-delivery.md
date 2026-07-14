# Feishu delivery contract

## Folder layout

Create under the authenticated user's Drive root unless the user supplies another parent:

```text
AI Builders Radar
├── 00｜关注名单与运行说明
├── 01｜每日简报
│   └── YYYY-MM
│       └── YYYY-MM-DD｜AI Builders Daily
├── 02｜每周趋势
└── 99｜运行状态
```

The numbered entries are folders except `00｜关注名单与运行说明`, which is a document. Store all returned tokens in user `config.json` and reuse them.

## Identity

- Use Feishu user identity for the user's Drive and documents.
- Follow `lark-shared` for authentication and minimum scopes.
- Do not create duplicate roots after a transient lookup or permission failure.

## Create/reuse algorithm

1. Search exact title `AI Builders Radar` in the user's Drive.
2. If exactly one owned folder exists, reuse it.
3. If none exists, create it with `lark-drive` `+create-folder`.
4. If multiple exist, stop and ask the user which one to use.
5. Create/reuse numbered children and the current `YYYY-MM` folder.
6. Create the daily document with `lark-doc` `+create --parent-token` using XML.
7. Fetch metadata or content once to verify the returned URL and title.

## Daily document XML

Prefer headings, short paragraphs and lists. Use a light-blue callout only for the daily executive summary and a light-yellow callout for unverified signals. Avoid tables for narrative cards.

Escape XML text content and keep link URLs unmodified.

## Idempotency

- Search the monthly folder for the exact daily title before creation.
- If the document already exists and the prior run is marked successful, do not overwrite it.
- If it exists from a failed partial run, inspect it and repair or append only after confirming the state record.
- Save the `document_id`, URL, folder token and run timestamp after success.

## Optional notification

Do not send a Feishu IM message unless `notify_im=true` and the user has explicitly approved it. The message should contain the document title, one-line lead and document link; the full digest remains in the document.
