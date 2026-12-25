"""Geometry Nodes modifier input compatibility: old IDProperties / 5.2 RNA."""

def rna_input(mod, identifier):
    """Return the typed input property when the new API is available."""
    props = getattr(mod, 'properties', None)
    if props is None:
        return None
    inputs = getattr(props, 'inputs', None)
    if inputs is None:
        return None
    socket = getattr(inputs, identifier, None)
    if socket is None:
        raise AttributeError(f'Modifier input {identifier} is unavailable')
    return socket

def input_value(mod, identifier, default=None):
    socket = rna_input(mod, identifier)
    if socket is None:
        return mod.get(identifier, default)
    return getattr(socket, 'value', default)

def set_input_value(mod, identifier, value):
    socket = rna_input(mod, identifier)
    if socket is None:
        mod[identifier] = value
        return
    # Field inputs may be in ATTRIBUTE or FALLBACK mode. Switch design
    # controls to a constant before setting a manual preset value.
    if getattr(socket, 'type', None) in ('ATTRIBUTE', 'FALLBACK'):
        socket.type = 'VALUE'
        socket = rna_input(mod, identifier)
    socket.value = value

def read_menu(mod, identifier, ids):
    value = input_value(mod, identifier, ids['Custom'])
    # 5.2's typed RNA enum returns a name, older Blender stores an integer.
    if isinstance(value, str) and value in ids:
        return value
    if isinstance(value, str):
        try:
            value = int(value)
        except ValueError:
            pass
    return next((name for name, val in ids.items() if val == value), None)

def set_menu(mod, identifier, name, ids):
    if name not in ids:
        raise ValueError(f'Unknown preset: {name}')
    socket = rna_input(mod, identifier)
    if socket is None:
        mod[identifier] = ids[name]
        return
    # New RNA enum expects the same string as the node's menu item.
    # An integer is still supported for builds exposing a numeric value.
    current = getattr(socket, 'value', None)
    if isinstance(current, int):
        socket.value = ids[name]
    else:
        socket.value = name

def copy_design(mod, sockets, recipe, ids):
    """Overwrite only design settings and switch to Custom."""
    for key, value in recipe.items():
        set_input_value(mod, sockets[key], value)
    set_menu(mod, sockets['Design Preset'], 'Custom', ids)
