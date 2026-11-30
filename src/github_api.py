import os
import requests
import re
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("GITHUB_TOKEN")

def get_pulls_for_commit(owner, repo, sha):
    url = f"https://api.github.com/repos/{owner}/{repo}/commits/{sha}/pulls"
    headers = {"Accept": "application/vnd.github+json",
               "Authorization": f"Bearer {TOKEN}"}
    response = requests.get(url, headers=headers, timeout=30)
    if response.status_code != 200:
        raise RuntimeError(f"Request failed with status code {response.status_code}: {response.text}")
    data = response.json()
    pulls = []
    for pull in data:
        pulls.append({
            "number": pull["number"],
            "title": pull["title"],
            "body": pull["body"] or "",
            "html_url": pull["html_url"],
            "merged_at": pull["merged_at"]
        })
    return pulls

def extract_numbers(subject):
    numbers = re.findall(r"#(\d+)", subject)
    return [int(num) for num in numbers]

def get_item(owner, repo, number):
    url = f"https://api.github.com/repos/{owner}/{repo}/issues/{number}"
    headers = {"Accept": "application/vnd.github+json",
               "Authorization": f"Bearer {TOKEN}"}
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        raise RuntimeError(f"Github API returned {response.status_code} : {response.text}")
    data = response.json()
    return {
        "number": data["number"],
        "title": data["title"],
        "body": data.get("body") or "",
        "html_url": data["html_url"],
        "is_pr": "pull_request" in data,
    }

if __name__ == "__main__":
    from history import get_commits_for_file
    commits = get_commits_for_file("data/requests", "src/requests/sessions.py")
    found = 0
    for c in commits[:20]:
        numbers = extract_numbers(c["subject"])
        items = [get_item("psf", "requests", n) for n in numbers]
        print(c["hash"][:7], numbers, c["subject"])
        for item in items:
            kind = "PR" if item["is_pr"] else "issue"
            print("   ", kind, item["number"], item["title"])
        if items:
            found += 1
    print("commits with at least one item:", found, "of 20")