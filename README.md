# GitHub PR Review Notifier

This project will act as a simple API wrapper for GitHub's Pull Request API. Its primary function is to monitor a specified GitHub repository for new Pull Requests (PRs) that require review.  When a new PR is opened, or when a review is requested on an existing PR, the script will send a notification. For simplicity, notifications can be handled via a flat file log or by printing to the console. The user will configure the repository to monitor and potentially a webhook URL (though initially, just console output is sufficient). This provides a lightweight way for developers to stay on top of urgent code reviews without constant manual checking.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Modules](#modules)
- [Future Work](#future-work)
- [License](#license)

## Installation

```bash
git clone <repo-url>
cd github-pr-review-notifier
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Run the main entry point to start GitHub PR Review Notifier.

## Project Structure

```
├── main.py
├── github_api.py
├── notifier.py
├── config.py
├── models.py
├── github_events.py
├── logger.py
├── notification_handlers.py
├── cli_parser.py
├── requirements.txt
└── README.md
```

## Modules

- **entrypoint**: Core module for entrypoint functionality.
- **api**: Core module for api functionality.
- **core**: Core module for core functionality.
- **utils**: Core module for utils functionality.

## Future Work

- [ ] Add comprehensive test suite
- [ ] Implement CI/CD pipeline
- [ ] Add Docker support
- [ ] Improve error handling and edge cases
- [ ] Add configuration documentation
- [ ] Performance optimization

## License

This project is licensed under the MIT License.
