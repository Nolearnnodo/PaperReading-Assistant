"""Deep-reading CLI. Reuse the quick reader's publication and rollback code."""
import subprocess
import sys
from quick_report import main

if __name__ == "__main__":
    try:
        main(deep=True)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
