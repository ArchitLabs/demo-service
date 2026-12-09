# The notify package uses the invoices package: put it on the import path for the tests.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "invoices"))
