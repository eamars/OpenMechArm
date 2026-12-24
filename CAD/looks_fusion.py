"""What things look like in the Fusion assembly. Apart from the scripts that draw them, so that a new colour does not
make a drawn part out of date (stamp.py)."""

import adsk.core

METAL, SCREW = "milled aluminium", "black screw"    # milled metal is left as machined, 12.9 screws come black
_LINES = {"texture_ScaleLock": False, "texture_RealWorldScaleX": 8.0, "texture_RealWorldScaleY": 0.25}     # long and fine: coarser ones look like wood
LOOKS = {       # Fusion's own name, and what is changed on it. Its plain aluminium is so bright that it looks like the white skin
    METAL: ("Stainless Steel - Brushed Linear Long", {
        "metal_f0": (238, 241, 245), "surface_roughness": 0.4,
        "surface_albedo": {"unifiedbitmap_RGBAmount": 1.2, "common_Tint_toggle": True, "common_Tint_color": (243, 247, 255), **_LINES},
        "surface_normal": {"bumpmap_Depth": 0.001, **_LINES}}),
    SCREW: ("Coating - Black Oxide", {"surface_roughness": 0.6}),
}
BLACKENED = ("lock ring",)   # steel, blackened like the screws
TURNED = ("upper arm",)     # Fusion lays the lines across this one: turned, they run along the bar, as on the forearm
LIBRARIES = ("Fusion Appearance Library", "Fusion 360 Appearance Library")


def _change(properties, changes):
    for what, value in changes.items():
        p = properties.itemById(what)
        if isinstance(value, dict):             # the picture behind a property: a colour's hangs on it, a relief's is its value
            _change((getattr(p, "connectedTexture", None) or p.value).properties, value)
        else:
            p.value = adsk.core.Color.create(*value, 255) if isinstance(value, tuple) else value


def paint(dsn, body, look):
    """`look` is one of LOOKS, or a colour of Fusion's glossy enamel ("White")."""
    if look == METAL and body.name in BLACKENED:
        look = SCREW
    name = "part " + look
    mine = dsn.appearances.itemByName(name)
    if not mine:
        theirs, changes = LOOKS.get(look, (f"Paint - Enamel Glossy ({look})", {}))
        for library in filter(None, map(adsk.core.Application.get().materialLibraries.itemByName, LIBRARIES)):
            source = library.appearances.itemByName(theirs)
            if source:
                mine = dsn.appearances.addByCopy(source, name)
                _change(mine.appearanceProperties, changes)
                break
    if mine:
        body.appearance = mine
    if look == METAL and body.name in TURNED:
        lay, axis = body.textureMapControl, adsk.core.Vector3D.create
        turned = lay.transform
        turned.setWithCoordinateSystem(turned.translation.asPoint(), axis(0, 1, 0), axis(-1, 0, 0), axis(0, 0, 1))
        lay.projectedTextureMapType = adsk.core.ProjectedTextureMapTypes.BoxTextureMapProjection        # left to itself, Fusion takes no notice of the turn
        lay.transform = turned
