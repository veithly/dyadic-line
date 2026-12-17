"""Exact finite reachability with signed power-of-two moves on a masked line."""


def _int(x, name):
    if type(x) is not int or x < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


def _layers(size, start, steps, allowed, max_power):
    for x, name in [(size, "size"), (start, "start"), (steps, "steps")]:
        _int(x, name)
    if max_power is not None:
        _int(max_power, "max_power")
    if size == 0 or start >= size:
        raise ValueError("start is not on the line")
    domain = (1 << size) - 1
    if allowed is not None:
        _int(allowed, "allowed")
        if (allowed & domain) != allowed:
            raise ValueError("allowed mask exceeds the line")
        domain = allowed
    if not (domain >> start) & 1:
        raise ValueError("start is excluded")
    count = (size - 1).bit_length()
    if max_power is not None:
        count = min(count, max_power + 1)
    jumps = tuple(1 << i for i in range(count))
    layers = [1 << start]
    for _ in range(steps):
        old = layers[-1]
        new = old
        for j in jumps:
            new |= (old << j) | (old >> j)
        new &= domain
        if new == old:
            break
        layers.append(new)
    return layers, jumps


def reachable(size, start, steps, *, allowed=None, max_power=None):
    """Return a mask of vertices reachable from start in at most steps moves."""
    layers, _ = _layers(size, start, steps, allowed, max_power)
    return layers[-1]


def shortest_path(size, start, goal, steps, *, allowed=None, max_power=None):
    """Return a shortest witness as a tuple of vertices, or None if unreachable."""
    _int(goal, "goal")
    layers, jumps = _layers(size, start, steps, allowed, max_power)
    if goal >= size:
        raise ValueError("goal is not on the line")
    if not (layers[-1] >> goal) & 1:
        return None
    depth = next(i for i, row in enumerate(layers) if (row >> goal) & 1)
    path = [goal]
    while depth:
        p = path[-1]
        earlier = layers[depth - 1]
        candidates = {p + z for j in jumps for z in (-j, j) if 0 <= p + z < size}
        path.append(min(z for z in candidates if (earlier >> z) & 1))
        depth -= 1
    return tuple(reversed(path))
