import subprocess

def get_commits_for_file(repo_path, file_path):
    cmd = ["git", "log", "--follow", "--date=short",
           "--format=%H|%an|%ad|%s", "--", file_path]
    result = subprocess.run(cmd, cwd=repo_path,
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    commits = []
    for line in result.stdout.splitlines():
        if (line == ""):
            continue
        hash, author, date, subject = line.split("|", 3)
        commits.append({"hash": hash, "author": author, "date": date, "subject": subject})
    return commits

if __name__ == "__main__":
    commits = get_commits_for_file("data/requests", "src/requests/sessions.py")
    print(len(commits))
    print(commits[:5])