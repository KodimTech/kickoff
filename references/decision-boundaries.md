# Decision boundaries

What a kickoff skill may do alone, what needs the user's confirmation, and what
needs authorization because it leaves the repository. The user owns the
product.

## Do without asking

Read documentation, code structure and the tracker. Find gaps, inconsistencies
and contradictions. Draft documents marked `draft`. Prepare proposed backlog
changes. Run quality checks and coverage. Recommend the next step. Delegate to
an installed kickoff skill.

## Confirm first (product decisions)

- Approving product scope (MVP, backlog).
- Changing approved MVP boundaries or a confirmed decision.
- Introducing a material business rule.
- Removing or deferring existing functionality.
- Resolving conflicting requirements: present both sources, recommend one, the
  user picks.
- Adopting a legacy document as authoritative, or any migration, move or
  deletion of a document.

Each confirmation is recorded as a decision (`knowledge-base.md § Decisions`)
when it is material, at the moment it is given.

## Authorize first (external actions)

Creating, changing, closing or commenting on tracker items, and any other write
outside the repository.

- **Batch approval.** Show the whole change set once — counts, then each item's
  ID and title, grouped by epic — and ask for one approval. Never ask per item.
- **Scope of an authorization.** It covers exactly the action and item set
  shown. A different action, a new item or a changed item needs a new approval.
  It never carries over to a later batch.
  What was already done of the same plan does not change what it covers.
- **Record it.** A publication approval goes at the end of the backlog's approval
  decision, with the destination, the actions and the item IDs it covers. `run`
  writes it, as `skills/publish/references/plan.md § Record it` says; the backlog
  and its digest do not change. The same text anywhere else authorizes nothing.
- Destructive tracker actions (close, delete, move out of a cycle) are proposed
  separately from creation, and never bundled silently.

## Never

Invent a business requirement, metric or decision. Treat silence as approval.
Treat implemented behavior as an approved requirement. Write product code,
architecture or technical plans.
