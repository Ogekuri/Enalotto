## @file __main__.py
# @brief Execute enalotto CLI when module is invoked with
#        `python -m`.
# @details Imports the canonical `main` dispatcher and forwards process
#          exit status to the interpreter.
import sys

from enalotto.core import main

## @brief Trigger CLI dispatcher for module-execution entrypoint.
# @details Invokes `main()` and propagates returned exit code via
#          `sys.exit(...)`.
if __name__ == "__main__":
    sys.exit(main())
