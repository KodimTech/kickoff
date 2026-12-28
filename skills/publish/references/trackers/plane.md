# Plane

Checked on 2026-12-27 against the description of the connected Plane MCP tool and
the public API reference (`developers.plane.so`). **Nothing here was tried by
writing in a real Plane project.** Another version of the tool may have other
names: its own description wins.

| Needs | With |
| --- | --- |
| Project | Its stable `id`, a UUID, in `project_id`; its name in `project` |
| Read it whole | `workitem list` with `project_id`, `per_page: 100` and each `cursor`; then `workitem list_archived` the same way |
| Fields | Name them in `fields`: `description_html`, `parent`, `state`, `labels`, `external_id`. A row brings only the identifier, the name and what you ask for. What does not come in a row → `workitem retrieve` |
| Reference | The identifier, `STORE-12` |
| `trusted` | The author is `created_by`: ask for it in `fields`; it comes as `created_by_id`, and nobody can set it. Their role is in `member list_project` (`member_id`, `role`, `is_active`): `admin` or `contributor` → `true`; `commenter`, `guest`, not active or not in the list → `false`. A commenter or a guest can create intake items. Another role → what `member retrieve_role` says it can do. The list leaves bots out: ask for them with `is_bot: true` |
| External key | `external_source: kickoff` and `external_id: <key>` when creating. `workitem list` filters by both |
| Epic | A work item whose type is Epic. Look with `workitem_type list` |
| Parent | `parent`, native |
| Dependency | `workitem_relation create` with `workitem_id`: the story that waits, `relation_type: blocked_by`, `workitem_ids`: the one it waits for. Read them with `workitem_relation list` |
| State, labels | By the name of one that exists (`state list`, `label list`) |
| Update | `workitem update` with `name` and `description_html` only |

- **Epic type.** Use it when `workitem_type list` shows it in the project. When it
  is not there, epics are ordinary work items with their stories under them, and
  the plan says so. Never call `workitem_type resolve` or `create`: they create
  the type and turn types on, which is new configuration of the workspace.
- Create one at a time, not with `bulk_create`: an answer that is lost would leave
  several uncertain.
- Never pass `assignees`, `labels` or `state` in an update.

## Text

Plane keeps the description as HTML (`description_html`). Convert the `body` when
you send it, and back when you read it, element by element. First escape the whole
text, in code and out of it, and every `href`: `&` as `&amp;`, `<` as `&lt;`, `>` as
`&gt;`, `"` as `&quot;` and `'` as `&#39;`. Only then put the tags. "The mail to
`<cliente>`" arrives as those words, and no HTML of a story is active.

| Markdown | HTML |
| --- | --- |
| `## Title` | `<h2>` |
| A paragraph | `<p>`; a line break inside it, `<br>` |
| `- case` | `<ul><li>` |
| A code block | `<pre><code>`; with a language, ` ```json `, `<pre><code class="language-json">`: what follows the opening marks, escaped |
| `` `code` ``, `**bold**` | `<code>`, `<strong>` |
| A link to `http:`, `https:` or `mailto:`, in upper or lower case, or to a path of the repository, which has no scheme | `<a href="…">`, with the target as it is, escaped |
| Any other link, `[guide](javascript:…)` | Not a link: its Markdown as text, escaped |

- A target with a `:` before its first `/`, `?` or `#` has a scheme. A link sent as text
  comes back as the same words, so it is not an edit.
- The last line of the `body`, the identity, is a `<p>` of its own.
- When you read it, ignore the attributes and wrappers that Plane adds, except the
  `language-…` class of a code block, which gives its language back. Write each
  element with the same marks as above, and then decode the entities, once: a story
  that says `&lt;` was sent as `&amp;lt;`. A mark the table
  does not have is something somebody added: write it as Markdown, do not drop it.
- A code block is written with `~` when you read it: three or more, and always more
  than the longest run of `~` in the code, so that nothing inside closes it. The
  language goes right after the opening marks. The marks it was sent with do not come back,
  and the script does not compare them.
- `description_stripped` has lost the headings, lists and links: it does not serve
  to compare.
- Not known until a real project is used: whether Plane keeps the class of a code
  block, rewrites a relative link, or changes the HTML in a way this table does not
  undo. The check after the first ticket (`../../SKILL.md § Execute`, step 3) finds out
  with one ticket created. That one is an epic and may have no code: read the project and
  plan again also after creating the first ticket that has a code block, and stop there
  if the plan calls it `edited`.

## Limits

Not verified: whether Plane refuses a second work item with the same
`external_source` and `external_id`. The documentation does not say, so do not
count on it. Nor what `created_by` says for an item that comes from a public form or an
email: when it is empty, or is the account of the form or the email, or of an automation
that copies what people from outside write, leave `trusted` out, whatever its role. A
work item in the trash is in no list: the plan sees it as missing.
