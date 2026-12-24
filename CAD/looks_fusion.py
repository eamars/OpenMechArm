"""What things look like in the Fusion assembly. Apart from the scripts that draw them, so that a new colour does not
make a drawn part out of date (stamp.py)."""

import adsk.core

METAL, SCREW = "raw aluminium", "black screw"       # milled metal is left as machined, 12.9 screws come black
LOOKS = {       # Fusion's own name, and what is changed on it. Its aluminium is so bright that it looks like the white skin
    METAL: ("Aluminum - Satin", {"Color": (205, 208, 212), "Roughness": 0.35}),
    SCREW: ("Coating - Black Oxide", {"Roughness": 0.6}),
}
LIBRARIES = ("Fusion Appearance Library", "Fusion 360 Appearance Library")


def paint(dsn, body, look):
    """`look` is one of LOOKS, or a colour of Fusion's glossy enamel ("White")."""
    name = "part " + look
    mine = dsn.appearances.itemByName(name)
    if not mine:
        theirs, changes = LOOKS.get(look, (f"Paint - Enamel Glossy ({look})", {}))
        for library in filter(None, map(adsk.core.Application.get().materialLibraries.itemByName, LIBRARIES)):
            source = library.appearances.itemByName(theirs)
            if source:
                mine = dsn.appearances.addByCopy(source, name)
                for what, value in changes.items():
                    mine.appearanceProperties.itemByName(what).value = adsk.core.Color.create(*value, 255) if what == "Color" else value
                break
    if mine:
        body.appearance = mine
