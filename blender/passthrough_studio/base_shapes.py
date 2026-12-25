"""One-shot exterior starting shapes for Passthrough Studio.

This module is deliberately bpy-free. Selecting a starting shape edits only
the existing exterior controls; it never creates an ongoing preset override.
"""
import math

BASE_SHAPES = (
    ("CYLINDER", "Cylinder", "Straight circular envelope"),
    ("CONE", "Cone", "Tapered circular envelope"),
    ("BARREL", "Barrel", "Rounded circular body, wider in the middle"),
    ("HOURGLASS", "Hourglass", "Rounded circular body, narrower in the middle"),
    ("TRIANGLE", "Triangle", "Three-sided prism with lightly rounded corners"),
    ("SQUARE", "Square", "Four-sided prism with lightly rounded corners"),
    ("HEXAGON", "Hexagon", "Six-sided prism with lightly rounded corners"),
    ("OCTAGON", "Octagon", "Eight-sided prism with lightly rounded corners"),
    ("OVAL", "Oval", "Smooth elliptical envelope"),
    ("TWISTED_PRISM", "Twisted Prism", "Four-sided prism with independent exterior twist"),
    ("FREEFORM", "Freeform (keep current)", "Keep all current manual exterior values"),
)
BASE_NAMES = {key: label for key, label, _ in BASE_SHAPES}

EXTERIOR_KEYS = (
    "Tip Radius", "Middle Radius", "Waist Position", "Profile Curvature",
    "Smooth Profile", "Outer Sides", "Aspect Ratio", "Corner Roundness",
    "Outer Rotation", "Outer Twist",
)
SCALE_KEYS = ("Mean Radius", "Lobe Depth", "True Clearance", "Bottom Wall Thickness")
# Match the existing Geometry Nodes interface ranges; do not extend them.
RANGES = {
    "Mean Radius": (8.0, 30.0), "Lobe Depth": (.5, 6.0),
    "True Clearance": (.12, 1.2), "Bottom Wall Thickness": (1.8, 10.0),
    "Tip Radius": (1.0, 40.0), "Middle Radius": (1.0, 45.0),
    "Waist Position": (15.0, 85.0), "Profile Curvature": (.6, 2.4),
    "Outer Sides": (0, 16), "Aspect Ratio": (.6, 1.8),
    "Corner Roundness": (0.0, 1.0), "Outer Rotation": (-180.0, 180.0),
    "Outer Twist": (-180.0, 180.0),
}

def _bounded(key, value):
    v = float(value)
    if not math.isfinite(v):
        raise ValueError(f"{key} must be a finite number.")
    lo, hi = RANGES[key]
    return min(hi, max(lo, v))

def starting_values(shape, controls):
    """Return (exterior-only recipe, notes). All units are the existing mm.
    
    The radius of the lower envelope is computed exactly as in the master
    generator. Thus ordinary prisms start with a constant section at all
    heights. If a desired radius exceeds the old socket range, report it
    instead of silently exceeding the limits.
    """
    if shape not in BASE_NAMES:
        raise ValueError(f"Unknown base shape: {shape}")
    if shape == "FREEFORM":
        return {}, []
    mean, depth, clearance, wall = (_bounded(k, controls[k]) for k in SCALE_KEYS)
    rb = mean + depth + clearance + wall
    # Match the existing generator's guarded radial profile. These are safe,
    # editable nominal starting points, not a guarantee of any later edit.
    r = {
        "Tip Radius": rb, "Middle Radius": rb, "Waist Position": 50.0,
        "Profile Curvature": 1.0, "Smooth Profile": False, "Outer Sides": 0,
        "Aspect Ratio": 1.0, "Corner Roundness": .18,
        "Outer Rotation": 0.0, "Outer Twist": 0.0,
    }
    # If rb exceeds a socket range, that radius is capped below and reported.
    # Bottom radius remains controlled by wall/helix values.
    if shape == "CONE":
        # Moderate taper, not a pointed or closed end. The existing profile
        # guard keeps the shell from disappearing before its target height.
        tip = max(mean - depth + clearance + 1.2, rb * .50)
        r.update({"Tip Radius": tip, "Middle Radius": .5*(rb+tip)})
    elif shape == "BARREL":
        r.update({"Middle Radius": rb * 1.22, "Smooth Profile": True,
                  "Profile Curvature": 1.0})
    elif shape == "HOURGLASS":
        # Preserve a material margin; avoid the vanishing waist of a severe
        # taper as a starting point. Manual sliders still permit experimentation.
        r.update({"Middle Radius": max(mean + clearance + 1.3, rb * .77),
                  "Smooth Profile": True, "Profile Curvature": 1.15})
    elif shape in ("TRIANGLE", "SQUARE", "HEXAGON", "OCTAGON"):
        r["Outer Sides"] = {"TRIANGLE":3,"SQUARE":4,"HEXAGON":6,"OCTAGON":8}[shape]
        r["Corner Roundness"] = .24 if shape == "TRIANGLE" else .15
    elif shape == "OVAL":
        r.update({"Outer Sides":4, "Corner Roundness":1.0, "Aspect Ratio":1.4})
    elif shape == "TWISTED_PRISM":
        r.update({"Outer Sides":4, "Corner Roundness":.20, "Outer Twist":90.0})
    notes = []
    for key, value in list(r.items()):
        if key in RANGES:
            bounded = _bounded(key, value)
            if abs(bounded - value) > 1e-8:
                notes.append(f"{key} {value:.2f} -> {bounded:.2f} mm (existing limit)" if "Radius" in key
                             else f"{key} limited to {bounded:g}")
            r[key] = int(bounded) if key == "Outer Sides" else bounded
    assert set(r) == set(EXTERIOR_KEYS)
    return r, notes
