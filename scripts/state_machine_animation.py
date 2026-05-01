#!/usr/bin/env python3
"""Interactive basis state-machine animation.

This visualization uses matplotlib event callbacks to model a draggable basis
box interacting with one stable blue mass and two small basis-sensitive orange
spheres.
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from dataclasses import dataclass

import matplotlib.animation as animation
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np


BLUE = "#246BFE"
ORANGE = "#F28C28"
RED = "#D83A34"
GRID = "#8DA2B8"
BOX = "#2F3747"
PANEL = "#F4F6FA"
TEXT = "#172033"


@dataclass
class Probe:
    x: float
    y: float
    width: float = 1.35
    height: float = 0.92
    basis: str = "A"
    dragging: bool = False
    drag_dx: float = 0.0
    drag_dy: float = 0.0


@dataclass
class SphereState:
    x: float
    y: float
    radius: float
    kind: str
    basis: str | None = None
    flash_until: float = 0.0

    @property
    def mutable(self) -> bool:
        return self.kind == "small"


def beep() -> None:
    """Emit a terminal bell for contact feedback when the backend allows it."""
    print("\a", end="", flush=True)


def gravity_surface(
    ax: plt.Axes,
    center_x: float,
    center_y: float,
    width: float,
    depth: float,
    strength: float,
    color: str = GRID,
) -> list[plt.Line2D]:
    """Draw a rubber-sheet style depression below a sphere."""
    lines: list[plt.Line2D] = []
    xs = np.linspace(center_x - width, center_x + width, 120)
    for offset in np.linspace(-0.9, 0.9, 8):
        y0 = center_y - depth + offset * 0.2
        sag = strength * np.exp(-((xs - center_x) ** 2) / (width * 0.3) ** 2)
        line, = ax.plot(xs, y0 - sag, color=color, alpha=0.34, linewidth=0.9, zorder=1)
        lines.append(line)
    for offset in np.linspace(-0.9, 0.9, 8):
        x0 = center_x + offset * width * 0.82
        ys = np.linspace(center_y - depth - 0.18, center_y - depth + 0.9, 80)
        sag = strength * np.exp(-((x0 - center_x) ** 2) / (width * 0.3) ** 2)
        line, = ax.plot(
            np.full_like(ys, x0),
            ys - sag * np.exp(-((ys - (center_y - depth + 0.15)) ** 2) / 0.85),
            color=color,
            alpha=0.24,
            linewidth=0.8,
            zorder=1,
        )
        lines.append(line)
    return lines


class StateMachineScene:
    def __init__(self, ax: plt.Axes, show_help: bool = True):
        self.ax = ax
        self.show_help = show_help
        self.probe = Probe(x=-5.8, y=3.3)
        self.last_contact: SphereState | None = None
        self.contact_cooldown_until = 0.0

        self.spheres = [
            SphereState(x=1.4, y=1.75, radius=1.05, kind="large"),
            SphereState(x=-2.55, y=-2.0, radius=0.44, kind="small"),
            SphereState(x=-0.75, y=-2.42, radius=0.44, kind="small"),
        ]

        self._artists: list[object] = []
        self._sphere_patches: dict[int, patches.Circle] = {}
        self._basis_labels: dict[int, plt.Text] = {}
        self._pulse_patches: dict[int, patches.Circle] = {}

        self._build_static_scene()
        self._connect_events()

    def _build_static_scene(self) -> None:
        self.ax.set_aspect("equal", adjustable="box")
        self.ax.set_xlim(-7.2, 4.4)
        self.ax.set_ylim(-4.0, 4.6)
        self.ax.set_facecolor("#FFFFFF")
        self.ax.axis("off")

        self.ax.text(
            -6.95,
            4.25,
            "State Machine",
            fontsize=18,
            fontweight="bold",
            color=TEXT,
            ha="left",
            va="center",
        )
        if self.show_help:
            self.ax.text(
                -6.95,
                3.83,
                "Drag the box into a sphere. Click A/B to set the active basis.",
                fontsize=9.5,
                color="#526070",
                ha="left",
                va="center",
            )
        self.ax.text(
            -6.95,
            -3.42,
            "This involves the interaction of the state machine with a classical (measure-invariant) system\n"
            "and two quantum systems that are transitioning in a semiclassical phase.",
            fontsize=9.0,
            color="#526070",
            ha="left",
            va="center",
        )

        gravity_surface(self.ax, center_x=1.4, center_y=1.75, width=2.1, depth=1.25, strength=0.72)

        for idx, sphere in enumerate(self.spheres):
            color = BLUE if sphere.kind == "large" else ORANGE
            circle = patches.Circle(
                (sphere.x, sphere.y),
                sphere.radius,
                facecolor=color,
                edgecolor="#0F172A",
                linewidth=1.25,
                alpha=0.96,
                zorder=4,
            )
            self.ax.add_patch(circle)
            self._sphere_patches[idx] = circle

            glow = patches.Circle(
                (sphere.x, sphere.y),
                sphere.radius * 1.14,
                facecolor=color,
                edgecolor="none",
                alpha=0.10,
                zorder=3,
            )
            self.ax.add_patch(glow)

            highlight = patches.Circle(
                (sphere.x, sphere.y),
                sphere.radius * 0.92,
                facecolor="white",
                edgecolor="none",
                alpha=0.08,
                zorder=5,
            )
            self.ax.add_patch(highlight)

            pulse = patches.Circle(
                (sphere.x, sphere.y),
                sphere.radius,
                facecolor="none",
                edgecolor="#111827",
                linewidth=1.0,
                alpha=0.0,
                zorder=3,
            )
            self.ax.add_patch(pulse)
            self._pulse_patches[idx] = pulse

            label = self.ax.text(
                sphere.x,
                sphere.y + sphere.radius + 0.34,
                "",
                fontsize=12,
                fontweight="bold",
                color=TEXT,
                ha="center",
                va="center",
                zorder=7,
            )
            self._basis_labels[idx] = label

        self.probe_patch = patches.FancyBboxPatch(
            (self.probe.x, self.probe.y),
            self.probe.width,
            self.probe.height,
            boxstyle="round,pad=0.05,rounding_size=0.06",
            facecolor=PANEL,
            edgecolor=BOX,
            linewidth=1.5,
            zorder=10,
        )
        self.ax.add_patch(self.probe_patch)

        self.basis_buttons: dict[str, patches.FancyBboxPatch] = {}
        self.basis_texts: dict[str, plt.Text] = {}
        for basis in ("A", "B"):
            button = patches.FancyBboxPatch(
                (0.0, 0.0),
                0.46,
                0.44,
                boxstyle="round,pad=0.02,rounding_size=0.04",
                facecolor="white",
                edgecolor=BOX,
                linewidth=1.0,
                zorder=11,
            )
            text = self.ax.text(
                0.0,
                0.0,
                basis,
                fontsize=11,
                fontweight="bold",
                color=TEXT,
                ha="center",
                va="center",
                zorder=12,
            )
            self.ax.add_patch(button)
            self.basis_buttons[basis] = button
            self.basis_texts[basis] = text

        self.status_text = self.ax.text(
            -6.95,
            -3.78,
            "Ready",
            fontsize=10,
            color="#526070",
            ha="left",
            va="center",
        )
        self._move_probe(self.probe.x, self.probe.y)

    def _connect_events(self) -> None:
        canvas = self.ax.figure.canvas
        canvas.mpl_connect("button_press_event", self._on_press)
        canvas.mpl_connect("motion_notify_event", self._on_motion)
        canvas.mpl_connect("button_release_event", self._on_release)
        canvas.mpl_connect("key_press_event", self._on_key)

    def _button_bounds(self, basis: str) -> tuple[float, float, float, float]:
        patch = self.basis_buttons[basis]
        x = patch.get_x()
        y = patch.get_y()
        return x, y, patch.get_width(), patch.get_height()

    def _contains_basis_button(self, basis: str, x: float, y: float) -> bool:
        bx, by, bw, bh = self._button_bounds(basis)
        return bx <= x <= bx + bw and by <= y <= by + bh

    def _set_basis(self, basis: str) -> None:
        self.probe.basis = basis
        self.status_text.set_text(f"Basis {basis} selected")
        self._style_probe_buttons()
        self.ax.figure.canvas.draw_idle()

    def _style_probe_buttons(self) -> None:
        for basis, button in self.basis_buttons.items():
            if basis == self.probe.basis:
                button.set_facecolor("#DDE8FF")
                button.set_edgecolor(BLUE)
                button.set_linewidth(1.6)
            else:
                button.set_facecolor("white")
                button.set_edgecolor(BOX)
                button.set_linewidth(1.0)

    def _move_probe(self, x: float, y: float) -> None:
        self.probe.x = min(max(x, -6.95), 2.85)
        self.probe.y = min(max(y, -3.4), 3.55)
        self.probe_patch.set_x(self.probe.x)
        self.probe_patch.set_y(self.probe.y)

        for index, basis in enumerate(("A", "B")):
            bx = self.probe.x + 0.18 + index * 0.55
            by = self.probe.y + 0.22
            self.basis_buttons[basis].set_x(bx)
            self.basis_buttons[basis].set_y(by)
            self.basis_texts[basis].set_position((bx + 0.23, by + 0.22))
        self._style_probe_buttons()
        self._check_contact()

    def _probe_contact_point(self) -> tuple[float, float]:
        return self.probe.x + self.probe.width * 0.5, self.probe.y + self.probe.height * 0.5

    def _check_contact(self) -> None:
        now = time.monotonic()
        if now < self.contact_cooldown_until:
            return

        px, py = self._probe_contact_point()
        contacted: SphereState | None = None
        for sphere in self.spheres:
            distance = math.hypot(px - sphere.x, py - sphere.y)
            if distance <= sphere.radius + 0.26:
                contacted = sphere
                break

        if contacted is None:
            self.last_contact = None
            return
        if contacted is self.last_contact:
            return

        self.last_contact = contacted
        self.contact_cooldown_until = now + 0.28
        self._apply_contact(contacted)

    def _apply_contact(self, sphere: SphereState) -> None:
        beep()
        sphere.flash_until = time.monotonic() + 0.32
        for idx, candidate in enumerate(self.spheres):
            if candidate is sphere:
                self._pulse_patches[idx].set_edgecolor(RED if sphere.mutable else "#111827")
                break
        if not sphere.mutable:
            self.status_text.set_text("Large blue sphere contacted: click, no state change")
            return

        if sphere.basis is None:
            sphere.basis = self.probe.basis
            self.status_text.set_text(f"Orange sphere measured in basis {sphere.basis}")
        elif sphere.basis == self.probe.basis:
            self.status_text.set_text(f"Same basis {sphere.basis}: click, no visible change")
        else:
            previous = sphere.basis
            sphere.basis = self.probe.basis
            self.status_text.set_text(f"Basis {previous} -> {self.probe.basis}: red sphere updates basis")
        self._update_sphere_artists()

    def _update_sphere_artists(self) -> None:
        for idx, sphere in enumerate(self.spheres):
            patch = self._sphere_patches[idx]
            label = self._basis_labels[idx]
            if sphere.kind == "large":
                patch.set_facecolor(BLUE)
                label.set_text("")
            elif sphere.basis is None:
                patch.set_facecolor(ORANGE)
                label.set_text("")
            else:
                patch.set_facecolor(RED)
                label.set_text(sphere.basis)

    def _on_press(self, event) -> None:
        if event.inaxes != self.ax or event.xdata is None or event.ydata is None:
            return
        for basis in ("A", "B"):
            if self._contains_basis_button(basis, event.xdata, event.ydata):
                self._set_basis(basis)
                return
        if self.probe_patch.contains(event)[0]:
            self.probe.dragging = True
            self.probe.drag_dx = event.xdata - self.probe.x
            self.probe.drag_dy = event.ydata - self.probe.y

    def _on_motion(self, event) -> None:
        if not self.probe.dragging or event.inaxes != self.ax:
            return
        if event.xdata is None or event.ydata is None:
            return
        self._move_probe(event.xdata - self.probe.drag_dx, event.ydata - self.probe.drag_dy)
        self.ax.figure.canvas.draw_idle()

    def _on_release(self, _event) -> None:
        self.probe.dragging = False

    def _on_key(self, event) -> None:
        if event.key in ("a", "A"):
            self._set_basis("A")
        elif event.key in ("b", "B"):
            self._set_basis("B")

    def animate(self, _frame: int) -> list[object]:
        now = time.monotonic()
        for idx, sphere in enumerate(self.spheres):
            pulse = self._pulse_patches[idx]
            remaining = max(0.0, sphere.flash_until - now)
            if remaining > 0.0:
                phase = 1.0 - remaining / 0.32
                pulse.set_radius(sphere.radius + 0.18 + phase * 0.2)
                pulse.set_alpha(0.32 * (1.0 - phase))
            else:
                pulse.set_alpha(0.0)
        return list(self._pulse_patches.values())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", help="Optional output GIF/MP4 path. Interactive dragging needs a window.")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--no-help", action="store_true", help="Hide the one-line interaction hint.")
    args = parser.parse_args()

    fig, ax = plt.subplots(figsize=(10, 7), constrained_layout=True)
    scene = StateMachineScene(ax, show_help=not args.no_help)
    anim = animation.FuncAnimation(fig, scene.animate, interval=1000 / args.fps, blit=False)

    if args.save:
        anim.save(args.save, fps=args.fps)
    else:
        plt.show()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
