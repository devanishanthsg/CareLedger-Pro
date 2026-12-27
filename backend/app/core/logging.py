import logging
import time


def request_logger(level: str) -> logging.Logger:
    """Give each app one console handler, independent of root and server handlers."""
    logger = logging.Logger("careledger.requests", level=level)
    logger.propagate = False
    console = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s.%(msecs)03dZ %(levelname)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
    formatter.converter = time.gmtime
    console.setFormatter(formatter)
    logger.addHandler(console)
    return logger
