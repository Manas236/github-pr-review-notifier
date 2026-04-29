import logging

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Output to console
        # For file logging, you can uncomment the following line and specify a filename
        # logging.FileHandler("pr_review_notifier.log")
    ]
)

def log_info(message: str):
    """Logs an informational message."""
    logging.info(message)

def log_warning(message: str):
    """Logs a warning message."""
    logging.warning(message)

def log_error(message: str):
    """Logs an error message."""
    logging.error(message)

def log_debug(message: str):
    """Logs a debug message (only visible if level is set to DEBUG)."""
    logging.debug(message)

# Example usage (can be removed or commented out in production)
if __name__ == "__main__":
    log_info("This is an informational message.")
    log_warning("This is a warning message.")
    log_error("This is an error message.")
    log_debug("This is a debug message (if logging level is DEBUG).")