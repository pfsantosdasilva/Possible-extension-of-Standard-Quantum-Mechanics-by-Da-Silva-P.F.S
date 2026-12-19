# information-phase-spheres

Visualizations accompanying the paper

> Da Silva, Paulo Felipe Santos (2026). *An information-class threshold for the quantum–classical transition:
> A possible extension of standard quantum mechanics* (v2). Zenodo. https://doi.org/10.5281/zenodo.25426884
>
> Version 1 of the paper: https://doi.org/10.5281/zenodo.24875291

Author of the hypothesis and of this code: Paulo Felipe Santos Da Silva (independent researcher).
These are illustrative animations of the concepts in the paper (v2). They are not quantitative simulations.

Version 2 follows the revised hypothesis (v2). There are four sphere-based information-phase animations:

1. `Classical Solidification`
   - Eight small orange (quantum) spheres converge and merge into one large blue (classical) sphere.
   - When the information content H of the joined parts exceeds the critical constant ℵ, the class changes and a
     classical body is formed. Solidification is itself a measurement: its entanglement with outside quantum systems
     is burst.
2. `Quantum Fusion`
   - A large blue sphere splits into 2, then 4, then 8 parts.
   - When the information content of each part falls below ℵ, the parts become quantum (orange).
3. `The State Machine`
   - The observer (state machine) and the 3 types of information: orange - quantum, red - semi-classical,
     blue - classical.
   - Measuring an orange sphere turns it red (semi-classical) and dissipates the residual information S_k.
     Same basis: no change. Different basis: the red sphere updates its basis. A blue sphere returns its expected
     value and is unchanged.
   - After the intro, drag the basis box onto the spheres.
4. `Measurement according to our model`
   - The atom is quantum class and is watched by a detector, a classical-class observer. When the atom decays, the
     detector measures it at once and the poison is released. The cat is a classical body and is never in a
     superposition of alive and dead.
   - Each run is independent. The decay time is exponential, with a 50% chance of decay before the box opens.

The class graph `class.png` shows the class P(H) = tanh[ℶ(H − ℵ)] of the paper (P = −1 quantum, P = +1 classical),
with H in bits and illustrative values of ℵ and ℶ. It marks the experiments of Table 1 of the paper (C60, oligoporphyrins
beyond 25 kDa, sodium clusters beyond 170 kDa), all quantum. They give the lower bound ℵ > 1.4 × 10⁶ bits; no
experiment yet gives an upper bound. Regenerate it with `python3 scripts/class_graph.py`.

Removed in v2: the gravity chapter (the "partial violation of the equivalence principle") and classical scanning.
The original v1 prototype scripts are kept in `scripts/v1_prototypes/`.

The primary visual entry point is `scripts/sphere_animations.py`.

## Run The Animations

Install the plotting dependencies if needed:

```bash
python3 -m pip install -r requirements.txt
```

Open the interactive viewer:

```bash
python3 scripts/sphere_animations.py
```

Chapters change only when you click `Next`/`Previous` or press the matching
keyboard shortcut.

Open one chapter directly:

```bash
python3 scripts/sphere_animations.py --chapter solidification
python3 scripts/sphere_animations.py --chapter fusion
python3 scripts/sphere_animations.py --chapter state
python3 scripts/sphere_animations.py --chapter cat
```

Export preview PNGs for all chapters:

```bash
python3 scripts/sphere_animations.py --snapshots preview_sphere_chapters
```

Save a non-interactive story animation:

```bash
python3 scripts/sphere_animations.py --save sphere_story.gif
```

In the state-machine chapter, wait for the intro to finish, then drag the basis
box into a sphere. Click `A` or `B` inside the box, or press the matching key, to
choose the active basis.

The cat, scientist, and poison images in chapter 4 use OpenMoji assets. All
OpenMoji images are designed by OpenMoji and licensed under CC BY-SA 4.0.

## v1 Prototypes

The original v1 standalone scripts (including gravity and classical scanning) are in `scripts/v1_prototypes/`
for reference. They do not reflect the v2 hypothesis.

## How to cite

Please cite the paper (DOI above). Citation metadata for this code is in `CITATION.cff`.

## License

- Code: MIT (see `LICENSE`).
- Paper PDFs: CC BY 4.0.
- OpenMoji images: CC BY-SA 4.0.
