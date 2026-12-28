# Jira

Only documented: checked on 2026-12-27 against the public Jira Cloud reference
(`developer.atlassian.com`). No connected tool and no real site were used. Jira
Data Center was not checked.

| Needs | With |
| --- | --- |
| Project | Its numeric ID in `project_id`, its key in `project` and the site in `workspace` |
| Read it whole | Issues of the project, every page, whatever their status |
| Reference | The key, `STORE-12` |
| External key | None that can be searched. An issue property can hold data, but it is indexed only when an app declares it. The last line of the text is the identity, so read the description of every issue, and ask that nobody deletes that line until the batch is published |
| `trusted` | The author is `creator`, which never changes; `reporter` may be another person. `accountType: customer` is a customer of the portal → `false`. The account that creates what comes by a form or an email, or by an automation that copies what people from outside write → leave it out. For the others, whether they have `EDIT_ISSUES` in the project: `POST /rest/api/3/permissions/check` with `accountId` asks for *Administer Jira*, and `GET /rest/api/3/user/permission/search` with `accountId`, `projectKey` and `permissions` for *Administer projects*. The second only looks at the first thousand users: not finding somebody there proves nothing in a bigger site. Without either one, leave it out |
| Epic, story | Issue types that exist in that project; their names change between projects |
| Parent | The `parent` field, which replaced Epic Link |
| Dependency | An issue link of the type whose `inward` text is "is blocked by". Read the link types first: it may not exist, or have another name. Then use `body` |
| State | Jira creates an issue in the first status of its workflow. Another one needs a transition, which is one more write: plan with the first |
| Update | The summary and the description |

- After the first link, read both issues and check the direction: the story that
  waits must say "is blocked by".
- A field that the project makes mandatory and the plan does not have makes the
  creation fail. Say which one; do not invent its value.
- Not verified: the format the description is sent in and how it comes back. The
  REST API and each tool may ask for their own document format instead of Markdown.
  Read the description of the operation first, and use the check after the first
  ticket.
