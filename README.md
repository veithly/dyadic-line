# dyadic-line

Dependency-free exact reachability on a finite integer line. Each move adds
or subtracts a power of two. A bit mask can exclude vertices, and an optional
exponent cap restricts the permitted moves. The algorithm clips the bitset
after **each** step, so it never uses a forbidden intermediate as a shortcut.

    >>> from dyadic_line import reachable, shortest_path
    >>> bin(reachable(8, 0, 1))
    '0b10111'
    >>> shortest_path(8, 0, 7, 2) is None
    True
    >>> shortest_path(8, 0, 7, 3)
    (0, 1, 3, 7)
    >>> shortest_path(10, 2, 7, 2, allowed=(1 << 2) | (1 << 3) | (1 << 7))
    (2, 3, 7)

The bit at position i represents vertex i. `reachable` returns exactly the
vertices accessible in at most the given number of moves. `shortest_path`
returns a shortest exact witness under the move budget or `None` if no such
path exists. Storage is proportional to the line width times the number of
nonempty growth layers; use it for bounded finite inputs.

Run `python -B -m unittest` and `python -B -m doctest README.md`. MIT licensed.
