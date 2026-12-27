"""Python runs this by itself as it starts, when PYTHONPATH names this folder. arm/workers.py names it for every program that it starts, check.py for every check.

numpy, scipy and mujoco ask Python's `platform` which Windows this is as they are loaded. Since 3.12 it asks Windows' WMI service, in a second thread that takes its orders from the first
one's stack, and the first one waits for no more than a second. On a machine so busy that this takes longer, the second thread finds something else there and ends the program: "access violation",
in a thread that Python does not know (PC/_wmimodule.cpp, 3.12.10; 3.14.0 has the gap still, only narrower). Without that service `platform` finds the same out in the way it did before 3.12.
"""

import os
import platform

if os.environ.get("NOTED"):
    import listening  # noqa: F401  (arm/noted.py wants to know what this program reads and writes)


def _not_asked(*_):
    raise OSError("not asked: arm/start/sitecustomize.py says why")


if hasattr(platform, "_wmi_query"):
    platform._wmi_query = _not_asked
