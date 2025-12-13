from typing import List, Dict


def suggest_docs_for_changes(changed_files: List[str]) -> Dict[str, List[str]]:
    """
    Very simple heuristic:
    - For each src file, suggest docs under docs/ with similar base name.
    """
    docs_by_source: Dict[str, List[str]] = {}
    for path in changed_files:
        if path.startswith("src/"):
            base = path.split("/")[-1].split(".")[0]
            docs_by_source[path] = [f"docs/{base}.md"]
    return docs_by_source
