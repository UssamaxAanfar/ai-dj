import math
import random

import numpy as np

TEMPO_RANGE = 180.0

CURVES = {
    "montee": "Montée progressive",
    "descente": "Descente progressive",
    "arche": "Arche (calme, pic, calme)",
    "plateau": "Plateau (énergie constante)",
}


def target_curve(name, n, low=0.2, high=0.9):
    if n == 1:
        return np.array([(low + high) / 2])
    x = np.linspace(0, 1, n)
    if name == "montee":
        y = x
    elif name == "descente":
        y = 1 - x
    elif name == "arche":
        y = np.sin(np.pi * x)
    elif name == "plateau":
        y = np.full(n, 0.5)
    else:
        raise ValueError(f"Courbe inconnue : {name}")
    return low + (high - low) * y


def cost(order, energy, tempo, target, lam):
    e = energy[order]
    t = tempo[order]
    curve_term = float(np.sum((e - target) ** 2))
    jump_term = float(np.sum(np.abs(np.diff(t))) / TEMPO_RANGE)
    return curve_term + lam * jump_term


def greedy(energy, tempo, target, lam):
    n = len(energy)
    remaining = set(range(n))
    order = []
    for pos in range(n):
        best, best_c = None, math.inf
        for i in remaining:
            c = (energy[i] - target[pos]) ** 2
            if order:
                c += lam * abs(tempo[i] - tempo[order[-1]]) / TEMPO_RANGE
            if c < best_c:
                best, best_c = i, c
        order.append(best)
        remaining.remove(best)
    return np.array(order)


def anneal(energy, tempo, target, lam, start, iterations=20000,
           t0=0.5, t_end=0.001, seed=42):
    rng = random.Random(seed)
    n = len(start)
    current = start.copy()
    cur_c = cost(current, energy, tempo, target, lam)
    best, best_c = current.copy(), cur_c
    if n < 2:
        return best
    for k in range(iterations):
        temp = t0 * (t_end / t0) ** (k / iterations)
        i, j = rng.sample(range(n), 2)
        current[i], current[j] = current[j], current[i]
        new_c = cost(current, energy, tempo, target, lam)
        delta = new_c - cur_c
        if delta < 0 or rng.random() < math.exp(-delta / temp):
            cur_c = new_c
            if cur_c < best_c:
                best, best_c = current.copy(), cur_c
        else:
            current[i], current[j] = current[j], current[i]  # annuler
    return best


def sequence(tracks, curve="montee", method="anneal", lam=0.5):
    """tracks : liste de dicts avec 'energy' et 'tempo'."""
    n = len(tracks)
    if n == 0:
        raise ValueError("Playlist vide")
    energy = np.array([t["energy"] for t in tracks], dtype=float)
    tempo = np.array([t["tempo"] for t in tracks], dtype=float)
    target = target_curve(curve, n)

    original = np.arange(n)
    g = greedy(energy, tempo, target, lam)
    chosen = g if method == "greedy" else anneal(energy, tempo, target, lam, g)
    if method == "none":
        chosen = original

    return {
        "tracks": [tracks[i] for i in chosen],
        "target": [round(float(v), 4) for v in target],
        "costs": {
            "original": round(cost(original, energy, tempo, target, lam), 4),
            "greedy": round(cost(g, energy, tempo, target, lam), 4),
            "chosen": round(cost(chosen, energy, tempo, target, lam), 4),
        },
    }