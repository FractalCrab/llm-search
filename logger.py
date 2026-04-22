import logging


class ExcludeThirdParty(logging.Filter):
    def filter(self, record):
        return not record.name.startswith(("openai", "httpx", "httpcore"))


def setup_logging():
    """Setup logging configuration."""
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s,%(msecs)03d %(levelname)s [%(module)s] %(message)s",
            "%Y-%m-%d %H:%M:%S",
        )
    )
    handler.addFilter(ExcludeThirdParty())

    logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)



setup_logging()
logger = logging.getLogger(__name__)
