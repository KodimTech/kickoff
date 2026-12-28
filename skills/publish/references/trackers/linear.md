# Linear

Only documented: checked on 2026-12-27 against the description of a connected
Linear MCP tool and the public reference (`linear.app/developers`). Nothing was
tried in a real workspace. Tool names change with the connection: use the ones
yours has.

| Needs | With |
| --- | --- |
| Project | The project's `id` in `project_id` and its team in `team`: an issue cannot be created without a team |
| Read it whole | Issues of the project by cursor, until there is no next page; pages have 50 by default. Archived ones are hidden unless you ask for them |
| Reference | The identifier, `ENG-12` |
| External key | None in the tool. Send `key` nowhere: the last line of the text is the identity, so read the description of every issue, and ask that nobody deletes that line until the batch is published |
| `trusted` | The author is `creator`. `externalUserCreator` filled in → somebody from outside: `false`. A suspended creator (the filter `creator: suspended` of the list) → `false`. In the members of the team, guests included → `true`: a guest can do there what a member does. Anybody else, an app or nobody → leave it out |
| Epic | An issue with its stories as sub-issues. A Linear project or initiative is not used as an epic |
| Parent | `parent`, native |
| Dependency | A relation `isBlockedBy` on the story that waits |
| State, labels | By the name of one that exists in the team |
| Update | `title` and `description`, replacing the whole text |

- The description is Markdown, but Linear may give it back written another way
  (list marks, escapes, links). Undo only that. If it cannot be told apart from an
  edit, the plan stops: it does not duplicate or overwrite.
- A title longer than 512 characters is refused.
- Not verified: how it rewrites relative links, and what somebody of the workspace who is
  not in the team can change in it.
