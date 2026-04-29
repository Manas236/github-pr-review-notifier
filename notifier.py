import requests
import json
import time

class GitHubPRNotifier:
    def __init__(self, github_token, owner, repo, last_checked_timestamp=None):
        """
        Initializes the GitHubPRNotifier.

        Args:
            github_token (str): A GitHub Personal Access Token for authentication.
            owner (str): The owner of the GitHub repository.
            repo (str): The name of the GitHub repository.
            last_checked_timestamp (str, optional): The timestamp of the last check
                in ISO 8601 format (e.g., '2023-10-27T10:00:00Z'). Defaults to None,
                which means it will fetch all PRs since the beginning.
        """
        self.github_token = github_token
        self.owner = owner
        self.repo = repo
        self.base_url = f"https://api.github.com/repos/{owner}/{repo}"
        self.last_checked_timestamp = last_checked_timestamp
        self.headers = {
            "Authorization": f"token {self.github_token}",
            "Accept": "application/vnd.github.v3+json"
        }

    def _fetch_pull_requests(self):
        """
        Fetches pull requests from the GitHub API.
        Filters by state 'open' and optionally by creation time.
        """
        url = f"{self.base_url}/pulls"
        params = {
            "state": "open",
            "sort": "created",
            "direction": "desc"
        }
        if self.last_checked_timestamp:
            params["since"] = self.last_checked_timestamp

        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()  # Raise an exception for bad status codes
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching pull requests: {e}")
            return []

    def _get_latest_review_requests(self, pr_number):
        """
        Fetches review requests for a specific pull request.
        """
        url = f"{self.base_url}/pulls/{pr_number}/reviews"
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            reviews = response.json()
            # Filter for reviews that are pending (i.e., review requested)
            return [review for review in reviews if review.get('state') == 'PENDING']
        except requests.exceptions.RequestException as e:
            print(f"Error fetching reviews for PR #{pr_number}: {e}")
            return []

    def check_for_new_notifications(self):
        """
        Checks for new PRs or new review requests on existing PRs.
        """
        new_pull_requests = self._fetch_pull_requests()
        notifications = []

        if not new_pull_requests:
            return notifications

        for pr in new_pull_requests:
            pr_number = pr['number']
            pr_title = pr['title']
            pr_url = pr['html_url']
            pr_created_at = pr['created_at']

            # Check if this PR is new since the last check
            if self.last_checked_timestamp is None or pr_created_at > self.last_checked_timestamp:
                notifications.append({
                    "type": "new_pr",
                    "pr_number": pr_number,
                    "title": pr_title,
                    "url": pr_url,
                    "created_at": pr_created_at
                })

            # Check for new review requests on this PR
            # Note: GitHub API doesn't directly provide "review requested" events in the PR list.
            # We need to fetch reviews for each open PR. This can be inefficient for many open PRs.
            # A more efficient approach would involve webhooks, but for this API wrapper,
            # we'll stick to polling.
            review_requests = self._get_latest_review_requests(pr_number)
            for request in review_requests:
                # This logic assumes that a PENDING review implies a review request.
                # If the review state is PENDING, it means a reviewer was requested.
                notifications.append({
                    "type": "review_requested",
                    "pr_number": pr_number,
                    "title": pr_title,
                    "url": pr_url,
                    "reviewer": request.get('user', {}).get('login', 'Unknown'),
                    "requested_at": request.get('submitted_at', pr_created_at) # Fallback to PR creation if no submission time
                })

        # Update the last checked timestamp to the latest PR creation time if available
        if new_pull_requests:
            self.last_checked_timestamp = new_pull_requests[0]['created_at']

        return notifications

    def notify(self, notification):
        """
        Handles the notification logic.
        Currently prints to console. Can be extended to log to a file or send webhooks.
        """
        if notification["type"] == "new_pr":
            print(f"[NEW PR] #{notification['pr_number']}: {notification['title']} - {notification['url']}")
        elif notification["type"] == "review_requested":
            print(f"[REVIEW REQUESTED] on PR #{notification['pr_number']} ({notification['title']}) for {notification['reviewer']} - {notification['url']}")

    def run_polling(self, interval_seconds=60):
        """
        Runs the notifier in a continuous polling loop.
        """
        print(f"Starting GitHub PR Notifier for {self.owner}/{self.repo}...")
        while True:
            notifications = self.check_for_new_notifications()
            if notifications:
                print(f"--- Found {len(notifications)} notifications at {time.strftime('%Y-%m-%d %H:%M:%S')} ---")
                for notification in notifications:
                    self.notify(notification)
                print("---------------------------------------------------")
            else:
                print(f"No new notifications found at {time.strftime('%Y-%m-%d %H:%M:%S')}.")

            time.sleep(interval_seconds)

if __name__ == '__main__':
    # --- Configuration ---
    # Replace with your actual GitHub token, repository owner, and repository name
    # It's highly recommended to use environment variables for sensitive information like tokens.
    GITHUB_TOKEN = "YOUR_GITHUB_TOKEN"  # e.g., os.environ.get("GITHUB_TOKEN")
    REPO_OWNER = "octocat"             # e.g., "your_username_or_organization"
    REPO_NAME = "Spoon-Knife"          # e.g., "your_repository_name"
    POLLING_INTERVAL_SECONDS = 30      # How often to check for updates

    if GITHUB_TOKEN == "YOUR_GITHUB_TOKEN":
        print("Please replace 'YOUR_GITHUB_TOKEN' with your actual GitHub Personal Access Token.")
    else:
        notifier = GitHubPRNotifier(github_token=GITHUB_TOKEN, owner=REPO_OWNER, repo=REPO_NAME)
        try:
            notifier.run_polling(interval_seconds=POLLING_INTERVAL_SECONDS)
        except KeyboardInterrupt:
            print("\nGitHub PR Notifier stopped by user.")