# theoria — Harmony I (after Schoenberg's *Harmonielehre*)

Course content for **Harmony I**, a course of the
[theoria](https://github.com/vibetuned/theoria) music-theory learning platform.
This repository is consumed as a git submodule at `courses/harmony-1/` in the main
`theoria` engine repo.

Curriculum modernized after Schoenberg's *Harmonielehre*, 3rd ed.
(Universal-Edition, 1922; public domain).
Scan: <https://archive.org/details/harmonielehre00asch>

## Layout

- `course.yaml` — course manifest (module plan, book mapping)
- `modules/NN-slug/` — one directory per module:
  - `module.yaml` — title, book pages, lessons, exercise configs
  - `content/<lang>/` — lesson prose and narration (i18n by directory)
  - `scenes.py` — Manim scenes

The engine, exercise generators, and tests live in the main `theoria` repo; this
repository holds only course sources. Build outputs (`build/`) are produced there
and are never committed here.
