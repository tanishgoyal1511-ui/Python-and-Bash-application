"""Activity logging (file only, rotating) shared by all modules."""
import logging
import os
from logging.handlers import RotatingFileHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.environ.get("OSIM_LOG_DIR", os.path.join(ROOT, "logs"))
_configured = False


def get_logger(name="osim"):
    global _configured
    logger = logging.getLogger("osim")
    if not _configured:
        logger.setLevel(logging.INFO)
        try:
            os.makedirs(LOG_DIR, exist_ok=True)
            handler = RotatingFileHandler(os.path.join(LOG_DIR, "osim.log"),
                                          maxBytes=500_000, backupCount=3)
            handler.setFormatter(logging.Formatter(
                "%(asctime)s | %(levelname)-7s | %(module)s | %(message)s"))
            logger.addHandler(handler)
        except OSError:  # read-only FS etc.: never crash because of logging
            logger.addHandler(logging.NullHandler())
        logger.propagate = False
        _configured = True
    return logger.getChild(name) if name != "osim" else logger
