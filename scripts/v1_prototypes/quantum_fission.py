#!/usr/bin/env python3
"""Procedural Quantum Fussion visualization.

Animation 3: one blue information phase splits into two blue spheres, then four
blue spheres, then eight orange spheres. The gravity plane below is curved while
the spheres are blue and relaxes to flat when the final orange state appears.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

try:
    import numpy as np
except ModuleNotFoundError as error:
    if error.name == "numpy":
        raise SystemExit(
            "numpy is not installed.\n\n"
            "Install the Python plotting stack with one of these commands:\n"
            "  sudo apt install python3-numpy python3-matplotlib\n"
            "  python3 -m pip install -r requirements.txt"
        ) from error
    raise

try:
    import matplotlib.animation as animation
    import matplotlib.pyplot as plt
except ModuleNotFoundError as error:
    if error.name == "matplotlib":
        raise SystemExit(
            "matplotlib is not installed.\n\n"
            "Install the Python plotting stack with one of these commands:\n"
            "  sudo apt install python3-numpy python3-matplotlib\n"
            "  python3 -m pip install -r requirements.txt"
        ) from error
    raise


BLUE = np.array([0.05, 0.32, 0.86])
BLUE_EDGE = np.array([0.55, 0.78, 1.0])
ORANGE = np.array([1.0, 0.46, 0.08])
ORANGE_EDGE = np.array([1.0, 0.76, 0.38])
PLANE_COLOR = np.array([0.24, 0.62, 0.78])


@dataclass(frozen=True)
class Sphere:
    x: float
    y: float
    radius: float
    color: np.ndarray
    edge_color: np.ndarray


def smoothstep(value: float) -> float:
    value = min(1.0, max(0.0, value))
    return value * value * (3.0 - 2.0 * value)


def mix(a: np.ndarray, b: np.ndarray, amount: float) -> np.ndarray:
    return a * (1.0 - amount) + b * amount


def interpolate_points(
    starts: list[tuple[float, float]],
    ends: list[tuple[float, float]],
    amount: float,
) -> list[tuple[float, float]]:
    eased = smoothstep(amount)
    return [
        (sx + (ex - sx) * eased, sy + (ey - sy) * eased)
        for (sx, sy), (ex, ey) in zip(starts, ends)
    ]


def quantum_fission_state(progress: float) -> tuple[list[Sphere], float, str]:
    """Return spheres, curvature strength, and stage label for progress 0..1."""
    one = [(0.0, 0.0)]
    two = [(-0.95, 0.0), (0.95, 0.0)]
    four = [(-1.05, -0.72), (-1.05, 0.72), (1.05, -0.72), (1.05, 0.72)]
    eight = [
        (-1.55, -0.95),
        (-1.55, -0.32),
        (-1.55, 0.32),
        (-1.55, 0.95),
        (1.55, -0.95),
        (1.55, -0.32),
        (1.55, 0.32),
        (1.55, 0.95),
    ]

    if progress < 0.18:
        positions = one
        radius = 0.92
        color = BLUE
        edge = BLUE_EDGE
        curvature = 1.0
        label = "single blue phase"
    elif progress < 0.42:
        amount = (progress - 0.18) / 0.24
        positions = interpolate_points(one * 2, two, amount)
        radius = 0.92 + (0.54 - 0.92) * smoothstep(amount)
        color = BLUE
        edge = BLUE_EDGE
        curvature = 1.0
        label = "fussion: 1 -> 2 blue phases"
    elif progress < 0.50:
        positions = two
        radius = 0.54
        color = BLUE
        edge = BLUE_EDGE
        curvature = 0.95
        label = "two blue phases"
    elif progress < 0.72:
        amount = (progress - 0.50) / 0.22
        positions = interpolate_points([two[0], two[0], two[1], two[1]], four, amount)
        radius = 0.54 + (0.41 - 0.54) * smoothstep(amount)
        color = BLUE
        edge = BLUE_EDGE
        curvature = 0.8
        label = "fussion: 2 -> 4 blue phases"
    elif progress < 0.80:
        positions = four
        radius = 0.41
        color = BLUE
        edge = BLUE_EDGE
        curvature = 0.72
        label = "four blue phases"
    elif progress < 0.94:
        amount = (progress - 0.80) / 0.14
        positions = interpolate_points(
            [four[0], four[0], four[1], four[1], four[2], four[2], four[3], four[3]],
            eight,
            amount,
        )
        color_amount = smoothstep(max(0.0, (amount - 0.52) / 0.48))
        radius = 0.41 + (0.29 - 0.41) * smoothstep(amount)
        color = mix(BLUE, ORANGE, color_amount)
        edge = mix(BLUE_EDGE, ORANGE_EDGE, color_amount)
        curvature = 0.72 * (1.0 - smoothstep(max(0.0, (amount - 0.35) / 0.65)))
        label = "fussion: 4 -> 8, curvature dissolves"
    else:
        positions = eight
        radius = 0.29
        color = ORANGE
        edge = ORANGE_EDGE
        curvature = 0.0
        label = "eight orange phases, flat plane"

    spheres = [Sphere(x, y, radius, color, edge) for x, y in positions]
    return spheres, curvature, label


def sphere_mesh(sphere: Sphere, resolution: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    u = np.linspace(0.0, 2.0 * np.pi, resolution)
    v = np.linspace(0.0, np.pi, max(8, resolution // 2))
    x = sphere.x + sphere.radius * np.outer(np.cos(u), np.sin(v))
    y = sphere.y + sphere.radius * np.outer(np.sin(u), np.sin(v))
    z_center = -0.12 + sphere.radius
    z = z_center + sphere.radius * np.outer(np.ones_like(u), np.cos(v))
    return x, y, z


def gravity_plane(
    grid_x: np.ndarray,
    grid_y: np.ndarray,
    spheres: list[Sphere],
    curvature: float,
) -> np.ndarray:
    base = -0.72
    if curvature <= 0.001:
        return np.full_like(grid_x, base)

    well = np.zeros_like(grid_x)
    for sphere in spheres:
        sigma = max(0.42, sphere.radius * 1.45)
        radial = ((grid_x - sphere.x) ** 2 + (grid_y - sphere.y) ** 2) / (2.0 * sigma * sigma)
        well += sphere.radius * sphere.radius * np.exp(-radial)

    if np.max(well) > 0.0:
        well = well / np.max(well)
    ripple = 0.03 * curvature * np.sin(2.2 * grid_x) * np.cos(2.0 * grid_y)
    return base - 0.62 * curvature * well + ripple


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the Quantum Fussion animation.")
    parser.add_argument("--save", help="Optional output file, e.g. quantum_fission.gif or quantum_fission.mp4")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--frames", type=int, default=180)
    parser.add_argument("--sphere-resolution", type=int, default=32)
    args = parser.parse_args()

    if args.frames < 30:
        raise SystemExit("--frames must be at least 30")

    x = np.linspace(-2.4, 2.4, 42)
    y = np.linspace(-1.8, 1.8, 36)
    grid_x, grid_y = np.meshgrid(x, y)

    fig = plt.figure(figsize=(8.5, 7.0), facecolor="#07111f")
    ax = fig.add_subplot(111, projection="3d")
    fig.subplots_adjust(left=0.0, right=1.0, bottom=0.02, top=0.92)

    dynamic_artists = []
    title = fig.suptitle("Quantum Fussion", color="white", fontsize=17, fontweight="bold")
    stage_text = fig.text(0.5, 0.045, "", color="#d9e7ff", ha="center", fontsize=10)
    description = fig.text(
        0.5,
        0.01,
        "This is the opposite concept, Quantum Fusion: the formation of smaller quantum bodies from a classical body. "
        "If the information becomes small enough, the resulting parts undergo a class transition and become quantum.",
        color="#b9c8dd",
        ha="center",
        fontsize=8.5,
    )

    def style_axes() -> None:
        ax.set_facecolor("#07111f")
        ax.set_xlim(-2.55, 2.55)
        ax.set_ylim(-2.0, 2.0)
        ax.set_zlim(-1.55, 1.25)
        ax.set_box_aspect((5.1, 4.0, 2.8))
        ax.view_init(elev=24, azim=-58)
        ax.set_axis_off()

    def update(frame_number: int):
        nonlocal dynamic_artists
        for artist in dynamic_artists:
            artist.remove()
        dynamic_artists = []

        progress = frame_number / max(1, args.frames - 1)
        spheres, curvature, label = quantum_fission_state(progress)
        plane_z = gravity_plane(grid_x, grid_y, spheres, curvature)

        plane = ax.plot_surface(
            grid_x,
            grid_y,
            plane_z,
            rstride=1,
            cstride=1,
            linewidth=0.35,
            edgecolor=(0.42, 0.86, 1.0, 0.38),
            color=(*PLANE_COLOR, 0.28 if curvature > 0.0 else 0.16),
            shade=False,
            antialiased=True,
        )
        dynamic_artists.append(plane)

        for sphere in spheres:
            sx, sy, sz = sphere_mesh(sphere, args.sphere_resolution)
            body = ax.plot_surface(
                sx,
                sy,
                sz,
                linewidth=0.2,
                edgecolor=(*sphere.edge_color, 0.22),
                color=(*sphere.color, 0.94),
                shade=True,
                antialiased=True,
            )
            dynamic_artists.append(body)

        stage_text.set_text(f"{label} | curvature={curvature:.2f}")
        title.set_text("Quantum Fussion")
        style_axes()
        return [*dynamic_artists, title, stage_text, description]

    style_axes()
    anim = animation.FuncAnimation(
        fig,
        update,
        frames=args.frames,
        interval=1000 / args.fps,
        blit=False,
    )

    if args.save:
        output_path = Path(args.save)
        anim.save(output_path, fps=args.fps)
    else:
        plt.show()


if __name__ == "__main__":
    main()
