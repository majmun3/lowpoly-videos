"""Seventh video: how many cats are in town at which beat. Shared by the dance, the scene, the finish and the sound."""
BEATS, FRAMES, DROP, END = 40, 450, 14, 34
CUTS = [0, 2, 5.875, 8.5, 11.25, 14, 18, 21, 22, 26, 30, 34, 37]
CATS = 24
# when each of the other cats goes: one behind his back, two on "scroll" and "cat", the rest faster and faster on "disappears"
GONE = {1: 1.1, 7: 3.6, 2: 5.0, **{c: 5.95 + 2.35 * (k / 20) ** .72 for k, c in enumerate([12, 4, 19, 9, 15, 22, 6, 17, 3, 11, 20, 8, 14, 23, 5, 18, 10, 21, 13, 16])}}


def left(b):
    """Cats in town at beat b: the number on the screen."""
    return CATS - sum(t <= b for t in GONE.values()) if b < DROP else min(CATS, 1 + 2 * int(b - DROP + 1e-6))
