"""python -m realruns estimate | dry | run | report"""

import logging
import sys

from .driver import main
from .run import SPEC

# The app logs every job, and the run prints its own progress. Here, not in a module the tests import.
logging.disable(logging.WARNING)
sys.exit(main(SPEC))
