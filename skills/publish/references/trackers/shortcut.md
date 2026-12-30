# Shortcut

Only documented: checked on 2026-12-27 against the description of a connected
Shortcut MCP tool and, for `trusted`, the public REST reference
(`developer.shortcut.com`) and the help center. Nothing was tried in a real workspace.

| Needs | With |
| --- | --- |
| Project | Shortcut groups stories by team. Put the team's ID in `project_id` and in `team`, and its name in `project` |
| Read it whole | Epics and stories apart. The story search gives 10 results unless told otherwise, 100 at most, with a `cursor`; archived ones have to be asked for. Name `description`, `external_id`, `epic`, `story_links` and `workflow_state` in `fields` |
| Reference | `sc-123` for a story, `epic-123` for an epic, so that they are never confused |
| External key | `external_id`, in epics and stories, up to 128 characters. A longer `key` goes only in the text |
| `trusted` | No field says who created it: `requester` can be set to somebody else. In a story it is who made the change that creates it, the first one in `get_story_history`. Then `get_member`: `disabled`, or the role `observer`, which cannot change anything → `false`; `member`, `admin` or `owner` → `true`. If the history does not say who, leave it out |
| Epic | An epic, which is not a story |
| Parent | `epic_id` of the story, native |
| Dependency | `create_story_link` with `verb: blocks`: the subject is the story that delivers, the object the one that waits |
| State | `workflow_state_id` of the story. An epic has its own states: it starts in the default one, and the plan says so |
| Update | The name and the description |

- The name of an epic has 256 characters at most, and a story 512.
- An epic cannot be blocked by a story. The backlog has no such dependency.
- Not verified: how it gives back the description, whether it refuses a repeated
  `external_id`, or whether the first entry of `get_epic_history` is who created the
  epic: its description does not promise it. When it does not say so, leave `trusted` out.
