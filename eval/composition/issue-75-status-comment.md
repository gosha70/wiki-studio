<!-- Comment body for gosha70/wiki-studio#75 (wiki-studio-memkernel-gate-150
FR-007, FR-008). Not posted by the build: the owner posts it after the build
PR merges. Replace {build_pr} with that PR's URL. Issue 75 stays open. -->

## Status, 2026-12-02

1. **memkernel's design is approved.** memkernel's spec
   [`memkernel-0-16-lifecycle-corrections`](https://github.com/gosha70/memkernel/blob/db17c5e6b22570249fd870ca293ade2d52cc7b23/specs/memkernel-0-16-lifecycle-corrections/spec.md)
   was approved on 2026-11-19. It adopts
   gosha70/memkernel#90's design with 12 chains (D7); a `claude_md` arm
   beside `memkernel`, `memkernel_governed`, `fs_grep` and `bare`, unless
   the budget rules it out (D2); both correction kinds, replacement and
   withdrawal (D4); and the scripted curator with a preregistered policy as
   the primary composition arm (D3). Its build (the `lc-correct` task set
   and the governed-composition arm) merged as gosha70/memkernel#166 on
   2026-11-26. No calibration or measured run has happened; the remaining
   steps are tracked in gosha70/memkernel#168 (see the last section).
2. **Dependency 6 is met.** "memkernel 0.7 for withdrawal": memkernel 0.7.0
   was released on 2026-11-04 with withdrawal in the governed import.
3. **The correction loop has a recorded run.** It is committed at
   [`examples/correction-loop/runs/2026-11-04-wiki-studio-0.8.1-memkernel-0.6.0/`](https://github.com/gosha70/wiki-studio/tree/main/examples/correction-loop/runs/2026-11-04-wiki-studio-0.8.1-memkernel-0.6.0)
   (commit `edc3036`; the story is in
   [`docs/demo-correction-loop.md`](https://github.com/gosha70/wiki-studio/blob/main/docs/demo-correction-loop.md)).
   The design permalink in this issue's body (`b99484a`) predates that
   commit.
4. **A request to memkernel: pin the governed arm's wiki-studio exactly.**
   The preregistration should pin an exact wiki-studio version, with the
   wheel's sha256, for the governed arm, as the 0.4.1 arm pinned its files.
   `memkernel[wiki]` accepts `wiki-studio>=0.7.0,<1`, so without a pin the
   arm would run whatever version resolves that day. memkernel's spec
   amendment for gosha70/memkernel#167 already pins wiki-studio 0.10.0 by
   wheel sha256 for the governed arms (FR-004); the request is that the
   preregistration keep that pin.
5. **The gate is now tested against current memkernel.** Since {build_pr},
   wiki-studio's `memkernel-compat` and `memkernel-loop` CI jobs run against
   memkernel 0.6.0 and 0.9.0 (the newest release), each pinned exactly. The
   loop job includes a withdrawal case on 0.9.0: an approved page
   deprecated through the gate withdraws its memory on the next governed
   import, recall no longer returns it, and its record stays readable. The
   composition quickstart (`docs/quickstart-memkernel.md` and its job) stays
   on memkernel 0.6.0 until wiki-studio 0.11.0 is on PyPI, because its
   install line pins 0.11.0; the page and the job then move to 0.9.0
   together.

### What green wiki-studio CI does not show

The jobs above test wiki-studio's main branch, built as a wheel, against
those memkernel releases. They do not test the pair the measurement pins,
wiki-studio 0.10.0 by wheel sha256 with the memkernel version the
measurement runs. That pair is exercised in memkernel's measurement image:
step 0 of gosha70/memkernel#168 was completed by gosha70/memkernel#177
(merged as `db17c5e` on 2026-12-02), which installs the 0.10.0 wheel by its
sha256 as the library and as the curator CLI, and the image's demo ran the
governed arms with no failures. The measurement is still not ready. These
gates in gosha70/memkernel#168 remain open:

- step 2, one real session confirming the agent loads `CLAUDE.md`;
- steps 4 and 5, the calibration's preregistration and budget, then the
  calibration;
- step 6, the report's primary endpoint for the lc-correct arms;
- steps 7 and 8, the measured run's preregistration and budget, then the
  run and its report.

Whether the measurement is ready is decided there, not by wiki-studio's CI.
