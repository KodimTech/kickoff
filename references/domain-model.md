# Domain model

The domain's vocabulary. Owned by this file; the skills point here
instead of restating it.

## Files

| Path | Holds | Written by |
| --- | --- | --- |
| `.kickoff/product/glossary.md` | Canonical domain terms: definition, terms to avoid, code counterpart, relationships | `define`, and any skill as terms resolve |
| `.shipit/glossary.md` | The same, for a product whose PRD is `.shipit/product/prd.md` | `define`, and any skill as terms resolve |

One glossary per product: its document of record
(`knowledge-base.md § Document of record`). A new one goes to `.shipit/`
when the PRD of record is `.shipit/product/prd.md`, else to
`.kickoff/product/`. Committed and optional, created lazily with its first
entry. An absent file is skipped silently, never reported as a gap.

The glossary is a glossary and nothing else: no implementation details, specs,
plans or scratch notes. Its prose follows the language of the product docs
(`product-context.md § Language`); identifiers stay English, and `Code` names
them.

## Glossary format

```md
# Glossary

<One sentence: the domain this covers.>

## <Cluster, only when terms group naturally>

**Order** — A customer's request to buy one or more products.
_Avoid_: purchase, transaction · _Code_: `Order` (`app/models/order.rb:1`) · _Relates_: has many **Line items**; billed by one **Invoice**
```

- One canonical term per concept; every synonym goes under `_Avoid_`.
- One or two sentences: what it is, not what it does.
- Domain concepts only. General programming terms (timeout, retry, cache) never.
- `_Code_` only when a counterpart exists, with `path:line`; `_Relates_` only when
  the relation constrains behaviour.
- Every term comes from the request, the code, a product doc or an explicit user
  decision. Never invented.

## Working with it

When the glossary exists, in any conversation or draft:

- **Challenge.** A term that conflicts with the glossary → say so at once: "the
  glossary defines *cancellation* as X; you seem to mean Y — which?"
- **Sharpen.** A fuzzy or overloaded term → propose the canonical one: "*account*:
  the Customer or the User?"
- **Record inline.** A resolved term is recorded when resolved, not batched.
  Adding, redefining or removing a term is a decision: a term the user resolves in
  the interview is that decision; anything else is proposed as an exact patch and
  applied only on the user's yes.
