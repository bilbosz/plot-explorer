import logging
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CMD = [sys.executable, "-m", "bokeh", "serve", str(HERE / "divisor_lattice.py"), "--show"]
BACKOFF_SECONDS = 2


def run():
    while True:
        proc = subprocess.run(CMD)
        if proc.returncode == 0:
            return
        logging.error(
            "bokeh serve exited with %d; restarting in %ds",
            proc.returncode,
            BACKOFF_SECONDS,
        )
        time.sleep(BACKOFF_SECONDS)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        run()
    except KeyboardInterrupt:
        pass
