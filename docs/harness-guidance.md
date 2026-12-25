# Harness guidance pages

A harness loop proposes edits to its own skills and tool guidance, tests them
and accepts some of them. This page is the contract for turning one accepted
edit into a reviewed `workflow` page of the wiki.

## The accepted-edit record, version 1

The record is wiki-studio's input. Whatever accepts a harness edit writes
it; wiki-studio reads it and drafts a proposal from it. Version 1 ships from
0.11.0. Its first real use was code-copilot-team PR 614's change to its
`auto-build-loop` skill: the page was proposed, promoted and linted, and
landed in that repository's wiki with code-copilot-team PR 635 on
2026-12-24. What that use found is
[version 2](#the-accepted-edit-record-version-2). Version 2 is newer than
0.11.0: 0.11.0 reads version 1 only and refuses a version 2 record, and the
package built from this repository after 0.11.0 reads versions 1 and 2. A
version 1 record keeps working unchanged. It is not a proposal for the
shared patch schema of the harness epic, which does not exist yet. When that
schema exists, it gets its own reader here (see the mapping below).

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
| `title` | a plain YAML scalar, the H1 line, the index link text | a line break or control character (a new frontmatter line or heading); `: `, ` #`, a leading indicator or quote (read differently by YAML readers); `[`, `]`, `\`, `` ` ``, `<`, `>` (they break the index link or the H1) | **refuse** (rules S and T). Quoting is not used: the package's own frontmatter readers disagree on quoted values (`lint._field` strips double quotes only, `review.frontmatter_value` one pair of double quotes, `api._page_title` one pair of either kind, `''` read as `'` inside single quotes (0.11.0 and older builds strip both kinds from each end without unescaping), `yaml_lite.unquote` unescapes single quotes), so a quoted title would not read the same everywhere |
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
| `harness_copies` (version 2) | — | not in the lesson | the lesson names no file; its memory content is the proposed edit |
| `reviewed_on` (version 2) | — | not in the lesson | the lesson's `created_at` is when memkernel wrote it, and its `reviewed_by` says who reviewed, not when |
| `revisit_when` (version 2) | — | not in the lesson | the lesson's `expires_at` is a time after which the lesson is hidden, not a condition for checking the guidance again |
| — | `applicability` | lesson only (not read) | |
| — | `repo` | lesson only (not read) | |
| — | `task_type` | lesson only (not read) | |
| — | `confidence` | lesson only (not read) | |
| — | `expires_at` | lesson only (not read) | |
| — | `created_at` | lesson only (not read) | set by memkernel |

**The second reader.** Each input format gets its own reader onto the same
internal value, `HarnessEdit`, chosen by the format's version key; version 2
of this record changes the render only where a version 2 key or a quoted
title is present ([version 2](#the-accepted-edit-record-version-2)), so a
version 1 record renders as before. When the epic's patch schema exists, it
gets a reader here, and version 1 of this record stays readable.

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

## The accepted-edit record, version 2

This section is the contract for version 2, written and reviewed before the
code that reads it. Version 2 is newer than 0.11.0, which reads version 1
only and refuses a version 2 record; the package built from this repository
after 0.11.0 reads versions 1 and 2
([The versions read](#the-versions-read)).

### What changed and why

Version 1 was tried on a real accepted edit on 2026-12-24: code-copilot-team
PR 614's change to its `auto-build-loop` skill. Propose, promote and lint
worked, and the page was opened for review as code-copilot-team PR 635,
which landed it the same day. The
trial, recorded on issue 203 that day, found four things version 1 cannot
say. Version 2 adds exactly these:

1. **A title with `: `.** Rule T refuses `: `, ` #` and a final `:`, because
   version 1 writes the title as a plain YAML scalar, so "Auto-build: a build
   session builds every task" had to be reworded. Version 2 writes such a
   title double-quoted ([Titles in version 2](#titles-in-version-2)).
2. **One edit, several copies.** PR 614 changed the same skill in five
   files: `shared/skills/` and four adapter copies. Version 1 takes one
   `harness_file`, so the others could only be listed as evidence, which
   they are not. Version 2 adds `harness_copies`.
3. **The page date.** Version 1 writes `last_reviewed` as `accepted_on`, so a
   page reviewed two days after the edit was accepted, citing a source
   retrieved that day, still shows the earlier date. Version 2 adds
   `reviewed_on`.
4. **The revisit line.** `findings` quotes a page's `Revisit when:` line in
   every `source-revision-changed` finding. Version 1 carries one only as a
   line its writer puts inside a block, which the writer has to know to do.
   Version 2 adds `revisit_when`.

Nothing else changes: no new page type, frontmatter key, exit code, CLI flag
or MCP tool, and the `index.md` and `log.md` lines are version 1's (the log
line stays dated `accepted_on`; where those lines go is issue 210, apart
from this version).

### The versions read

The record's `harness_edit_version` chooses the rules:

- **Version 1** is read by exactly the
  [version 1 rules](#the-accepted-edit-record-version-1). A version 2 key in
  it is refused (exit 4) as "not a key of version 1", and a title with `: `
  is still refused by its rule T. It renders the page, `index.md` line and
  `log.md` line it rendered before version 2 existed, byte for byte, so a
  page it published still reads `up_to_date` when the record is sent again.
- **Version 2** is read by the version 1 rules, with the title rule of
  [Titles in version 2](#titles-in-version-2), which is rule T without its
  text part, plus the
  three optional keys below. Its problems are collected with version 1's, in
  record order, in the same `harness-edit record refused:` message.
- **Any other version** is refused (exit 4); the message names the value and
  the versions read.

`info --json` reports `formats.harness_edit: 2`, the highest version read.

### Fields in version 2

Version 2 has every key of version 1 and these three, all optional. As in
version 1, an optional key is omitted when it has no value; it is never
`null`, and an empty array is refused.

| Field | JSON type | Required | Limits | Refused when |
|---|---|---|---|---|
| `harness_edit_version` | integer | yes | `2` | as in version 1 |
| `harness_copies` | array of strings | no | 1-16 entries, each rule P | empty; more than 16; an entry that is not a string or fails rule P; an entry equal to `harness_file.path`, to an earlier entry, or to the `path` of an `evidence` entry of the `{path, sha}` form |
| `reviewed_on` | string | no | `YYYY-MM-DD`, a real calendar date, not earlier than `accepted_on` | another shape; no such date; earlier than `accepted_on` |
| `revisit_when` | string | no | 1-500 characters, rule S | a rule fails; any of `when_to_use`, `steps` or `verification` has a `Revisit when:` line ([The revisit line](#the-revisit-line)) |

**The copies** are the same edit, at the same commit as `harness_file`, in
other files of the repository: an adapter's copy of a shared skill, for
example. They take no sha of their own. They are not sources: they are not
written in `sources:`, so `findings` checks `harness_file` alone, and a
later edit of the skill gives one `source-revision-changed` finding, not one
per copy. A copy that changes on its own is therefore not flagged. A copy
also listed in `evidence` as `{path, sha}` would be a checked source after
all, so that is refused. Because the copies add no `sources:` lines, the
frontmatter line count of [Why 16 citations](#fields) is unchanged.

**The page date** is the date a person checked this accepted edit against
the current page: `reviewed_on` when given, else `accepted_on`. The render
writes it as the page's `last_reviewed`. `accepted_on` stays the date the
edit was accepted, on the `Accepted on:` line and in the `log.md` line. The
check against `accepted_on` never reads the clock.

### Titles in version 2

Version 2's title rule is rule T without its text part: `: `, ` #` and a
final `:` are allowed. Everything else of rules S and T stays: the 1-120
characters, a first character that is a letter or a digit, and none of `[`,
`]`, `\`, `` ` ``, `<` or `>`.

A version 2 title that contains `: ` or ` #`, or ends with `:`, is written in
the frontmatter as a double-quoted scalar, `title: "<title>"`. Such a title
is refused (exit 4) when it also contains `"` or ends with `'`. Every other
title is written plain, as in version 1, so a version 2 title that version 1
accepts writes the same `title:` line. The H1 and the `index.md` link text
are the title unquoted, as in version 1.

**Why the readers now agree.** Version 1 refused quoting because the
package's frontmatter readers disagree on quoted values (the `title` row of
[Unsafe text](#unsafe-text)). They differ on single quotes, on backslash
escapes and on quotes at one end only. A title quoted by this rule has
double quotes at both ends, no `"` inside, no `\` (rule T refuses it) and no
final `'`, and each reader gives the same unquoted text:

- `lint._field` removes a leading `"` and a trailing `"`;
- `review.frontmatter_value` removes one pair of `"`;
- `api._page_title` removes one pair of matching quotes, as
  `yaml_lite.unquote` does (since issue 213). In 0.11.0 and older builds it
  strips every leading and trailing `"`, then every leading and trailing
  `'`: the title starts with a letter or a digit, so nothing else of it is
  stripped, but a final `'` would be, which is why it is refused;
- `yaml_lite.unquote` removes one pair of `"` and unescapes nothing, which
  loses nothing because the title holds no `\`;
- a YAML reader reads a double-quoted scalar with no `\` and no `"` inside
  as the text between the quotes, `: ` and ` #` included;
- memkernel's page parser removes one pair of matching quotes. Read with
  read-only git at memkernel commit
  `4a3a7942f5f08358ee427dff402f8b4e44dc5da9` (main, committed 2026-12-23),
  file `src/memkernel/wiki/pages.py`: `parse_page`, which `WikiImporter`
  calls, splits each column-0 frontmatter line at its first `:` and passes
  the value to `_unquote`, which strips surrounding whitespace and removes
  one pair of matching `"` or `'` quotes, unescaping nothing. So
  `title: "Auto-build: a build session builds every task"` imports as
  `Auto-build: a build session builds every task`.

### Evidence lines in version 2

`## Evidence` gains up to two kinds of line. In order, its lines are:

```text
- Change: <change_summary>
- Component: <component>
- Same edit, also in: `<path>`
- Accepted on: <accepted_on>
- Reviewed on: <reviewed_on>
- Task: `<task_ref>`
- Evidence: `<entry>`
- Evidence schema: `<name>` <version>
- Reviewed by (the record's claim, not an approval): <reviewed_by>
```

There is one `Same edit, also in:` line per `harness_copies` entry, in
record order, and none when the key is absent; the `Reviewed on:` line is
there only when `reviewed_on` is given. The other lines are version 1's.

### Older edits in version 2

Version 1's [Older records](#older-records) compare one date. A version 2
record has two, the page date and `accepted_on`, so an update by a version
2 record has two checks. Version 1's checks of the live `last_reviewed`
come first and are unchanged: when it is missing or not a `YYYY-MM-DD`
calendar date, the update is refused (exit 4). Then the update is refused
(exit 4), naming each check that fails, when:

1. **The page date is earlier than the live `last_reviewed`.** The message
   is "the page was last reviewed on <live date>, after this record's page
   date <date>". A record without `reviewed_on` gets version 1's message
   instead, "the page was last reviewed on <live date>, after this edit was
   accepted on <accepted_on>". The remedy is version 1's and also names
   `reviewed_on`: "check the edit against the current page and, if it still
   applies, accept it again with a new date, or give the date of that check
   as `reviewed_on`".
2. **`accepted_on` is earlier than the live page's acceptance date.** The
   message is "the live guidance was accepted on <live date>, after this
   edit was accepted on <accepted_on>", with version 1's remedy. The live
   acceptance date is the first line of the form
   `- Accepted on: YYYY-MM-DD` in the live page's `## Evidence` section,
   with both the heading and the line read outside fenced code (a `steps`
   block may show an example page). When there is no such line, it is the
   live `last_reviewed`: a page version 1 wrote carries both as one date.

So a re-review of the same edit, with the same `accepted_on` and a later
`reviewed_on`, updates the page, even after a curator moved its
`last_reviewed` forward, as long as `reviewed_on` is not earlier than that
date. A record whose `reviewed_on` is today but whose edit was accepted
before the live guidance is refused by the second check: without it, an
older edit marked reviewed today would replace newer guidance. The same date
is not older, in either check, and pending proposals are not consulted, as
in version 1.

A version 1 record keeps version 1's one check, on `accepted_on`, with its
message.

### The revisit line

`revisit_when` is rendered as the last line of `## Verification`, after the
`verification` block and a blank line:

```text
## Verification

<verification>

Revisit when: <revisit_when>
```

`findings` reads it: `revisions.revisit_when` takes the first body line,
outside fenced code, whose text after optional leading whitespace and a list
marker starts with `Revisit when:`, and each `source-revision-changed`
finding of the page quotes it. It reads only the first such line, and the
three blocks come before the rendered one, so a version 2 record that gives
`revisit_when` is refused (exit 4) when any of `when_to_use`, `steps` or
`verification` has a line that, after optional leading whitespace and a
list marker, starts with `Revisit when:` outside fenced code. The refusal
names the field and the line number inside it.

A version 1 record has no `revisit_when` key and is still read as before: it
carries the line inside one of its blocks, usually as the last line of
`verification`, and `findings` reads the first such line on the page. A
version 2 record that does not give the key may do the same.

### Unsafe text in version 2

The version 1 rules and [their table](#unsafe-text) apply. For the version 2
values:

| Field | Where it is rendered | Unsafe text | Choice and reason |
|---|---|---|---|
| `title`, quoted | a double-quoted YAML scalar, the H1 line, the index link text | as in version 1, apart from `: `, ` #` and a final `:`; a `"` (it ends the scalar); a final `'` (the `api._page_title` of 0.11.0 and older builds drops it); a `\` (an escape to a YAML reader) | **refuse**: `\` by rule T, `"` and a final `'` by the quoting rule. Escaping is not used, because `yaml_lite.unquote` and memkernel's parser unescape nothing |
| `harness_copies` | inside a code span in `## Evidence` | a backtick, spaces, a line break | none: rule P excludes them |
| `reviewed_on` | `last_reviewed` in the frontmatter, `## Evidence` | none: its pattern admits no space, line break or Markdown syntax | nothing to escape |
| `revisit_when` | after the fixed prefix `Revisit when: `, as the last line of `## Verification` | a line break or control character | **refuse** (rule S). On one line after that prefix the text cannot start a heading, a fence, an HTML block or front matter; a link in it is checked by lint before the proposal exists (exit 9) |

The page still has exactly the five H2 headings of version 1, in their
order.

### Example, version 2

The version 1 example as a version 2 record: a title with `: `, the skill's
shared file and two adapter copies, a review two days after the acceptance,
and a revisit line. As in version 1, its `related` entry must name a page
that exists in the wiki, or lint refuses the proposal (exit 9).

```json
{
  "harness_edit_version": 2,
  "component": "skill",
  "decision": "accepted",
  "slug": "release-notes-skill",
  "title": "Release notes: check the tag first",
  "accepted_on": "2026-12-14",
  "reviewed_on": "2026-12-16",
  "change_summary": "Check the tag before drafting release notes.",
  "when_to_use": "When a release tag exists and its notes are not written yet.",
  "steps": "1. Run `git tag --list`.\n2. Draft the notes from the CHANGELOG section of that tag.",
  "verification": "The notes name the tag and every entry of its section.",
  "revisit_when": "the release process stops tagging releases.",
  "related": ["concepts/release-tags.md"],
  "harness_file": {"path": "shared/skills/release-notes/SKILL.md", "sha": "0123abc"},
  "harness_copies": [".claude/skills/release-notes/SKILL.md", ".codex/skills/release-notes/SKILL.md"],
  "task_ref": {"issue": "example-org/harness#12"},
  "evidence": [
    {"pr": "example-org/harness#14"},
    {"url": "https://example.com/harness/runs/12", "retrieved": "2026-12-16"},
    "contrast:report-12"
  ],
  "evidence_schemas": {"contrast": "1"},
  "reviewed_by": "maintainer"
}
```

It renders this page; the `page_id` is the live page's on an update and a
fresh one on a create:

```markdown
---
page_type: workflow
slug: release-notes-skill
title: "Release notes: check the tag first"
status: stable
last_reviewed: 2026-12-16
sources:
  - path: shared/skills/release-notes/SKILL.md
    sha: 0123abc
  - issue: example-org/harness#12
  - pr: example-org/harness#14
  - url: https://example.com/harness/runs/12
    retrieved: 2026-12-16
page_id: pg-0123456789abcdef0123456789abcdef
---

# Release notes: check the tag first

## When to use this

When a release tag exists and its notes are not written yet.

## Steps

1. Run `git tag --list`.
2. Draft the notes from the CHANGELOG section of that tag.

## Verification

The notes name the tag and every entry of its section.

Revisit when: the release process stops tagging releases.

## Related

- [concepts/release-tags.md](../concepts/release-tags.md)

## Evidence

- Change: Check the tag before drafting release notes.
- Component: skill
- Same edit, also in: `.claude/skills/release-notes/SKILL.md`
- Same edit, also in: `.codex/skills/release-notes/SKILL.md`
- Accepted on: 2026-12-14
- Reviewed on: 2026-12-16
- Task: `issue: example-org/harness#12`
- Evidence: `pr: example-org/harness#14`
- Evidence: `url: https://example.com/harness/runs/12 (retrieved 2026-12-16)`
- Evidence: `contrast:report-12`
- Evidence schema: `contrast` 1
- Reviewed by (the record's claim, not an approval): maintainer
```

The copies are in `## Evidence` and not in `sources:`, the title is quoted
in the frontmatter only, and `last_reviewed` is `reviewed_on`.

## From record to approved page

The path from an accepted edit to a published page has three steps, and
only the first one is automatic:

1. The host calls `api.propose_guidance` with the record. It writes one
   proposal and nothing else: never a page, never a receipt, never an
   approval.
2. A human reads the proposal and runs `promote`, which publishes the page.
3. On a governed wiki, a human runs `approve` for the published page.

```python
from pathlib import Path

from wiki_studio import api
from wiki_studio.paths import WikiPaths

paths = WikiPaths.for_root(Path("."))
result = api.propose_guidance(Path("accepted-edit.json"), paths, by="harness")  # GuidanceResult
print(result.state, result.page, result.action, result.proposal_dir)
for warning in result.fact_warnings:  # facts an update removes from the live page
    print("check:", warning)
```

The record is a file path, taken relative to the current directory and
refused outside the root (exit 7), or a mapping with the same keys. `by`
names the proposer recorded in the proposal's `plan.json`. The call returns
a `GuidanceResult` in one of three states:

- `proposed`: a new proposal at `result.proposal_dir`, named
  `harness-<slug>-<12 hex of the record's sha256>`, holding a `create` of
  `workflows/<slug>.md` with its `index.md` and `log.md` lines, or an
  `update` guarded by the live page's sha256 with its `log.md` line;
- `already_proposed`: the same record's proposal exists and still fits the
  live page; nothing is written and `result.proposal_dir` names it;
- `up_to_date`: the live page already has the bytes the record renders;
  nothing is written and no proposal is named.

The call never promotes or approves, calls no model and takes no lock of its
own. Its refusals are the exit codes of
[Refusals and exit codes](#refusals-and-exit-codes); each writes nothing.

### From the command line

`propose --harness-edit` makes the same call, with `--by` as `by`:

```sh
wiki-studio propose --harness-edit <record.json>
```

For `proposed` and `already_proposed` the first line of stdout is the
proposal directory, then `  <action> <page path>`; an update's fact-check
lines follow on stderr, as `propose --from` prints them. For `up_to_date`
stdout is empty. The state always goes to stderr as
`harness-edit: <state> <page path>`, and the exit code is 0 in all three
states. Its refusals:

- `--promote`, `--name` or `--rationale` with `--harness-edit`: exit 4
  before the record is read, nothing written. The path only proposes; the
  proposal's name and rationale come from the record.
- `--harness-edit` with `--from`, or neither of them: a usage error
  (exit 2), as a missing `--from` is.
- Every refusal of the call keeps its exit code (4, 5, 6, 7 or 9).

## What review means here

**The review gate is the boundary between the proposal and `promote`.** It
is procedural, not enforced: `promote`'s `--by` (the `by` argument) records
who promoted, as attribution, not authentication, and a host that runs
`promote` on its own proposal passes the gate without a human. The gate
holds only where the host leaves `promote` to a person.

**What the reviewer reads.** A proposal holds full pages under
`<proposal>/preview/`, not a diff. For an update, compare the live page with
the proposed one; `<wiki>` is the wiki directory (`knowledge/wiki` by
default) and `<proposal>` the directory the call returned:

```sh
git diff --no-index <wiki>/workflows/<slug>.md <proposal>/preview/workflows/<slug>.md
```

It works outside a git repository, prints the changed lines and exits 1
when the files differ (0 when they are the same). A create has no live page:
read `<proposal>/preview/workflows/<slug>.md` whole, and the lines it adds in
`preview/index.md` and `preview/log.md`. Then publish, and on a governed
wiki approve:

```sh
wiki-studio promote <proposal>
wiki-studio approve workflows/<slug>.md
```

**Approval is a record after publication.** `promote` publishes the page;
`approve` writes an approval record for its live revision under
`.audit/approvals/`. On a governed wiki (the manifest's policy sets
`approval_required: true`) a promoted page that has no approval is reported
as not approved: `review_state` gives `unapproved`, and `gate_check` classes
it a `breach` with the reason `no_approval`, until someone approves it. The
default policy needs no approval: the promoted page is published and no
approval record is written. A policy with `auto_approve_on_promote` records
the approval at `promote`.

**`reviewed_by` is the record's claim, never an approval.** It is printed in
the page's `## Evidence` section as "Reviewed by (the record's claim, not an
approval)" and writes no approval record; nothing checks who it names.

## What an update replaces

The page is a function of the record, so the next accepted edit for a slug
replaces the whole page:

- **A curator's hand edits are replaced.** The body is rendered from the
  record again. The diff above shows every line that goes, and the result's
  `fact_warnings` (also in the proposal's `plan.json`) name facts the update
  removes: a backticked name, a number with a unit, a path.
- **A hand-written page is replaced whole, its citations included.** An
  update of a `workflow` page that another writer wrote at the same path
  (with only the keys the render produces, see
  [Existing pages](#existing-pages)) replaces its body and its `sources`.
  Only the reviewer's reading of the diff protects what the page said
  before.
- **A changed title** updates the page's frontmatter and its H1, but the
  render appends an `index.md` line only on a create, so the old link text
  stays in `index.md`. A curator corrects that line by hand.

## The harness file and drift

`harness_file` cites the file the edit changed at the commit it was
accepted. The path must be in the wiki's repository or in a configured
source root (`--source-root`, `WIKI_STUDIO_SOURCE_ROOTS`). Once the page is
published, `findings` reports `source-not-at-revision` for a cited file it
cannot find at that sha, and `source-revision-changed` when a later commit
changed the file: the guidance may no longer match the harness. The record is
not checked against the repository when it is read; `findings` is where
drift shows.

## When the path refuses a rerun

The proposal's name comes from the record, so sending the same record again
finds its earlier proposal first:

- **A stale proposal** (exit 6). A directory of that name exists but no
  longer fits: the live page changed after it was drafted, a create's target
  was written meanwhile, or its `plan.json` is not this record's edit. The
  refusal names the folder. Check it for a curator's edits, then remove it
  and send the record again. The path never removes it.
- **An interrupted promotion** (exit 6). The folder holds a `receipt.json`:
  a `promote` of it stopped before it finished, and the page may be live
  while the record of the promotion (its archive under `.applied/`, which a
  rollback needs) is not. The refusal names the folder. Run `promote` on it
  again: it resolves the receipt, finishing a committed promotion's archive
  or promoting afresh when the commit did not happen, and applies nothing
  twice. The page is not reported `up_to_date` until then.

## Lint before the proposal

The call proposes the edits into a private staging directory first and
checks them there with `promote`'s dry run, so a page that fails lint is
refused (exit 9) before a proposal exists. That check is point in time: the
wiki can change before the proposal is promoted, and `promote` lints again
under its lock. The staging directory is removed after success and after
every failure. A process killed between the two steps can leave one behind
in the system temp directory, named with the prefix
`harness_guidance.STAGING_PREFIX` (`wiki-studio-guidance-`); nothing reads
it again, and it is safe to delete.

## Versions and rollback

There is no rollback verb. A rollback is an ordinary update, proposed from a
directory and promoted, that puts the earlier bytes back.

**What each promotion records.** Every `promote` of a guidance proposal
leaves three records:

- a receipt, `receipt.json`, with a `pre_sha256` and a `post_sha256` for
  every path it wrote (`planned_writes`);
- the captured proposal with that receipt under
  `<proposals>/.applied/<name>/`, where `<proposals>` is the proposals
  directory (`doc_internal/proposals` by default) and `<name>` the
  proposal's name; the page's bytes are at
  `.applied/<name>/preview/workflows/<slug>.md`;
- `.audit/proposals/<name>/` inside the wiki: the plan and a readable
  `proposal.md`, tracked in git with the wiki. The proposals directory
  usually is not (the original layout keeps `doc_internal/` out of git), so
  `.applied/` exists only in the checkout that promoted.

**The procedure.**

1. Find the earlier bytes. Take `.applied/<name>/preview/workflows/<slug>.md`
   of the promotion you go back to, compute its sha256 and check that it
   equals the `post_sha256` of the page's entry in that folder's
   `receipt.json`:

   ```python
   import hashlib
   import json
   import pathlib

   applied = pathlib.Path("<proposals>/.applied/<name>")
   page = "workflows/<slug>.md"
   earlier = (applied / "preview" / page).read_bytes()
   receipt = json.loads((applied / "receipt.json").read_text(encoding="utf-8"))
   (entry,) = [write for write in receipt["planned_writes"] if write["path"] == page]
   assert hashlib.sha256(earlier).hexdigest() == entry["post_sha256"], "not the bytes that promotion wrote"
   ```

   Or take the page from the wiki's git history at the commit that published
   that version. Never copy it out of `proposal.md`, which shows the content
   inside a fenced block, not the page's bytes.
2. Read the live page's sha256:

   ```sh
   wiki-studio read workflows/<slug>.md --json
   ```

3. Make a draft directory outside the wiki, `<draft>`, holding the earlier
   bytes at `<draft>/workflows/<slug>.md` and a `<draft>/.base.json` that
   maps the page path to the live sha256 from step 2:

   ```json
   {"workflows/<slug>.md": "<sha256 from step 2>"}
   ```

4. Propose, review the diff as above, publish, and on a governed wiki
   approve:

   ```sh
   wiki-studio propose --from <draft>
   wiki-studio promote <proposal>
   wiki-studio approve workflows/<slug>.md
   ```

   `propose --from` prints the new proposal's directory first. `promote`
   applies the update only while the live page still has the sha256 of
   `.base.json`; if the page changed since step 2, it refuses (exit 9) and
   you start again from step 2. Its receipt's `post_sha256` for the page is
   the sha256 of step 1.

**The first version** has no earlier bytes. It is rolled back by the same
procedure with the live page's bytes and `status: deprecated` in place of
`status: stable`; the page is not deleted. A later record for that slug is
then refused (exit 4, [Existing pages](#existing-pages) (d)) until a human
brings the page back with an ordinary update.

**Stop sending the rolled-back record.** The path does not remember a
rollback. Sending the newer record again proposes it again, because the
live page no longer has its bytes; a host that rolls back an edit stops
resubmitting that record.
