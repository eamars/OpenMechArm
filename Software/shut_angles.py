"""How far each tool's lock ring turns from open until it is shut. That is a torque and not a place: each tool has an angle of its own, which it comes back to within about a degree. The arm needs it to bring
the tool back into its holder with the lever ends of the shut ring between the studs.

    shuts = ShutAngles(file)            kept in this file, on the arm's computer. Without one it is forgotten when the program ends
    shuts.learns("hotend", 20.4)        each time the arm has shut it there
    shuts.of("hotend")                  degrees, or None: the arm has never taken this tool by itself
"""

from __future__ import annotations

import kept


class ShutAngles:
    def __init__(self, file=None):
        self.file, self._kept = file, kept.read(file, {}) if file else {}

    def learns(self, tool, degrees):
        self._kept[tool] = round(float(degrees), 2)
        if self.file:
            kept.write(self.file, self._kept)

    def of(self, tool):
        return self._kept.get(tool)
