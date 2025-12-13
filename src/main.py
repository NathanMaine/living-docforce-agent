import argparse
from .change_detector import list_changed_files
from .doc_suggester import suggest_docs_for_changes


def main():
    parser = argparse.ArgumentParser(description="Living Docs PoC")
    parser.add_argument("--repo-path", required=True)
    parser.add_argument("--since", default="HEAD~1")
    args = parser.parse_args()

    changed = list_changed_files(args.repo_path, args.since)
    suggestions = suggest_docs_for_changes(changed)

    print("Changed files:")
    for f in changed:
        print(f" - {f}")

    print("\nSuggested docs to review:")
    for src, docs in suggestions.items():
        print(f"Source: {src}")
        for d in docs:
            print(f"  -> {d}")


if __name__ == "__main__":
    main()
