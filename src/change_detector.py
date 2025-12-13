from typing import List
from git import Repo


def list_changed_files(repo_path: str, since_ref: str) -> List[str]:
    repo = Repo(repo_path)
    diff = repo.git.diff(f"{since_ref}..HEAD", name_only=True)
    return [line.strip() for line in diff.splitlines() if line.strip()]
