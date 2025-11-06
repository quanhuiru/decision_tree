import logging

# Set up logging configuration for the entire project
def setup_logging():
    logging.basicConfig(
        level=logging.DEBUG,  # Global log level, can be changed to INFO, WARNING, etc.
        format='%(asctime)s - %(levelname)s - %(message)s',  # Log format
    )