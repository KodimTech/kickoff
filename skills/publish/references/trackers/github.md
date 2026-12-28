# GitHub Issues

Only documented: checked on 2026-12-27 against the public REST reference
(`docs.github.com`). Nothing was tried in a real repository. `gh` reaches every
operation below with `gh api`. Write each request as JSON in a file of the temporary
folder and send it with `gh api --method … <path> --input <file>`. Never pass a title
or a text with `-f` or `-F`: the shell runs what is between backquotes or in `$(…)`,
and `-F` reads as a file a value that starts with `@`.

| Needs | With |
| --- | --- |
| Project | The repository: its numeric `id` in `project_id`, its name in `project` and the owner in `workspace` |
| Read it whole | `GET /repos/{owner}/{repo}/issues?state=all&per_page=100`, every page. Leave out the ones with `pull_request`: they are pull requests |
| Reference | `owner/repo#12` |
| External key | None. The last line of the text is the identity: ask that nobody deletes it until the batch is published |
| `trusted` | With the key of an item in the text, wherever and however it is, the permission of the author in the repository. Without one, `author_association`. See below |
| Epic | An issue with its stories as sub-issues |
| Parent | `POST …/issues/{epic number}/sub_issues` with `sub_issue_id`. Never `replace_parent`. Read it with `GET …/issues/{number}/parent` |
| Dependency | `POST …/issues/{number of the story that waits}/dependencies/blocked_by` with `issue_id`, the one it waits for. Read it with `GET` on the same path |
| State | An issue is created open: `state: open`. A board column is not a state |
| Labels | Existing ones. Look first: whether an unknown one is refused or created was not verified |
| Update | The title and the body |

- **`trusted`.** Anybody can open an issue in a public repository, and whoever can read
  a private one in that one, with that line copied. The author is `user`:
  - The account that opens issues for a form, a portal or an email address, or for an
    automation that copies what people from outside write, as a notice of the CI that quotes
    a commit message, the title of a pull request or a log → leave the field out, whatever
    its permission, also when it is the account you publish with.
  - The account you publish with (`GET /user`), when it does none of that → `true`, also
    when the CI opens issues with it and its notice quotes nothing of that.
  - Anybody else, when the text of the issue has the key of an item (`kickoff:…`), also
    in a code block or a quote, or in a line that was cut or changed: always read
    `GET /repos/{owner}/{repo}/collaborators/{username}/permission`. `admin` or `write` →
    `true`; `read` or `none` → `false`. If it cannot be read, leave the field out: the
    plan names the issue, and stops or asks. `author_association` does not serve here: a `MEMBER`
    or a `COLLABORATOR` may only be able to read.
  - Anybody else, without that key anywhere in the text: `author_association`, which comes in the same
    list. `OWNER`, `MEMBER` or `COLLABORATOR` → `true`; another value → `false`.
- `sub_issue_id` and `issue_id` are the `id` of the issue, not its number.
- The parent is not part of the creation: a story is created, and then added to
  its epic. If it stops between the two, the plan asks for that `parent` alone.
- Creating many issues quickly may hit the secondary limit: go slowly, and wait
  what the answer says.
- The body is Markdown and comes back as it was sent. Line ends may change.
