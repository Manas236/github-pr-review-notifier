import json
import logging
import os

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def log_notification(message: str, log_file: str = "notifications.log"):
    """
    Logs a notification message to a specified file.

    Args:
        message (str): The notification message to log.
        log_file (str): The path to the log file. Defaults to "notifications.log".
    """
    try:
        with open(log_file, "a") as f:
            f.write(f"{message}\n")
        logging.info(f"Logged notification to {log_file}: {message}")
    except IOError as e:
        logging.error(f"Error writing to log file {log_file}: {e}")

def console_notification(message: str):
    """
    Prints a notification message to the console.

    Args:
        message (str): The notification message to print.
    """
    print(f"NOTIFICATION: {message}")
    logging.info(f"Displayed notification to console: {message}")

def handle_pr_opened_notification(pr_data: dict, config: dict):
    """
    Handles the notification for a new PR being opened.

    Args:
        pr_data (dict): The JSON data of the pull request.
        config (dict): The application configuration dictionary.
                       Expected to contain 'notification_method' and 'log_file'.
    """
    repo_name = f"{pr_data['repository']['owner']['login']}/{pr_data['repository']['name']}"
    pr_title = pr_data['pull_request']['title']
    pr_url = pr_data['pull_request']['html_url']
    pr_number = pr_data['pull_request']['number']
    sender_login = pr_data['sender']['login']

    message = (
        f"New PR opened in {repo_name} by {sender_login}: "
        f"#{pr_number} - {pr_title} ({pr_url})"
    )

    notification_method = config.get("notification_method", "console")
    if notification_method == "log":
        log_file = config.get("log_file", "notifications.log")
        log_notification(message, log_file)
    else:  # Default to console
        console_notification(message)

def handle_review_requested_notification(pr_data: dict, config: dict):
    """
    Handles the notification for a review being requested on a PR.

    Args:
        pr_data (dict): The JSON data of the pull request event.
                        This payload typically includes the PR and the requested reviewer(s).
        config (dict): The application configuration dictionary.
                       Expected to contain 'notification_method' and 'log_file'.
    """
    repo_name = f"{pr_data['repository']['owner']['login']}/{pr_data['repository']['name']}"
    pr_title = pr_data['pull_request']['title']
    pr_url = pr_data['pull_request']['html_url']
    pr_number = pr_data['pull_request']['number']
    requested_reviewer_logins = [
        user['login'] for user in pr_data['pull_request']['requested_reviewers']
    ]
    sender_login = pr_data['sender']['login']

    if not requested_reviewer_logins:
        # Sometimes the payload might not explicitly list requested_reviewers if the event
        # is triggered by a different action that results in a review request.
        # This handler primarily targets the 'review_requested' webhook event.
        logging.warning("No explicit review_requested field found in payload for PR event.")
        return

    message = (
        f"Review requested for PR in {repo_name} by {sender_login}: "
        f"#{pr_number} - {pr_title} ({pr_url}). "
        f"Requested: {', '.join(requested_reviewer_logins)}"
    )

    notification_method = config.get("notification_method", "console")
    if notification_method == "log":
        log_file = config.get("log_file", "notifications.log")
        log_notification(message, log_file)
    else:  # Default to console
        console_notification(message)

def handle_pull_request_review_comment_notification(pr_data: dict, config: dict):
    """
    Handles the notification for a new review comment on a PR.

    Args:
        pr_data (dict): The JSON data of the pull request event, including the comment.
        config (dict): The application configuration dictionary.
                       Expected to contain 'notification_method' and 'log_file'.
    """
    repo_name = f"{pr_data['repository']['owner']['login']}/{pr_data['repository']['name']}"
    pr_title = pr_data['pull_request']['title']
    pr_url = pr_data['pull_request']['html_url']
    pr_number = pr_data['pull_request']['number']
    comment_body = pr_data['comment']['body']
    comment_author_login = pr_data['comment']['user']['login']

    message = (
        f"New review comment on PR in {repo_name}: "
        f"#{pr_number} - {pr_title} ({pr_url}). "
        f"Comment by {comment_author_login}: '{comment_body[:50]}...'"
    )

    notification_method = config.get("notification_method", "console")
    if notification_method == "log":
        log_file = config.get("log_file", "notifications.log")
        log_notification(message, log_file)
    else:  # Default to console
        console_notification(message)

def handle_pull_request_review_notification(pr_data: dict, config: dict):
    """
    Handles notifications for various review states (submitted, dismissed, etc.).

    Args:
        pr_data (dict): The JSON data of the pull request event, including the review.
        config (dict): The application configuration dictionary.
                       Expected to contain 'notification_method' and 'log_file'.
    """
    repo_name = f"{pr_data['repository']['owner']['login']}/{pr_data['repository']['name']}"
    pr_title = pr_data['pull_request']['title']
    pr_url = pr_data['pull_request']['html_url']
    pr_number = pr_data['pull_request']['number']
    review_state = pr_data['review']['state']
    review_author_login = pr_data['review']['user']['login']

    message = (
        f"Review '{review_state}' submitted for PR in {repo_name}: "
        f"#{pr_number} - {pr_title} ({pr_url}). "
        f"By {review_author_login}."
    )

    notification_method = config.get("notification_method", "console")
    if notification_method == "log":
        log_file = config.get("log_file", "notifications.log")
        log_notification(message, log_file)
    else:  # Default to console
        console_notification(message)

# Example of how these handlers might be called (for testing/demonstration)
if __name__ == "__main__":
    # Mock configuration
    mock_config_log = {
        "notification_method": "log",
        "log_file": "test_notifications.log"
    }
    mock_config_console = {
        "notification_method": "console"
    }

    # Mock GitHub event payloads
    mock_pr_opened_payload = {
        "action": "opened",
        "repository": {
            "owner": {"login": "testuser"},
            "name": "test-repo"
        },
        "pull_request": {
            "number": 123,
            "title": "Add new feature",
            "html_url": "https://github.com/testuser/test-repo/pull/123"
        },
        "sender": {"login": "initiator"}
    }

    mock_review_requested_payload = {
        "action": "review_requested",
        "repository": {
            "owner": {"login": "testuser"},
            "name": "test-repo"
        },
        "pull_request": {
            "number": 124,
            "title": "Fix bug",
            "html_url": "https://github.com/testuser/test-repo/pull/124",
            "requested_reviewers": [{"login": "reviewer1"}, {"login": "reviewer2"}]
        },
        "sender": {"login": "initiator"}
    }

    mock_review_comment_payload = {
        "action": "created",
        "repository": {
            "owner": {"login": "testuser"},
            "name": "test-repo"
        },
        "pull_request": {
            "number": 125,
            "title": "Refactor code",
            "html_url": "https://github.com/testuser/test-repo/pull/125"
        },
        "comment": {
            "body": "This code could be more efficient. Consider using a dictionary lookup.",
            "user": {"login": "commenter"}
        },
        "sender": {"login": "commenter"} # sender of the webhook event, might be the same as commenter
    }

    mock_review_submitted_payload = {
        "action": "submitted",
        "repository": {
            "owner": {"login": "testuser"},
            "name": "test-repo"
        },
        "pull_request": {
            "number": 126,
            "title": "Update documentation",
            "html_url": "https://github.com/testuser/test-repo/pull/126"
        },
        "review": {
            "state": "approved",
            "user": {"login": "reviewer3"}
        },
        "sender": {"login": "reviewer3"}
    }

    print("\n--- Testing PR Opened (Log) ---")
    handle_pr_opened_notification(mock_pr_opened_payload, mock_config_log)
    print("\n--- Testing PR Opened (Console) ---")
    handle_pr_opened_notification(mock_pr_opened_payload, mock_config_console)

    print("\n--- Testing Review Requested (Log) ---")
    handle_review_requested_notification(mock_review_requested_payload, mock_config_log)
    print("\n--- Testing Review Requested (Console) ---")
    handle_review_requested_notification(mock_review_requested_payload, mock_config_console)

    print("\n--- Testing Review Comment (Log) ---")
    handle_pull_request_review_comment_notification(mock_review_comment_payload, mock_config_log)
    print("\n--- Testing Review Comment (Console) ---")
    handle_pull_request_review_comment_notification(mock_review_comment_payload, mock_config_console)

    print("\n--- Testing Review Submitted (Log) ---")
    handle_pull_request_review_notification(mock_review_submitted_payload, mock_config_log)
    print("\n--- Testing Review Submitted (Console) ---")
    handle_pull_request_review_notification(mock_review_submitted_payload, mock_config_console)

    # Clean up test log file
    if os.path.exists("test_notifications.log"):
        os.remove("test_notifications.log")