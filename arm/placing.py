"""How a joint maker's 3D model lies in the arm: plain lists, no packages, so that Fusion's own Python can use it too."""

import math


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def unit(a):
    n = sum(v * v for v in a) ** 0.5
    return [v / n for v in a]


def frame(x_axis):
    """A right-handed frame whose X is x_axis, chosen the same way every time. The model's frame about its axis is laid
    onto the arm's frame about the joint's axis: that fixes which way round the model sits."""
    x = unit(x_axis)
    helper = [0.0, 0.0, 1.0] if abs(x[2]) < 0.9 else [1.0, 0.0, 0.0]
    y = unit(cross(helper, x))
    return x, y, cross(x, y)


def stand(joint):
    """The frame a joint's model is laid onto: X along its axis, rolled about it by its `turn` in arm.toml."""
    x, y, z = frame(joint["axis"])
    a = math.radians(joint.get("turn", 0.0))
    c, s = math.cos(a), math.sin(a)
    return x, [c * p + s * q for p, q in zip(y, z)], [c * q - s * p for p, q in zip(y, z)]
