# Next-Gen Docforce (Living Docs)

> 10th Grade Explanation
Instruction manuals for software usually get old fast because the software changes every day.
This AI watches the changes and instantly rewrites the manual so it is never out of date.

## What This Is

A small PoC that:

- Looks at `git diff` between two revisions in a repo.
- Summarizes code changes.
- Suggests which doc files (Markdown) might need updates.

It does not automatically push commits; it just prints suggestions.

## IP-Safety Boundaries

- No complex internal data model or document graph.
- Works on plain Markdown docs.
- Suitable as a basic public example.

## Files

- `src/change_detector.py` -- wraps `git diff`.
- `src/doc_suggester.py` -- maps changes to docs.
- `src/main.py` -- CLI entry.

## Example

```bash
python src/main.py --repo-path demo_repo --since HEAD~1
```
