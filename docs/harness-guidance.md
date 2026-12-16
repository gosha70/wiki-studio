# Harness guidance pages

A harness loop proposes edits to its own skills and tool guidance, tests them
and accepts some of them. This page is the contract for turning one accepted
edit into a reviewed `workflow` page of the wiki.

## The accepted-edit record, version 1

The record is wiki-studio's input. Whatever accepts a harness edit writes
it; wiki-studio reads it and drafts a proposal from it. The format is
provisional: it is not part of any release until a real accepted edit has
used it, and it is not a proposal for the shared patch schema of the harness
epic, which does not exist yet. When that schema exists, it gets its own
reader here (see the mapping below).

A record is one JSON object per file, encoded as UTF-8.

### Fields

Version 1 has exactly these keys. An optional key is omitted when it has no
value; it is never `null`. Key order and whitespace do not matter.

| Field | JSON type | Required | Limits | Refused when |
|---|---|---|---|---|
| `harness_edit_version` | integer | yes | `1` (`contract.HARNESS_EDIT_FORMAT_VERSION`) | missing; not an integer (`true` and `"1"` are not); not a version this package reads: the message names the value and the versions read |
| `component` | string | yes | `skill` or `tool_guidance` | any other value, case included |
| `decision` | string | yes | `accepted` | `rejected`, `deferred` or anything else |
| `slug` | string | yes | 1-64 characters, `^[a-z0-9]+(?:-[a-z0-9]+)*$` | the pattern fails; `index` (lint wants slug `workflows` at `workflows/index.md`) |
| `title` | string | yes | 1-120 characters, rules S and T ([Unsafe text](#unsafe-text)) | a rule fails |
| `accepted_on` | string | yes | `YYYY-MM-DD`, a real calendar date | another shape, or no such date |
| `change_summary` | string | yes | 1-1000 characters, rule S | a rule fails |
| `when_to_use`, `steps`, `verification` | string | yes | 1-16384 characters after trimming, rule M | empty after trimming; a rule fails |
| `related` | array of strings | no | 0-20 entries, each 1-200 characters | an entry that is not a string, does not end in `.md`, has a character outside `A-Za-z0-9._/-`, is not a safe relative path (`promoter._is_safe_relative_path`), has a component starting with `.`, equals the page path, or repeats an earlier entry |
| `harness_file` | object | yes | exactly `path` and `sha` | another key or a missing one; `path` fails rule P; `sha` is not 7-40 lowercase hex (`revisions.SHA_MIN_LENGTH`, `SHA_MAX_LENGTH`) |
| `task_ref` | object | yes | one citation: the `issue`, `pr` or `url` form (rule C) | not exactly one of those forms; a `path` form |
| `evidence` | array | yes | 1-32 entries; 1-16 of them citations | empty; more than 32; no citation; more than 16 citations; an entry that is neither a citation object (rule C, any form) nor an opaque reference (rule R); a repeated entry |
| `evidence_schemas` | object of strings to strings | no | 0-16 pairs; key and value each rule R and at most 100 characters | another type; a rule fails |
| `reviewed_by` | string | no | 1-200 characters, rule S | a rule fails |

The page path is `workflows/<slug>.md`.

**Rule C (a citation).** The three source kinds of the schema's citation
rules. A citation has exactly the keys of one form:

- `{"issue": N}` or `{"pr": N}`: N is a JSON integer from 1 to 999999999
  (not a boolean), or a string `owner/repo#n` matching
  `^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#[1-9][0-9]{0,8}$`.
- `{"url": U, "retrieved": D}`: U is 1-2048 characters, starts with
  `https://` or `http://`, and every character is printable ASCII (`!` to
  `~`) except `` ` ``, `<`, `>`, `"` and `'`. The authority (the text between
  `//` and the next `/`, `?`, `#` or the end) holds no `@`, so a URL with user
  information such as `https://user:token@host/` is refused: it would publish
  a credential. The authority is a host with an optional port. The host is
  one or more labels joined by single dots, each label 1-63 characters of
  `A-Za-z0-9-` that neither starts nor ends with `-`, 1-253 characters in all
  (a dotted IPv4 address fits this form; a bracketed IPv6 literal and a
  trailing dot are refused). A port, when a `:` follows the host, is 1-5
  digits with a value from 1 to 65535. So `https:///missing-host`,
  `https://`, `https://host:`, `https://host:0`, `https://host:65536`,
  `https://host:12a`, `https://-bad.example/`, `https://a..b/` and
  `https://[::1]/` are refused. D follows the rule of `accepted_on`.
- `{"path": P, "sha": S}`: as `harness_file`.

**Rule P (a repository path).** 1-512 characters from `A-Za-z0-9._@+/-`, a
safe relative path (no empty, `.` or `..` component, not absolute). A
component may start with `.`, as in `.claude/skills/x/SKILL.md`. The path is
relative to the repository root or to a configured source root
(`--source-root`, `WIKI_STUDIO_SOURCE_ROOTS`). Whether the file exists is not
checked when the record is read: once the page is published, `findings`
reports `source-not-at-revision` for a file it cannot find at the sha.

**Rule R (an opaque reference).** 1-200 characters matching
`^[A-Za-z0-9][A-Za-z0-9._:/#@+=~%-]*$`, for example `contrast:report-12`.
An opaque reference is never resolved.

**Why 16 citations.** The rendered frontmatter has 8 fixed lines before its
closing marker (the opening marker, `page_type`, `slug`, `title`, `status`,
`last_reviewed`, `sources:` and `page_id`), 2 lines for the harness file, at
most 2 for the task and 2 per citation. With 16 citations it closes by line
45, inside the linter's rule that the frontmatter closes by line 50.

### Refusals and exit codes

The reader checks every field and collects every problem, in record order,
before it refuses. It then raises one `ContractViolationError` (exit 4)
whose message starts `harness-edit record refused:` and lists one problem
per line as `<field path>: <rule broken>`. The field path has the form
`evidence[3].retrieved`; an offending value is shown through `repr()` and
cut to 80 characters.

**A record given as a path** is taken as given, relative to the current
directory, as `promote` takes its directory:

- outside the root: `PathOutsideRootError` (exit 7; there is no override
  flag);
- missing, not a regular file, or unreadable: `SourceMissingError` (exit 5);
- larger than 262144 bytes, not UTF-8, not JSON (including `NaN`,
  `Infinity` and a key repeated in one object), or not a JSON object at the
  top: exit 4.

**A record given as a mapping** gets the same field rules. A value of a type
no field takes, such as a tuple, a float or `None`, is refused (exit 4).

**Exit codes.** Only codes of the existing contract are used; no new code is
added.

- **5**: the record file is missing.
- **4**: a malformed record; a target page the path refuses
  ([Existing pages](#existing-pages), [Older records](#older-records)); a
  live page whose bytes are not UTF-8.
- **7**: a record path outside the root; a symlink at the page path (the
  refusal of `read_page`).
- **6**: an existing proposal directory of the same name that is stale, or
  that holds a `receipt.json` (an interrupted promotion: run `promote` on it
  again).
- **9**: the proposed page fails lint.

An error a called verb raises keeps its code; for example, a lock timeout
is that verb's 10. Every refusal writes nothing: no proposal, no staging
directory left behind, and the wiki unchanged.

### Unsafe text

The record's text reaches the page's frontmatter, its headings and its
body. Unsafe text is refused, never escaped. Three rules decide what is
unsafe, then the table below applies them field by field.

**Rule S (single-line text).** No character of Unicode general category
Cc, Cf, Cs, Zl or Zp: so no line break of any kind (`\n`, `\r`, `\x0b`,
`\x0c`, `\x1c`-`\x1e`, `\x85`, U+2028, U+2029), no tab, no bidi control and
no lone surrogate. No leading or trailing whitespace.

**Rule T (the title, on top of rule S).** The first character is a letter or
a digit (category L or N). None of `[`, `]`, `\`, `` ` ``, `<` or `>`.
Neither `: ` nor ` #`. The last character is not `:`.

**Rule M (a Markdown block).** Leading and trailing lines that are empty or
only whitespace are trimmed; nothing else is changed. Then:

- No character of category Cc except `\n` and `\t` (so `\r` is refused: one
  line ending), and none of Cf, Cs, Zl or Zp.
- **Fences.** A line matching `` ^ {0,3}(`{3,}|~{3,}) `` opens a fence
  (`revisions._FENCE_OPEN_RE`). It closes on a line of at most three spaces,
  the same character at least as many times, and only spaces or tabs after.
  A fence still open at the end of the block is refused.
- These fence lines are refused too, because a CommonMark parser reads them
  differently from this scanner:
  - (a) a backtick fence line with another backtick after its opening run
    (`` ```a`b `` is not a fence to CommonMark, so the lines after it are not
    inside a code block);
  - (b) while a fence opened at indent k is open, a non-blank line indented
    less than k, its closing line included (in a list item such a line ends
    the item and the code block with it);
  - (c) a fence opened directly on a list marker, nested markers included
    (`` - ``` `` or `` 1. - ``` ``: its content belongs to the list item, so
    its end is not where this scanner puts it).
- **Outside fences** these lines are refused:
  - an ATX heading of level 1 or 2 (`^ {0,3}#{1,2}([ \t]|$)`);
  - a line of only `=` or only `-` characters (`^ {0,3}(=+|-+)[ \t]*$`: a
    setext underline, a front matter marker);
  - the start of an HTML block that runs to its own end marker
    (`^ {0,3}<(!|\?|(?i:script|pre|style|textarea)([ \t>]|$))`);
  - (d) any other line that starts an HTML tag
    (`^ {0,3}</?[A-Za-z][A-Za-z0-9-]*([ \t/>]|$)`: CommonMark HTML blocks of
    types 6 and 7, which hide a fence line right after them);
  - (e) a line that, at any indent, is a heading of level 1 or 2 or a line of
    only `=` or only `-` once its leading spaces and tabs are ignored,
    checked again after each leading container marker is removed in turn (a
    blockquote `>` with one optional space or tab after it, or a list marker
    `-`, `+`, `*` or `\d{1,9}[.)]` followed by spaces, tabs or the line's
    end). `> ## X`, `- ## X`, `1. ## X`, `> Text` then `> ---`, a nested
    item's `    ---`, `* Text` then `    -`, and `- item` then `    ## X` are
    all level-2 headings to CommonMark inside a quote or a list item. Rule
    (e) also refuses a top-level indented `    ## x`, which is indented code
    only outside a list: a rule that reads one line at a time cannot tell the
    two apart, so it refuses both.
- **Allowed:** headings of level 3 to 6, lists, tables, links, a fence
  indented under a numbered step (`1. Run:` then a fence at three spaces
  whose lines are indented three spaces too), and every line inside a closed
  fence.

The refusal names the field, the line number inside the field and the rule.
Random testing of these rules against a CommonMark parser is a sample, not a
proof: with (a)-(e), 500,000 random blocks that include quote and list
prefixes gave no broken page. The tests that place each refused block into a
page and parse it are what guard the rule.

**The choice, field by field.** Refuse, never escape, except where the
column says the text cannot be unsafe.

| Field | Where it is rendered | Unsafe text | Choice and reason |
|---|---|---|---|
| `slug`, `component`, `decision`, `accepted_on`, `harness_edit_version`, `sha`, `issue`, `pr`, `retrieved` | frontmatter, paths, `## Evidence` | none: their patterns admit no space, line break or Markdown syntax | nothing to escape |
| `title` | a plain YAML scalar, the H1 line, the index link text | a line break or control character (a new frontmatter line or heading); `: `, ` #`, a leading indicator or quote (read differently by YAML readers); `[`, `]`, `\`, `` ` ``, `<`, `>` (they break the index link or the H1) | **refuse** (rules S and T). Quoting is not used: the package's own frontmatter readers disagree on quoted values (`lint._field` strips double quotes only, `review.frontmatter_value` one pair of double quotes, `api._page_title` strips both kinds without unescaping, `yaml_lite.unquote` unescapes single quotes), so a quoted title would not read the same everywhere |
| `change_summary`, `reviewed_by` | after a fixed list-item prefix in `## Evidence` | a line break or control character | **refuse** (rule S). On one line after `- Change: ` the text cannot start a heading, a fence, an HTML block or front matter; a link in it is checked by lint before the proposal exists (exit 9) |
| `when_to_use`, `steps`, `verification` | each as the body of its own H2 | a heading of level 1 or 2, a setext underline, `---`, an unclosed fence, a fence CommonMark reads differently (a backtick after the opening run, an under-indented line inside it, a fence on a list marker), an HTML block of CommonMark types 1-7, a heading of level 1 or 2 or a setext underline behind a quote or list marker or at any indent, a hidden line break | **refuse** (rule M). Escaping would change the guidance text, so the page would no longer show the accepted edit verbatim, and a later record would have to reproduce the escaped bytes to be up to date; the writer is a program that can fix the record and send it again |
| `related`, `path` | a link target, a plain YAML scalar | spaces, `)`, quotes, `: `, ` #`, line breaks | none: the character sets of [Fields](#fields) exclude them |
| `url` | a plain YAML scalar, inside a code span in `## Evidence` (never a link target) | spaces, quotes, a backtick, `: `, ` #`, line breaks; `)` is harmless here because the URL is never a link target | none: rule C excludes them |
| opaque references, `evidence_schemas` | inside code spans in `## Evidence` | a backtick (it ends the span), `](` (a link lint would check) | none: rule R excludes them |

The render puts every block after its own heading and a blank line, so a
blank line closes every other open construct before the next heading. A
record that passes these rules is built to render a page with exactly five
H2 headings, in order: `## When to use this`, `## Steps`, `## Verification`,
`## Related` and `## Evidence`; the tests check it.

### Existing pages

When the page path exists, the page is read once with `api.read_page` (exit
7 for a symlink, exit 4 for bytes that are not UTF-8). Its frontmatter is
split as the linter splits it: line 1 is exactly `---`, and the first line
matching `^---\s*$` closes it, within 50 lines. Its keys are the keys at
column 0.

The update is refused (exit 4) when:

- (a) the frontmatter cannot be split;
- (b) `page_type` is not `workflow`;
- (c) it carries `superseded_by`: `approve` never approves a replaced page,
  and new guidance belongs on the page that replaced it;
- (d) its `status` is `deprecated`: that is the end state of the rollback
  procedure, and bringing the page back is a human's step;
- (e) it carries a key the render does not produce, that is any key except
  `page_type`, `slug`, `title`, `status`, `last_reviewed`, `sources` and
  `page_id`. This covers memkernel's `corrects`, `memkernel_ref`,
  `memkernel_sha256` and `memkernel_hash_scheme`, which wiki-studio keeps
  byte for byte, and any other key: keeping it would make the page more than
  a function of the record, and dropping it would lose another writer's
  data;
- (f) its `page_id` is present and malformed;
- (g) the record is older ([Older records](#older-records)).

The message names the page, each reason and the remedy: remove the key or
the marker with an ordinary `propose --from` update, or use another slug.

What an update replaces: a `status` of `draft`, `stable` or anything else
becomes `stable`; every key of the render's set is replaced by the render;
the body is replaced whole, so a curator's hand edits are replaced (the
proposal's diff and its `fact_warnings` show it). A valid live `page_id` is
kept, and a page without one gets a fresh one. No key is kept and none is
dropped silently.

### Older records

"Older" is read from the record's `accepted_on` and the live page's
`last_reviewed`. The render writes `last_reviewed` as `accepted_on`, so a
page this path wrote carries its record's date. A create has no order to
check. For an update:

- When the live page has no `last_reviewed` key, or its value is not a
  `YYYY-MM-DD` calendar date, the update is refused (exit 4): the order
  cannot be known. The message names the missing key or the value.
- When `accepted_on` is earlier than the live `last_reviewed`, the update is
  refused (exit 4) with the message "the page was last reviewed on
  <live date>, after this edit was accepted on <accepted_on>" and the remedy
  "check the edit against the current page and, if it still applies, accept
  it again with a new date".

The message never claims that a newer accepted edit is live. A curator also
moves `last_reviewed` forward by hand when a cited file changes, so a later
date can come from a review rather than an edit. Refusing is still the safe
choice, because the record cannot show that it has seen the later review.

The same date is not older: two records accepted on one day are applied in
the order they arrive, and the reviewer's diff and the update's
`base_sha256` guard them. Pending proposals are not consulted: two proposals
drafted from the same live page carry the same `base_sha256`, so the first
one promoted makes the other fail at `promote` (exit 9) and at a rerun (exit
6). Exit 4 is used because the record contradicts the wiki's state; 6 and 9
keep their meanings. The check never reads the clock.

### Mapping to memkernel's lesson, version 1

memkernel's lesson schema version 1 was read at commit
`434a511fc145b6c9bb90edcb9b4796452d03053d` (committed 2026-12-11), file
`docs/schemas/lesson-v1.md`, with read-only git. A lesson records one harness
edit that was proposed, tested, and accepted, rejected or deferred; its
memory content is the proposed edit, and its fields are one `lesson` object.
The table has one row per record field and per lesson field.

| Record field | Lesson field | Verdict | Note |
|---|---|---|---|
| `harness_edit_version` | `schema_version` | renamed (`schema_version`) | the lesson's is the string `"1"` and refuses the number; this record's is the integer `1` and refuses the string |
| `component` | `component` | same | this record takes two of the lesson's conventional values, `skill` and `tool_guidance`, spelled the same |
| `decision` | `decision` | same | this record takes only `accepted`; the lesson also takes `rejected` and `deferred` |
| `slug` | — | not in the lesson | |
| `title` | — | not in the lesson | |
| `accepted_on` | — | not in the lesson | the lesson's `created_at` is when memkernel wrote it, not when the edit was accepted |
| `change_summary` | — | not in the lesson | the lesson's memory content is the proposed edit itself, not a field |
| `when_to_use` | — | not in the lesson | |
| `steps` | — | not in the lesson | |
| `verification` | — | not in the lesson | |
| `related` | — | not in the lesson | |
| `harness_file` | — | not in the lesson | |
| `task_ref` | `task_ref` | same name, different shape (a citation object here; free text in the lesson) | |
| `evidence` | `evidence` | same name, different shape (here each entry is a citation object or an opaque reference under rule R; in the lesson, a list of opaque strings) | an opaque reference here is a lesson evidence string |
| `evidence_schemas` | `evidence_schemas` | same | an object of strings to strings in both; this record limits it to 16 pairs under rule R |
| `reviewed_by` | `reviewed_by` | same | the caller's claim in both, never checked; this record applies rule S and 200 characters |
| — | `applicability` | lesson only (not read) | |
| — | `repo` | lesson only (not read) | |
| — | `task_type` | lesson only (not read) | |
| — | `confidence` | lesson only (not read) | |
| — | `expires_at` | lesson only (not read) | |
| — | `created_at` | lesson only (not read) | set by memkernel |

**The second reader.** Each input format gets its own reader onto the same
internal value, `HarnessEdit`, chosen by the format's version key; the
render does not change. When the epic's patch schema exists, it gets a
reader here, and version 1 of this record stays readable.

### Example

One complete record that passes every rule above. Its `related` entry must
name a page that exists in the wiki, or lint refuses the proposal (exit 9).

```json
{
  "harness_edit_version": 1,
  "component": "skill",
  "decision": "accepted",
  "slug": "release-notes-skill",
  "title": "Release notes skill",
  "accepted_on": "2026-12-14",
  "change_summary": "Check the tag before drafting release notes.",
  "when_to_use": "When a release tag exists and its notes are not written yet.",
  "steps": "1. Run `git tag --list`.\n2. Draft the notes from the CHANGELOG section of that tag.",
  "verification": "The notes name the tag and every entry of its section.",
  "related": ["concepts/release-tags.md"],
  "harness_file": {"path": ".claude/skills/release-notes/SKILL.md", "sha": "0123abc"},
  "task_ref": {"issue": "example-org/harness#12"},
  "evidence": [
    {"pr": "example-org/harness#14"},
    {"url": "https://example.com/harness/runs/12", "retrieved": "2026-12-14"},
    "contrast:report-12"
  ],
  "evidence_schemas": {"contrast": "1"},
  "reviewed_by": "maintainer"
}
```
