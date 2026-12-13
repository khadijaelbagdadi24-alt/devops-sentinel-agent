from fastmcp import FastMCP
from github import Github
import os
from dotenv import load_dotenv

load_dotenv("../.env")
mcp = FastMCP("DevOps-Incident-MCP")
gh = Github(os.getenv("GITHUB_TOKEN"))

@mcp.tool()
def get_recent_logs(lines: int = 25) -> str:
    """Qra akhir logs mn target-app bach t-chouf l-errors."""
    try:
        with open("../target-app/app.log", "r") as f:
            all_lines = f.readlines()
            return "".join(all_lines[-lines:])
    except Exception as e:
        return f"Error reading logs: {str(e)}"

@mcp.tool()
def read_github_file(repo_name: str, file_path: str) -> str:
    """Qra fichier mn GitHub repo (matalan: 'username/repo')."""
    try:
        repo = gh.get_repo(repo_name)
        return repo.get_contents(file_path).decoded_content.decode("utf-8")
    except Exception as e:
        return f"Error reading GitHub file: {str(e)}"

@mcp.tool()
def create_fix_pr(repo_name: str, file_path: str, new_code: str, pr_title: str, pr_body: str) -> str:
    """Creer branch jdida u ftah Pull Request f GitHub b l-code l-msallah."""
    try:
        repo = gh.get_repo(repo_name)
        base = repo.default_branch
        branch_name = "ai-auto-fix"
        sb = repo.get_branch(base)
        try:
            repo.create_git_ref(ref=f"refs/heads/{branch_name}", sha=sb.commit.sha)
        except Exception:
            pass
        contents = repo.get_contents(file_path, ref=base)
        repo.update_file(file_path, pr_title, new_code, contents.sha, branch=branch_name)
        pr = repo.create_pull(title=pr_title, body=pr_body, head=branch_name, base=base)
        return f"PR Created: {pr.html_url}"
    except Exception as e:
        return f"Error creating PR: {str(e)}"

if __name__ == "__main__":
    mcp.run()