import os

# --- Configuration ---

# GitHub repository to monitor in the format "owner/repo"
# Example: "octocat/Spoon-Knife"
GITHUB_REPO = os.environ.get("GITHUB_REPO", "your_github_username/your_repository_name")

# GitHub Personal Access Token (PAT) for authentication.
# It's highly recommended to store this as an environment variable for security.
# Ensure the PAT has at least "repo" scope.
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "YOUR_GITHUB_PAT")

# Optional: Webhook URL for sending notifications.
# If not set, notifications will be printed to the console or logged to a file.
# WEBHOOK_URL = os.environ.get("WEBHOOK_URL", None)

# Path to the log file for storing notifications.
# If WEBHOOK_URL is not set, this will be used to log events.
LOG_FILE_PATH = os.environ.get("LOG_FILE_PATH", "pr_notifier.log")

# --- Constants ---
GITHUB_API_URL = "https://api.github.com"
PR_EVENTS_ENDPOINT = "/repos/{repo}/pulls"
AUTH_HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json",
}

# --- Helper Functions ---

def is_valid_repo_format(repo_string: str) -> bool:
    """Checks if the repository string is in the format 'owner/repo'."""
    return isinstance(repo_string, str) and "/" in repo_string and len(repo_string.split("/")) == 2

def is_valid_token(token: str) -> bool:
    """Basic check for a valid GitHub token format (non-empty)."""
    return isinstance(token, str) and len(token) > 10 # Typical PAT length

def get_repo_owner_and_name(repo_string: str) -> tuple[str, str]:
    """Splits a 'owner/repo' string into owner and name."""
    if not is_valid_repo_format(repo_string):
        raise ValueError("Invalid GitHub repository format. Expected 'owner/repo'.")
    owner, repo = repo_string.split("/")
    return owner, repo

def get_pr_api_url(owner: str, repo: str) -> str:
    """Constructs the GitHub API URL for pull requests."""
    return f"{GITHUB_API_URL}{PR_EVENTS_ENDPOINT.format(repo=f'{owner}/{repo}')}"

# --- Validation ---

def validate_configuration():
    """Validates the essential configuration settings."""
    if not GITHUB_REPO or GITHUB_REPO == "your_github_username/your_repository_name":
        raise ValueError("GITHUB_REPO is not configured. Please set it to 'owner/repo'.")
    if not is_valid_repo_format(GITHUB_REPO):
        raise ValueError(f"Invalid GITHUB_REPO format: {GITHUB_REPO}. Expected 'owner/repo'.")

    if not GITHUB_TOKEN or GITHUB_TOKEN == "YOUR_GITHUB_PAT":
        raise ValueError("GITHUB_TOKEN is not configured. Please set your GitHub Personal Access Token.")
    if not is_valid_token(GITHUB_TOKEN):
        print("Warning: GITHUB_TOKEN seems unusually short. Ensure it's a valid GitHub Personal Access Token.")

    if not os.path.exists(os.path.dirname(LOG_FILE_PATH)) and os.path.dirname(LOG_FILE_PATH):
        try:
            os.makedirs(os.path.dirname(LOG_FILE_PATH))
            print(f"Created log directory: {os.path.dirname(LOG_FILE_PATH)}")
        except OSError as e:
            print(f"Error creating log directory {os.path.dirname(LOG_FILE_PATH)}: {e}")

    # Optional webhook validation if needed, e.g., checking URL format.
    # if WEBHOOK_URL and not WEBHOOK_URL.startswith("http"):
    #     raise ValueError(f"Invalid WEBHOOK_URL format: {WEBHOOK_URL}. Must start with http/https.")

# --- Initialization ---

# Validate configuration on module import
try:
    validate_configuration()
except ValueError as e:
    print(f"Configuration Error: {e}")
    # In a production system, you might want to exit or handle this more gracefully.
    # For this example, we'll allow it to proceed but warn the user.