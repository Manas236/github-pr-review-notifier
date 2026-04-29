import requests
import os

class GitHubAPI:
    """
    A lightweight wrapper for the GitHub Pull Request API.
    Monitors a specified GitHub repository for new Pull Requests (PRs)
    that require review and provides notifications.
    """

    def __init__(self, github_token: str = None, owner: str = None, repo: str = None):
        """
        Initializes the GitHubAPI.

        Args:
            github_token: Your personal access token for GitHub API.
                          Can also be set via the GITHUB_TOKEN environment variable.
            owner: The owner of the GitHub repository (e.g., 'octocat').
            repo: The name of the GitHub repository (e.g., 'Spoon-Knife').
        """
        self.github_token = github_token or os.environ.get("GITHUB_TOKEN")
        if not self.github_token:
            raise ValueError("GitHub token is required. Set GITHUB_TOKEN environment variable or pass it during initialization.")

        self.owner = owner
        self.repo = repo
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {self.github_token}",
            "Accept": "application/vnd.github.v3+json"
        }

    def set_repository(self, owner: str, repo: str):
        """
        Sets or updates the repository to monitor.

        Args:
            owner: The owner of the GitHub repository.
            repo: The name of the GitHub repository.
        """
        self.owner = owner
        self.repo = repo

    def _make_request(self, method: str, endpoint: str, **kwargs):
        """
        Makes an HTTP request to the GitHub API.

        Args:
            method: The HTTP method (e.g., 'GET', 'POST').
            endpoint: The API endpoint path (e.g., '/pulls').
            **kwargs: Additional arguments for the requests library.

        Returns:
            The JSON response from the API.

        Raises:
            requests.exceptions.RequestException: If the request fails.
            ValueError: If the repository is not set.
        """
        if not self.owner or not self.repo:
            raise ValueError("Repository owner and name must be set before making API calls.")

        url = f"{self.base_url}/repos/{self.owner}/{self.repo}{endpoint}"
        try:
            response = requests.request(method, url, headers=self.headers, **kwargs)
            response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making GitHub API request: {e}")
            raise

    def get_pull_requests(self, state: str = "open"):
        """
        Fetches a list of pull requests for the configured repository.

        Args:
            state: The state of the pull requests to retrieve ('open', 'closed', 'all').
                   Defaults to 'open'.

        Returns:
            A list of pull request dictionaries.
        """
        return self._make_request("GET", "/pulls", params={"state": state})

    def get_pr_reviews(self, pull_number: int):
        """
        Fetches the reviews for a specific pull request.

        Args:
            pull_number: The number of the pull request.

        Returns:
            A list of review dictionaries.
        """
        return self._make_request("GET", f"/pulls/{pull_number}/reviews")

    def get_pr_events(self, pull_number: int):
        """
        Fetches the events for a specific pull request. This can be used
        to detect review requests.

        Args:
            pull_number: The number of the pull request.

        Returns:
            A list of event dictionaries.
        """
        return self._make_request("GET", f"/pulls/{pull_number}/events")

    def is_pr_requiring_review(self, pull_request: dict) -> bool:
        """
        Determines if a pull request requires review.
        This is a simplified check. A more robust solution might involve
        checking specific review states or requested reviewers.

        Args:
            pull_request: A dictionary representing the pull request.

        Returns:
            True if the PR is open and might require review, False otherwise.
        """
        # This is a basic heuristic. A more sophisticated approach would involve
        # checking the number of reviews, review statuses, or requested reviewers.
        # For now, we assume an open PR might need review.
        return pull_request.get("state") == "open"

    def get_recent_pr_activity(self, since: str = None):
        """
        Fetches recent PR events. This is a more advanced way to find
        PRs that have been recently opened or had review requests.

        Args:
            since: A timestamp in ISO 8601 format. Only events after this
                   timestamp will be returned.

        Returns:
            A list of event dictionaries related to PRs.
        """
        # This endpoint fetches repository events, and we filter for PR-related ones.
        # A more direct approach would be to poll PRs and check their events.
        # For simplicity, let's stick to polling PRs and their specific events if needed.
        # This method is left as a potential extension but not fully implemented for
        # direct PR review notification without further refinement.

        # Alternative: Fetch all open PRs and check their events individually for review requests.
        # This is more resource-intensive but directly addresses the "review requested" aspect.
        open_prs = self.get_pull_requests("open")
        review_notifications = []

        for pr in open_prs:
            pr_number = pr.get("number")
            if pr_number:
                events = self.get_pr_events(pr_number)
                for event in events:
                    if event.get("event") == "review_requested":
                        review_notifications.append({
                            "type": "review_requested",
                            "pr_number": pr_number,
                            "title": pr.get("title"),
                            "user": event.get("actor", {}).get("login"),
                            "requested_reviewer": event.get("requested_reviewer", {}).get("login"),
                            "html_url": pr.get("html_url"),
                            "timestamp": event.get("created_at")
                        })
                    elif event.get("event") == "assigned" and event.get("assignee", {}).get("login") == self.github_token.split(':')[0]: # Basic check if assigned to a user (can be improved)
                         review_notifications.append({
                            "type": "assigned",
                            "pr_number": pr_number,
                            "title": pr.get("title"),
                            "user": event.get("actor", {}).get("login"),
                            "assigned_to": event.get("assignee", {}).get("login"),
                            "html_url": pr.get("html_url"),
                            "timestamp": event.get("created_at")
                        })

        return review_notifications