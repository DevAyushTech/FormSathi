import logging


def configure_logging(level: str) -> None:
    logger = logging.getLogger("formsaathi")
    logger.setLevel(level)
    logger.propagate = False
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        )
        logger.addHandler(handler)
    # Raw access lines include query strings. Keep request data out of logs.
    logging.getLogger("uvicorn.access").disabled = True
