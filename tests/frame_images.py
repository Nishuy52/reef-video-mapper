"""Make synthetic frames for the tests of the frame scores."""

import numpy as np

HEIGHT, WIDTH = 180, 320


def _blocks(seed, low, high, block=10):
    """Give a frame of random colour blocks, as a rough model of reef structure."""
    rng = np.random.default_rng(seed)
    coarse = rng.uniform(low, high, size=(HEIGHT // block, WIDTH // block, 3))
    return np.repeat(np.repeat(coarse, block, axis=0), block, axis=1)


def _noise(seed, sigma):
    return np.random.default_rng(seed + 1000).normal(0, sigma, size=(HEIGHT, WIDTH, 3))


def _to_frame(values):
    return np.clip(values, 0, 255).astype(np.uint8)


def reef(seed=0, brightness=1.0):
    values = _blocks(seed, low=(10, 40, 40), high=(120, 200, 190)) + _noise(seed, 5)
    return _to_frame(values * brightness)


def open_water(seed=0, particles=0.0):
    values = np.empty((HEIGHT, WIDTH, 3))
    values[...] = (10, 70, 140)
    return _to_frame(values + _noise(seed, particles))


def sand(seed=0):
    values = np.empty((HEIGHT, WIDTH, 3))
    values[...] = (200, 190, 160)
    return _to_frame(values + _noise(seed, 12))


def bleached_coral(seed=0):
    values = _blocks(seed, low=(150, 150, 145), high=(250, 248, 240)) + _noise(seed, 5)
    return _to_frame(values)


def blurred(frame, passes=8):
    out = frame.astype(np.float64)
    for _ in range(passes):
        out = (
            out
            + np.roll(out, 1, 0)
            + np.roll(out, -1, 0)
            + np.roll(out, 1, 1)
            + np.roll(out, -1, 1)
        ) / 5
    return _to_frame(out)
