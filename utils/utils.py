import logging
import time
from pathlib import Path
from rich.logging import RichHandler


def configure_logging(log_name: str) -> None:

    LOG_DIR = Path("logs")
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            RichHandler(),
            logging.FileHandler(
                f"{LOG_DIR}/{log_name}.log",
                encoding="utf-8",
            ),
            logging.StreamHandler(),
        ],
        force=True,
    )


def delay_execution(
    delay: float,
) -> None:
    logger = logging.getLogger(__name__)

    for i in range(round(delay), 0, -1):
        logger.info(f"Waiting to scroll in: {i}")
        time.sleep(1)
