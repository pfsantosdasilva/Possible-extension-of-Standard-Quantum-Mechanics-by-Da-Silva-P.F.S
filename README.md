# information-phase-spheres

Visualizations accompanying the paper

> Da Silva, Paulo Felipe Santos (2026). *Possible extension of Standard Quantum Mechanics* (v1). Zenodo.
> https://doi.org/10.5281/zenodo.24875291

Author of the hypothesis and of this code: Paulo Felipe Santos Da Silva (independent researcher).
These are illustrative animations of the concepts in the paper (v1). They are not quantitative simulations.

The project now centers on five sphere-based information phase animations:

1. `Classical Condensation`
   - Eight small orange spheres converge and merge into one large blue sphere.
   - A gravity distortion appears once the blue phase condenses.
   - Classical condensation is the phenomenon that describes how classical bodies
     are formed. If a sufficient amount of information is condensed, a transition
     to the class occurs and a classical body is formed.
2. `Quantum Fussion`
   - A large blue sphere with curvature splits into 2, then 4, then 8 phases.
   - At 8 phases the spheres become orange and the curvature disappears.
   - This is the opposite concept, Quantum Fusion: the formation of smaller quantum
     bodies from a classical body. If the information becomes small enough, the
     resulting parts undergo a class transition and become quantum.
3. `The State Machine`
   - State Machine and the 3 types of information states : orange - quantum,
     red - semi-classical, blue- classical.
   - A small orange sphere oscillates between basis `A` and `B`; the state machine
     samples it, turning it red with purple radiation.
   - After the intro, drag the basis box into spheres. Matching bases do not
     change the state; different bases emit purple radiation and update the basis.
4. `Measurement according to our model`
   - The atom is in  a quantum phase of information and interacts with the classical environment through classical scanning, but the two states are asymmetric with respect to the state machine. When the atom transitions to decay state 1 with respect to the information it gives to the environment in the scan, the cat dies. This transition in the state machine creates a semiclassical state. Thus, when the scientist opens the box, what exists is either a continuous scanning system of the non-decaying state 0 and a live cat, or a transition to the defined semiclassical state 1 and the dead cat. For the scientist before the measurement, what exists inside the box is either a state of the atom in ontological superposition, given the non-decaying information in the classical scan, and the cat is alive, or a semiclassical decaying state and a dead cat. Therefore, for the scientist, superposition is epistemological in our model.
5. `Gravity of the Phases of Information`
   - A large blue sphere curves the plane below it.
   - A small orange sphere orbits around the blue phase.
   - Partial violation of the equivalence principle: the classical phase possesses
     both active and passive gravity. The quantum phase possesses only passive gravity.
The primary visual entry point is `scripts/sphere_animations.py`.

## Run The Five Animations

Install the plotting dependencies if needed:

```bash
python3 -m pip install -r requirements.txt
```

Open the five-chapter interactive viewer:

```bash
python3 scripts/sphere_animations.py
```

Chapters change only when you click `Next`/`Previous` or press the matching
keyboard shortcut.

Open one chapter directly:

```bash
python3 scripts/sphere_animations.py --chapter gravity
python3 scripts/sphere_animations.py --chapter condensation
python3 scripts/sphere_animations.py --chapter fussion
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

The cat, scientist, and poison images in chapter 5 use OpenMoji assets. All
OpenMoji images are designed by OpenMoji and licensed under CC BY-SA 4.0.

## Standalone Chapter Demos

The focused scripts below are useful when tuning or reviewing only one part:

```bash
python3 scripts/phase_chapters_1_2.py
python3 scripts/quantum_fission.py
python3 scripts/state_machine_animation.py
```

They can also save GIF/MP4 output with `--save`.

## How to cite

Please cite the paper (DOI above). Citation metadata for this code is in `CITATION.cff`.

## License

- Code: MIT (see `LICENSE`).
- Paper PDFs: CC BY 4.0.
- OpenMoji images: CC BY-SA 4.0.
