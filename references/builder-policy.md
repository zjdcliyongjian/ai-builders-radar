# Builder selection and scoring policy

## Principle

Follow builders with first-hand evidence and original judgment. Do not reward reach, outrage or repetition.

## Inclusion signals

- Shipped a product, model, API, dataset, benchmark or meaningful feature.
- Published a paper, technical report, system card, repository or engineering post.
- Explained a concrete design decision, failure, tradeoff or changed thesis.
- Holds direct responsibility for research, product or engineering work being discussed.
- Supplies evidence that changes an existing understanding of the field.

## Exclusion signals

- Reposts without substantive commentary.
- Generic predictions, motivational statements or engagement bait.
- Rumors without attributable evidence.
- Funding/valuation gossip without product or technical consequences.
- Multiple media rewrites of the same announcement.
- Customer marketing, hiring promotion or event promotion without reusable insight.
- Commentary whose only novelty is being early or provocative.

## Score

Score each candidate out of 100:

| Dimension | Points | Test |
|---|---:|---|
| Primary evidence | 0–25 | Is it from the builder, official team, paper, repo or changelog? |
| Built or learned | 0–20 | Does it contain a shipped artifact, experiment or concrete lesson? |
| Novelty | 0–15 | Is there material information not already delivered? |
| Technical/product depth | 0–15 | Are mechanisms, tradeoffs or user consequences explained? |
| Practitioner relevance | 0–15 | Can an AI practitioner act on or reason from it? |
| Creator value | 0–10 | Does it support a differentiated, evidence-based content angle? |

Penalties:

- −25 unverified rumor
- −20 pure promotion
- −15 duplicate event
- −15 media item with no primary link
- −10 vague prediction

Default threshold: 70. The top three require at least 80.

## Source mix

- Official primary sources: target 50% or more.
- Builder first-hand posts: target about 35%.
- Media discovery: maximum 15%.

Treat the percentages as quality guardrails, not quotas. Never add a weak item to satisfy a ratio.

## Fact and inference

Use these labels internally during drafting:

- `FACT`: directly supported by the linked source.
- `INFERENCE`: reasonable interpretation derived from facts.
- `UNVERIFIED`: secondary claim without primary confirmation.

Never turn `INFERENCE` or `UNVERIFIED` into an unqualified fact in the final digest.
