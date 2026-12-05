#!/usr/bin/env python3
"""Concept animations for chapters 1 and 2 of the phase visualization."""

from __future__ import annotations

import argparse
import math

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


BLUE = "#1f77d0"
ORANGE = "#f28e2b"
GRID = "#86a9c9"
PLANE = "#d7e7f6"
BACKGROUND = "#f8fbff"


def smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)


def configure_axes(ax, title: str) -> None:
    ax.set_title(title, pad=18, fontsize=15, fontweight="semibold")
    ax.set_xlim(-4.2, 4.2)
    ax.set_ylim(-4.2, 4.2)
    ax.set_zlim(-2.4, 3.8)
    ax.set_box_aspect((1.0, 1.0, 0.75))
    ax.view_init(elev=26, azim=-58)
    ax.set_axis_off()
    ax.set_facecolor(BACKGROUND)


def sphere_mesh(center: tuple[float, float, float], radius: float, resolution: int = 28):
    u = np.linspace(0.0, 2.0 * np.pi, resolution)
    v = np.linspace(0.0, np.pi, resolution)
    x = center[0] + radius * np.outer(np.cos(u), np.sin(v))
    y = center[1] + radius * np.outer(np.sin(u), np.sin(v))
    z = center[2] + radius * np.outer(np.ones_like(u), np.cos(v))
    return x, y, z


def draw_sphere(
    ax,
    center: tuple[float, float, float],
    radius: float,
    color: str,
    alpha: float = 1.0,
    resolution: int = 28,
) -> None:
    x, y, z = sphere_mesh(center, radius, resolution)
    ax.plot_surface(x, y, z, color=color, edgecolor="none", shade=True, alpha=alpha)


def draw_distortion_plane(ax, strength: float, alpha: float = 1.0) -> None:
    grid = np.linspace(-3.8, 3.8, 46)
    x, y = np.meshgrid(grid, grid)
    r2 = x * x + y * y
    z = -1.05 - strength * np.exp(-r2 / 3.6)
    ax.plot_surface(
        x,
        y,
        z,
        color=PLANE,
        edgecolor=GRID,
        linewidth=0.25,
        alpha=0.38 * alpha,
        rstride=2,
        cstride=2,
        shade=False,
    )
    ax.contour(x, y, z, zdir="z", offset=-2.1, levels=9, colors=GRID, linewidths=0.45, alpha=0.35 * alpha)


def draw_orbit_path(ax, radius: float = 2.45) -> None:
    theta = np.linspace(0.0, 2.0 * np.pi, 240)
    ax.plot(
        radius * np.cos(theta),
        radius * np.sin(theta),
        np.full_like(theta, 1.15),
        color=ORANGE,
        linewidth=1.2,
        alpha=0.42,
    )


def draw_chapter_one(ax, local_frame: int, frames: int) -> None:
    progress = local_frame / max(1, frames - 1)
    configure_axes(ax, "1. Gravity of the Phases of Information")
    ax.text2D(
        0.05,
        0.03,
        "Partial violation of the equivalence principle: the classical phase possesses both active\n"
        "and passive gravity. The quantum phase possesses only passive gravity.",
        transform=ax.transAxes,
        fontsize=8.5,
        color="#526070",
    )
    draw_distortion_plane(ax, strength=0.9, alpha=1.0)
    draw_sphere(ax, (0.0, 0.0, 1.45), 1.05, BLUE)
    draw_orbit_path(ax)

    orbit_radius = 2.45
    angle = 2.0 * np.pi * 1.35 * progress
    orbit_z = 1.15 + 0.2 * math.sin(2.0 * angle)
    draw_sphere(ax, (orbit_radius * math.cos(angle), orbit_radius * math.sin(angle), orbit_z), 0.28, ORANGE, resolution=22)


def condensation_positions(progress: float) -> list[tuple[float, float, float]]:
    start_radius = 3.0
    final_radius = 0.35
    radius = start_radius * (1.0 - progress) + final_radius * progress
    z = 1.35 - 0.1 * progress
    positions = []
    for index in range(8):
        angle = 2.0 * np.pi * index / 8.0 + 0.35 * math.sin(np.pi * progress)
        positions.append((radius * math.cos(angle), radius * math.sin(angle), z + 0.18 * math.sin(angle * 2.0)))
    return positions


def draw_chapter_two(ax, local_frame: int, frames: int) -> None:
    progress = local_frame / max(1, frames - 1)
    merge = smoothstep((progress - 0.08) / 0.58)
    blue_growth = smoothstep((progress - 0.5) / 0.22)
    gravity_growth = smoothstep((progress - 0.68) / 0.2)

    configure_axes(ax, "2. Classical Condensation")
    ax.text2D(
        0.05,
        0.03,
        "Classical condensation is the phenomenon that describes how classical bodies are formed.\n"
        "If a sufficient amount of information is condensed, a transition to the class occurs and a classical body is formed.",
        transform=ax.transAxes,
        fontsize=8.5,
        color="#526070",
    )

    if gravity_growth > 0.0:
        draw_distortion_plane(ax, strength=0.85 * gravity_growth, alpha=gravity_growth)

    orange_alpha = 1.0 - smoothstep((progress - 0.48) / 0.22)
    orange_radius = 0.3 + 0.18 * merge
    for position in condensation_positions(merge):
        draw_sphere(ax, position, orange_radius, ORANGE, alpha=orange_alpha, resolution=20)

    if blue_growth > 0.0:
        blue_radius = 0.35 + 0.75 * blue_growth
        draw_sphere(ax, (0.0, 0.0, 1.35), blue_radius, BLUE, alpha=min(1.0, blue_growth * 1.25))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Animate phase visualization chapters 1 and 2.")
    parser.add_argument("--chapter", choices=("1", "2", "both"), default="both")
    parser.add_argument("--save", help="Optional output file, e.g. phase_chapters.gif or phase_chapters.mp4")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--frames-per-chapter", type=int, default=120)
    parser.add_argument("--dpi", type=int, default=120)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.fps <= 0:
        raise SystemExit("--fps must be positive")
    if args.frames_per_chapter <= 0:
        raise SystemExit("--frames-per-chapter must be positive")

    chapters = [args.chapter] if args.chapter in {"1", "2"} else ["1", "2"]
    total_frames = args.frames_per_chapter * len(chapters)

    fig = plt.figure(figsize=(8, 7), facecolor=BACKGROUND)
    ax = fig.add_subplot(111, projection="3d")
    fig.subplots_adjust(left=0.0, right=1.0, bottom=0.0, top=0.94)

    def update(frame_number: int):
        ax.clear()
        chapter = chapters[frame_number // args.frames_per_chapter]
        local_frame = frame_number % args.frames_per_chapter
        if chapter == "1":
            draw_chapter_one(ax, local_frame, args.frames_per_chapter)
        else:
            draw_chapter_two(ax, local_frame, args.frames_per_chapter)
        return ax.collections + ax.lines

    anim = animation.FuncAnimation(fig, update, frames=total_frames, interval=1000 / args.fps, blit=False)

    if args.save:
        anim.save(args.save, fps=args.fps, dpi=args.dpi)
    else:
        plt.show()


if __name__ == "__main__":
    main()
