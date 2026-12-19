#!/usr/bin/env python3
"""Sphere animations for information phase experiments."""

from __future__ import annotations

import argparse
import math
import random
import time
from dataclasses import dataclass
from pathlib import Path

import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib.widgets import Button


BLUE = "#1967d2"
BLUE_EDGE = "#7fc3ff"
ORANGE = "#f28c28"
ORANGE_EDGE = "#ffd19a"
RED = "#d63a35"
RED_EDGE = "#ffaaa5"
PURPLE = "#a855f7"
PURPLE_EDGE = "#ddd6fe"
INK = "#e9eef8"
MUTED = "#9aa7bd"
GRID = "#6f7f96"
PANEL = "#111827"
BACKGROUND = "#07111f"
DEFAULT_FPS = 60
DEFAULT_SPEED = 1.0
CAT_OPEN_SECONDS = 5.0
CHAPTER_COUNT = 4
ROOT = Path(__file__).resolve().parents[1]


@dataclass
class MachineSphere:
    x: float
    y: float
    radius: float
    kind: str
    state: str = "orange"
    basis: str | None = None


class SphereAnimationApp:
    chapter_seconds = 10
    state_intro_seconds = 5.0
    titles = (
        "1. Classical Solidification",
        "2. Quantum Fusion",
        "3. The State Machine",
        "4. Measurement according to our model",
    )
    descriptions = (
        "Classical solidification is the phenomenon that describes how classical bodies are formed.\n"
        "When the information content H of the joined parts exceeds the critical constant \u2135, the class changes\n"
        "and a classical body is formed. Solidification is itself a measurement: its entanglement with outside\n"
        "quantum systems is burst.",
        "This is the opposite concept, Quantum Fusion: the formation of smaller quantum bodies from a classical body.\n"
        "When the information content H of each part falls below \u2135, the parts undergo a class transition and become quantum.",
        "State Machine (observer) and the 3 types of information states: orange - quantum,\n"
        "red - semi-classical, blue - classical. A classical body returns its expected value and is unchanged.\n"
        "Measuring a quantum state dissipates the residual information S_k to the environment.",
        "The atom is in the quantum class of information. The detector is a classical-class observer: when the atom decays,\n"
        "the detector measures it at once, the atom becomes a semi-classical state |1>, and the poison is released.\n"
        "The cat is a classical body and is never in a superposition of alive and dead. When the scientist opens the box,\n"
        "the cat is alive or dead: the outcome was already decided when the detector measured the atom.",
    )

    def __init__(self, chapter: str, fps: int, speed: float = DEFAULT_SPEED, interactive: bool = True) -> None:
        self.fig, self.ax = plt.subplots(figsize=(11, 7))
        self.fig.patch.set_facecolor(BACKGROUND)
        self.fig.subplots_adjust(bottom=0.14)

        self.fps = fps
        self.speed = speed
        self.frame = 0
        self.last_update = time.monotonic()
        self.chapter = self.chapter_index(chapter)
        self.auto_all = False

        self.box_x = 1.05
        self.box_y = 3.0
        self.box_w = 1.45
        self.box_h = 0.92
        self.basis = "A"
        self.dragging = False
        self.drag_offset = (0.0, 0.0)
        self.last_contact: int | None = None
        self.click_flash_until = 0.0
        self.click_flash_at = (0.0, 0.0)
        self.click_flash_color = "#f8fafc"
        self.class_graph = self.load_class_graph()
        self.visual_assets = self.load_visual_assets()
        self.machine_spheres = [
            MachineSphere(7.35, 3.28, 0.78, "large", "blue"),
            MachineSphere(4.55, 4.35, 0.34, "small"),
            MachineSphere(4.6, 2.2, 0.34, "small"),
        ]
        self.state_random_basis = random.choice(("A", "B"))
        self.cat_delay = 1.0
        self.cat_decay = False
        self.reset_cat_box()

        self.anim: animation.FuncAnimation | None = None
        if interactive:
            prev_ax = self.fig.add_axes([0.31, 0.035, 0.12, 0.055])
            next_ax = self.fig.add_axes([0.57, 0.035, 0.12, 0.055])
            self.prev_button = Button(prev_ax, "Previous")
            self.next_button = Button(next_ax, "Next")
            self.prev_button.on_clicked(lambda _event: self.set_chapter(self.chapter - 1))
            self.next_button.on_clicked(lambda _event: self.set_chapter(self.chapter + 1))

            self.fig.canvas.mpl_connect("button_press_event", self.on_press)
            self.fig.canvas.mpl_connect("motion_notify_event", self.on_motion)
            self.fig.canvas.mpl_connect("button_release_event", self.on_release)
            self.fig.canvas.mpl_connect("key_press_event", self.on_key)

            self.anim = animation.FuncAnimation(
                self.fig,
                self.update,
                interval=1000 / self.fps,
                blit=False,
                cache_frame_data=False,
            )

    @staticmethod
    def chapter_index(name: str) -> int:
        names = {
            "solidification": 0,
            "condensation": 0,
            "fission": 1,
            "fusion": 1,
            "fussion": 1,
            "state": 2,
            "cat": 3,
            "decay": 3,
            "box": 3,
            "all": 0,
        }
        return names[name]

    @staticmethod
    def load_class_graph() -> np.ndarray | None:
        path = ROOT / "class.png"
        if not path.exists():
            return None
        return plt.imread(path)

    @staticmethod
    def load_visual_assets() -> dict[str, np.ndarray]:
        assets: dict[str, np.ndarray] = {}
        paths = {
            "cat": ROOT / "assets/openmoji/cat.png",
            "scientist": ROOT / "assets/openmoji/scientist.png",
            "poison": ROOT / "assets/openmoji/poison_bottle.png",
            "poison_symbol": ROOT / "assets/openmoji/poison.png",
        }
        for name, path in paths.items():
            if path.exists():
                assets[name] = plt.imread(path)
        return assets

    def set_chapter(self, chapter: int) -> None:
        self.chapter = max(0, min(CHAPTER_COUNT - 1, chapter))
        self.frame = 0
        self.last_update = time.monotonic()
        self.last_contact = None
        self.dragging = False
        if self.chapter == 2:
            self.reset_state_machine()
        elif self.chapter == 3:
            self.reset_cat_box()
        self.draw_current()
        self.fig.canvas.draw_idle()

    def update(self, _unused: int) -> None:
        now = time.monotonic()
        elapsed = min(now - self.last_update, 0.25)
        self.last_update = now

        chapter_frames = self.fps * self.chapter_seconds
        self.frame += elapsed * self.fps * self.speed
        if self.frame >= chapter_frames:
            self.frame %= chapter_frames
            if self.chapter == 3:
                self.reset_cat_box()
        self.draw_current()

    def draw_current(self) -> None:
        chapter_frames = self.fps * self.chapter_seconds
        self.prepare_axes()
        if self.chapter == 0:
            self.draw_condensation((self.frame % chapter_frames) / chapter_frames)
        elif self.chapter == 1:
            self.draw_fission((self.frame % chapter_frames) / chapter_frames)
        elif self.chapter == 2:
            self.draw_state_machine()
        else:
            self.draw_cat_box((self.frame % chapter_frames) / chapter_frames)
        self.draw_title()
        self.draw_description()

    def prepare_axes(self) -> None:
        self.ax.clear()
        self.ax.set_xlim(0.0, 10.0)
        self.ax.set_ylim(0.0, 6.0)
        self.ax.set_aspect("equal", adjustable="box")
        self.ax.set_facecolor(BACKGROUND)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        for spine in self.ax.spines.values():
            spine.set_visible(False)

    def draw_title(self) -> None:
        x = 5.0 if self.chapter == 3 else 0.32
        ha = "center" if self.chapter == 3 else "left"
        self.ax.text(x, 5.62, self.titles[self.chapter], color=INK, fontsize=17, weight="bold", ha=ha)
        self.ax.text(8.78, 5.64, f"{self.chapter + 1}/{CHAPTER_COUNT}", color=MUTED, fontsize=12, ha="right")

    def draw_description(self) -> None:
        fontsize = 7.1 if self.chapter == 3 else 9.4
        linespacing = 1.06 if self.chapter == 3 else 1.28
        x = 5.0 if self.chapter == 3 else 0.35
        y = 0.02 if self.chapter == 3 else 0.26
        ha = "center" if self.chapter == 3 else "left"
        self.ax.text(
            x,
            y,
            self.descriptions[self.chapter],
            color="#c9d5e8",
            fontsize=fontsize,
            ha=ha,
            va="bottom",
            linespacing=linespacing,
            zorder=30,
        )

    def draw_condensation(self, progress: float) -> None:
        center = np.array([5.0, 3.28])
        settle = smoothstep(min(progress / 0.72, 1.0))
        angles = np.linspace(0, 2 * math.pi, 8, endpoint=False)
        ring = np.column_stack((5.0 + 2.65 * np.cos(angles), 3.28 + 1.65 * np.sin(angles)))
        positions = ring * (1.0 - settle) + center * settle
        merge = smoothstep((progress - 0.48) / 0.28)
        for index, point in enumerate(positions):
            pulse = 0.03 * math.sin(progress * 28.0 + index)
            radius = max(0.09, 0.22 * (1.0 - merge) + pulse)
            if radius > 0.1:
                self.draw_sphere(point[0], point[1], radius, ORANGE, ORANGE_EDGE, alpha=1.0 - 0.45 * merge)

        if merge > 0.02:
            self.draw_sphere(center[0], center[1], 0.88 * merge, BLUE, BLUE_EDGE, alpha=min(1.0, merge + 0.25))
        self.draw_class_graph()

    def draw_fission(self, progress: float) -> None:
        center = np.array([5.0, 3.25])
        color = BLUE
        edge = BLUE_EDGE

        if progress < 0.2:
            self.draw_sphere(center[0], center[1], 0.86, BLUE, BLUE_EDGE)
            self.draw_class_graph()
            return

        if progress < 0.44:
            local = smoothstep((progress - 0.2) / 0.24)
            points = self.interpolate_groups(np.array([[5.0, 3.25]]), self.layout_points(2), local)
            radius = 0.86 * (1.0 - local) + 0.42 * local
        elif progress < 0.68:
            local = smoothstep((progress - 0.44) / 0.24)
            points = self.interpolate_groups(self.layout_points(2), self.layout_points(4), local)
            radius = 0.42 * (1.0 - local) + 0.34 * local
        elif progress < 0.88:
            local = smoothstep((progress - 0.68) / 0.2)
            points = self.interpolate_groups(self.layout_points(4), self.layout_points(8), local)
            radius = 0.34 * (1.0 - local) + 0.24 * local
        else:
            points = self.layout_points(8)
            radius = 0.24
            color = ORANGE
            edge = ORANGE_EDGE

        for point in points:
            self.draw_sphere(point[0], point[1], radius, color, edge)
        self.draw_class_graph()

    def draw_state_machine(self) -> None:
        elapsed = self.frame / self.fps
        if elapsed < self.state_intro_seconds:
            self.draw_state_machine_intro(elapsed)
            self.draw_click_flash()
            return

        large = self.machine_spheres[0]
        for sphere in self.machine_spheres:
            if sphere.kind == "large":
                self.draw_sphere(sphere.x, sphere.y, sphere.radius, BLUE, BLUE_EDGE)
            else:
                if sphere.state == "orange":
                    sphere.basis = "A" if math.sin(self.frame * 0.12 + sphere.x) >= 0.0 else "B"
                color = RED if sphere.state == "red" else ORANGE
                edge = RED_EDGE if sphere.state == "red" else ORANGE_EDGE
                self.draw_sphere(sphere.x, sphere.y, sphere.radius, color, edge)
                if sphere.state == "red":
                    self.draw_radiation(sphere.x, sphere.y, sphere.radius, intensity=0.34)
                if sphere.basis:
                    self.ax.text(
                        sphere.x,
                        sphere.y + sphere.radius + 0.22,
                        sphere.basis,
                        color=INK,
                        fontsize=15,
                        weight="bold",
                        ha="center",
                    )
        self.draw_machine_box()
        self.draw_click_flash()

    def draw_state_machine_intro(self, elapsed: float) -> None:
        large = self.machine_spheres[0]
        self.draw_sphere(large.x, large.y, large.radius, BLUE, BLUE_EDGE)

        start = np.array([3.0, 3.25 + 0.32 * math.sin(elapsed * 5.8)])
        target = np.array([self.box_x + self.box_w / 2, self.box_y + self.box_h / 2])
        machine_alpha = smoothstep((elapsed - 1.1) / 0.7)
        travel = smoothstep((elapsed - 2.1) / 1.25)
        sphere_position = start * (1.0 - travel) + target * travel
        basis = "A" if math.sin(elapsed * 7.5) >= 0.0 else "B"

        if machine_alpha > 0.01:
            self.draw_machine_box(alpha=machine_alpha)

        measured = elapsed >= 3.45
        if measured:
            basis = self.state_random_basis
            self.machine_spheres[1].state = "red"
            self.machine_spheres[1].basis = basis
            self.machine_spheres[1].x = float(sphere_position[0])
            self.machine_spheres[1].y = float(sphere_position[1])
            self.draw_radiation(sphere_position[0], sphere_position[1], 0.42, intensity=0.95)
            self.draw_sphere(sphere_position[0], sphere_position[1], 0.36, RED, RED_EDGE)
        else:
            self.draw_sphere(sphere_position[0], sphere_position[1], 0.36, ORANGE, ORANGE_EDGE)

        self.ax.text(
            sphere_position[0],
            sphere_position[1] + 0.62,
            basis,
            color=INK,
            fontsize=16,
            weight="bold",
            ha="center",
            zorder=18,
        )

        if elapsed >= 4.45:
            local = smoothstep((elapsed - 4.45) / 0.55)
            self.box_x = 1.05 * local + (self.box_x * (1.0 - local))
            self.box_y = 3.0 * local + (self.box_y * (1.0 - local))
            self.machine_spheres[1].x = 4.55 * local + self.machine_spheres[1].x * (1.0 - local)
            self.machine_spheres[1].y = 4.35 * local + self.machine_spheres[1].y * (1.0 - local)

    def draw_machine_box(self, alpha: float = 1.0) -> None:
        self.ax.add_patch(
            Rectangle(
                (self.box_x, self.box_y),
                self.box_w,
                self.box_h,
                facecolor=PANEL,
                edgecolor="#d1d5db",
                linewidth=1.8,
                alpha=alpha,
                zorder=15,
            )
        )
        self.ax.text(
            self.box_x + self.box_w / 2,
            self.box_y + self.box_h - 0.18,
            "basis",
            color=MUTED,
            alpha=alpha,
            ha="center",
            va="center",
            fontsize=9,
            zorder=16,
        )
        for index, basis in enumerate(("A", "B")):
            x = self.box_x + 0.17 + index * 0.58
            y = self.box_y + 0.18
            selected = self.basis == basis
            self.ax.add_patch(
                Rectangle(
                    (x, y),
                    0.48,
                    0.38,
                    facecolor="#e5e7eb" if selected else "#334155",
                    edgecolor="#f8fafc",
                    linewidth=1.0,
                    alpha=alpha,
                    zorder=16,
                )
            )
            self.ax.text(
                x + 0.24,
                y + 0.19,
                basis,
                color="#0f172a" if selected else INK,
                alpha=alpha,
                ha="center",
                va="center",
                fontsize=12,
                weight="bold",
                zorder=17,
            )

    def draw_click_flash(self) -> None:
        remaining = self.click_flash_until - time.monotonic()
        if remaining <= 0.0:
            return
        alpha = min(1.0, remaining / 0.28)
        x, y = self.click_flash_at
        self.ax.add_patch(
            Circle(
                (x, y),
                0.56 + 0.18 * (1.0 - alpha),
                facecolor=self.click_flash_color,
                edgecolor="none",
                alpha=0.16 * alpha,
                zorder=12,
            )
        )
        self.ax.add_patch(
            Circle(
                (x, y),
                0.46 + 0.2 * (1.0 - alpha),
                fill=False,
                color=self.click_flash_color,
                alpha=alpha,
                zorder=13,
            )
        )
        label = "shift" if self.click_flash_color == PURPLE else "click"
        self.ax.text(x, y + 0.62, label, color=INK, alpha=alpha, ha="center", fontsize=10, zorder=14)

    def draw_class_graph(self) -> None:
        if self.class_graph is None:
            self.ax.text(7.3, 4.25, "class.png not found", color=MUTED, fontsize=9, ha="center", zorder=24)
            return
        self.ax.add_patch(
            Rectangle((6.52, 3.45), 2.78, 1.82, facecolor="#0b1220", edgecolor="#334155", linewidth=1.0, zorder=21)
        )
        self.ax.imshow(self.class_graph, extent=(6.62, 9.2, 3.55, 5.12), zorder=22, aspect="auto")
        self.ax.text(7.91, 3.32, "class.png", color=MUTED, fontsize=8.5, ha="center", zorder=23)

    def draw_radiation(self, x: float, y: float, radius: float, intensity: float = 1.0) -> None:
        phase = self.frame * 0.08
        for index in range(4):
            ring = radius * (1.45 + index * 0.36 + 0.08 * math.sin(phase + index))
            alpha = intensity * max(0.0, 0.23 - index * 0.043)
            self.ax.add_patch(Circle((x, y), ring, fill=False, edgecolor=PURPLE, linewidth=1.4, alpha=alpha, zorder=6))

    def draw_asset(self, name: str, x: float, y: float, width: float, height: float, alpha: float = 1.0) -> bool:
        image = self.visual_assets.get(name)
        if image is None:
            return False
        self.ax.imshow(
            image,
            extent=(x - width / 2, x + width / 2, y - height / 2, y + height / 2),
            zorder=16,
            alpha=alpha,
            aspect="auto",
        )
        return True

    def draw_cat_box(self, progress: float) -> None:
        elapsed = progress * self.chapter_seconds
        decayed = self.cat_decay and elapsed >= self.cat_delay
        opened = elapsed >= CAT_OPEN_SECONDS
        atom_state = "1" if decayed else "0"

        self.draw_glass_box(opened)
        self.draw_atom(5.0, 4.72, atom_state)
        self.ax.text(5.0, 3.86, "atom, watched by a detector (classical-class observer)", color=MUTED, fontsize=8.5, ha="center", zorder=18)
        self.draw_poison_bottle(6.85, 2.1, broken=decayed)
        self.draw_box_cat(alive=not decayed, opened=opened, walk_phase=elapsed)
        if opened:
            self.draw_scientist(1.55, 2.55)
        else:
            self.ax.text(1.24, 4.95, "sealed", color=MUTED, fontsize=10, ha="left", zorder=18)

    def draw_glass_box(self, opened: bool) -> None:
        self.ax.add_patch(
            Rectangle((2.2, 1.18), 5.95, 3.72, facecolor="#dbeafe", edgecolor="#93c5fd", alpha=0.12, linewidth=2.0)
        )
        self.ax.add_patch(Rectangle((2.38, 1.36), 5.58, 3.36, fill=False, edgecolor="#bfdbfe", alpha=0.85, linewidth=1.2))
        if opened:
            self.ax.plot([2.2, 1.48], [4.9, 5.22], color="#93c5fd", linewidth=2.2, alpha=0.82)
            self.ax.plot([1.48, 7.43], [5.22, 5.22], color="#93c5fd", linewidth=2.2, alpha=0.82)
        else:
            self.ax.plot([2.2, 8.15], [4.9, 4.9], color="#93c5fd", linewidth=2.2, alpha=0.82)

    def draw_atom(self, x: float, y: float, state: str) -> None:
        self.ax.text(x, y + 0.38, state, color=INK, fontsize=18, weight="bold", ha="center", zorder=18)
        self.ax.add_patch(Circle((x, y), 0.16, facecolor="#fde68a", edgecolor="#f59e0b", linewidth=1.1, zorder=14))
        for angle in (0.0, math.pi / 3.0, -math.pi / 3.0):
            t = np.linspace(0.0, 2.0 * math.pi, 80)
            xs = x + 0.62 * np.cos(t) * math.cos(angle) - 0.18 * np.sin(t) * math.sin(angle)
            ys = y + 0.62 * np.cos(t) * math.sin(angle) + 0.18 * np.sin(t) * math.cos(angle)
            self.ax.plot(xs, ys, color="#fef3c7", alpha=0.58, linewidth=1.0, zorder=13)

    def draw_poison_bottle(self, x: float, y: float, broken: bool) -> None:
        self.draw_asset("poison_symbol", x, y + 0.64, 0.32, 0.32, alpha=0.92)
        if broken:
            self.draw_asset("poison", x, y, 0.82, 0.82, alpha=0.36)
            self.ax.add_patch(Polygon([[x - 0.25, y - 0.08], [x + 0.1, y + 0.2], [x + 0.35, y - 0.18]], closed=False, edgecolor="#86efac", linewidth=2.0, zorder=14))
            self.ax.plot([x - 0.48, x + 0.5], [y - 0.28, y - 0.28], color="#22c55e", linewidth=4.0, alpha=0.45, zorder=12)
            self.ax.text(x, y + 0.42, "1", color="#86efac", fontsize=13, weight="bold", ha="center", zorder=16)
            return
        if self.draw_asset("poison", x, y, 0.74, 0.74):
            self.ax.text(x, y - 0.48, "0", color="#dcfce7", fontsize=12, weight="bold", ha="center", zorder=17)
            return
        self.ax.add_patch(Rectangle((x - 0.18, y - 0.38), 0.36, 0.62, facecolor="#064e3b", edgecolor="#86efac", linewidth=1.2, zorder=14))
        self.ax.add_patch(Rectangle((x - 0.1, y + 0.24), 0.2, 0.18, facecolor="#064e3b", edgecolor="#86efac", linewidth=1.0, zorder=14))
        self.ax.text(x, y - 0.05, "0", color="#dcfce7", fontsize=12, weight="bold", ha="center", zorder=15)

    def draw_box_cat(self, alive: bool, opened: bool, walk_phase: float) -> None:
        base_x = 4.25 + (0.42 * math.sin(walk_phase * 2.2) if alive and not opened else 0.0)
        base_y = 2.05
        if self.draw_asset("cat", base_x, base_y + 0.23, 1.18, 1.18, alpha=1.0 if alive else 0.55):
            if alive:
                label = "alive" if opened else "walking"
            else:
                self.ax.plot([base_x - 0.42, base_x + 0.42], [base_y + 0.62, base_y - 0.16], color=RED_EDGE, linewidth=2.1, zorder=18)
                self.ax.plot([base_x - 0.42, base_x + 0.42], [base_y - 0.16, base_y + 0.62], color=RED_EDGE, linewidth=2.1, zorder=18)
                label = "dead" if opened else "poison released"
            self.ax.text(base_x, base_y - 0.48, label, color=INK, fontsize=11, ha="center", zorder=18)
            return
        if alive:
            self.ax.add_patch(Circle((base_x - 0.42, base_y + 0.28), 0.24, facecolor="#f8fafc", edgecolor="#cbd5e1", linewidth=1.0, zorder=15))
            self.ax.add_patch(Circle((base_x + 0.02, base_y + 0.18), 0.34, facecolor="#f8fafc", edgecolor="#cbd5e1", linewidth=1.0, zorder=15))
            self.ax.add_patch(Polygon([[base_x - 0.58, base_y + 0.48], [base_x - 0.48, base_y + 0.72], [base_x - 0.36, base_y + 0.48]], facecolor="#f8fafc", edgecolor="#cbd5e1", zorder=16))
            self.ax.plot([base_x + 0.32, base_x + 0.78], [base_y + 0.35, base_y + 0.62], color="#cbd5e1", linewidth=2.0, zorder=16)
            self.ax.text(base_x - 0.42, base_y + 0.3, "• •", color="#0f172a", fontsize=8, ha="center", va="center", zorder=17)
            label = "alive" if opened else "walking"
        else:
            self.ax.add_patch(Rectangle((base_x - 0.66, base_y - 0.02), 1.12, 0.28, facecolor="#e5e7eb", edgecolor="#94a3b8", linewidth=1.0, zorder=15))
            self.ax.add_patch(Circle((base_x - 0.78, base_y + 0.14), 0.2, facecolor="#e5e7eb", edgecolor="#94a3b8", linewidth=1.0, zorder=15))
            self.ax.text(base_x - 0.78, base_y + 0.14, "x", color="#0f172a", fontsize=8, ha="center", va="center", zorder=16)
            label = "dead" if opened else "poison released"
        self.ax.text(base_x, base_y - 0.38, label, color=INK, fontsize=11, ha="center", zorder=18)

    def draw_scientist(self, x: float, y: float) -> None:
        if self.draw_asset("scientist", x, y + 0.18, 1.05, 1.35):
            self.ax.text(x, y - 0.72, "observes", color=INK, fontsize=10, ha="center", zorder=16)
            return
        self.ax.add_patch(Circle((x, y + 0.72), 0.22, facecolor="#f1d6bd", edgecolor="#f8fafc", linewidth=1.0, zorder=16))
        self.ax.add_patch(Rectangle((x - 0.22, y), 0.44, 0.58, facecolor="#f8fafc", edgecolor="#cbd5e1", linewidth=1.0, zorder=15))
        self.ax.plot([x - 0.22, x - 0.55], [y + 0.42, y + 0.78], color="#f8fafc", linewidth=2.0, zorder=15)
        self.ax.plot([x + 0.22, x + 0.65], [y + 0.42, y + 0.65], color="#f8fafc", linewidth=2.0, zorder=15)
        self.ax.plot([x - 0.12, x - 0.28], [y, y - 0.48], color="#cbd5e1", linewidth=2.0, zorder=15)
        self.ax.plot([x + 0.12, x + 0.3], [y, y - 0.48], color="#cbd5e1", linewidth=2.0, zorder=15)
        self.ax.text(x, y - 0.72, "observes", color=INK, fontsize=10, ha="center", zorder=16)

    def draw_sphere(
        self,
        x: float,
        y: float,
        radius: float,
        fill: str,
        edge: str,
        alpha: float = 1.0,
    ) -> None:
        if radius <= 0.0:
            return
        self.ax.add_patch(
            Circle(
                (x, y),
                radius * 1.22,
                facecolor=edge,
                edgecolor="none",
                alpha=0.13 * alpha,
                zorder=7,
            )
        )
        self.ax.add_patch(Circle((x, y), radius, facecolor=fill, edgecolor=edge, linewidth=1.4, alpha=alpha, zorder=8))
        for step in range(8):
            scale = 1.0 - step * 0.09
            local_alpha = alpha * max(0.0, 0.15 - step * 0.016)
            self.ax.add_patch(
                Circle(
                    (x, y),
                    radius * scale,
                    facecolor="white",
                    edgecolor="none",
                    alpha=local_alpha,
                    zorder=9,
                )
            )
        self.ax.add_patch(
            Circle(
                (x - radius * 0.28, y + radius * 0.32),
                radius * 0.18,
                facecolor="white",
                edgecolor="none",
                alpha=0.55 * alpha,
                zorder=10,
            )
        )

    def layout_points(self, count: int) -> np.ndarray:
        if count == 2:
            return np.array([[4.35, 3.25], [5.65, 3.25]])
        if count == 4:
            return np.array([[4.18, 3.77], [5.82, 3.77], [4.18, 2.73], [5.82, 2.73]])
        if count == 8:
            return np.array(
                [
                    [3.7, 3.92],
                    [4.55, 4.28],
                    [5.45, 4.28],
                    [6.3, 3.92],
                    [3.7, 2.58],
                    [4.55, 2.22],
                    [5.45, 2.22],
                    [6.3, 2.58],
                ]
            )
        return np.array([[5.0, 3.25]])

    @staticmethod
    def interpolate_groups(start: np.ndarray, end: np.ndarray, amount: float) -> np.ndarray:
        if len(start) == len(end):
            expanded = start
        else:
            repeats = int(math.ceil(len(end) / len(start)))
            expanded = np.repeat(start, repeats, axis=0)[: len(end)]
        return expanded * (1.0 - amount) + end * amount

    def state_interactive_ready(self) -> bool:
        return self.chapter == 2 and self.frame / self.fps >= self.state_intro_seconds

    def reset_state_machine(self) -> None:
        self.box_x = 1.05
        self.box_y = 3.0
        self.basis = "A"
        self.state_random_basis = random.choice(("A", "B"))
        self.machine_spheres = [
            MachineSphere(7.35, 3.28, 0.78, "large", "blue"),
            MachineSphere(4.55, 4.35, 0.34, "small", "red", self.state_random_basis),
            MachineSphere(4.6, 2.2, 0.34, "small"),
        ]

    def reset_cat_box(self) -> None:
        # Exponential decay: lifetime tau chosen so that P(decay before the box opens) = 1/2.
        tau = CAT_OPEN_SECONDS / math.log(2.0)
        self.cat_delay = random.expovariate(1.0 / tau)
        self.cat_decay = self.cat_delay < CAT_OPEN_SECONDS

    def on_key(self, event) -> None:  # noqa: ANN001
        if event.key in ("right", "n"):
            self.set_chapter(self.chapter + 1)
        elif event.key in ("left", "p"):
            self.set_chapter(self.chapter - 1)
        elif event.key in ("a", "A") and self.state_interactive_ready():
            self.basis = "A"
        elif event.key in ("b", "B") and self.state_interactive_ready():
            self.basis = "B"

    def on_press(self, event) -> None:  # noqa: ANN001
        if not self.state_interactive_ready() or event.inaxes is not self.ax or event.xdata is None or event.ydata is None:
            return
        if self.select_basis_from_box(event.xdata, event.ydata):
            self.draw_current()
            self.fig.canvas.draw_idle()
            return
        if self.inside_box(event.xdata, event.ydata):
            self.dragging = True
            self.drag_offset = (event.xdata - self.box_x, event.ydata - self.box_y)

    def on_motion(self, event) -> None:  # noqa: ANN001
        if not self.dragging or event.inaxes is not self.ax or event.xdata is None or event.ydata is None:
            return
        self.box_x = min(max(event.xdata - self.drag_offset[0], 0.1), 10.0 - self.box_w - 0.1)
        self.box_y = min(max(event.ydata - self.drag_offset[1], 0.35), 5.25 - self.box_h)
        self.resolve_contacts()
        self.draw_current()
        self.fig.canvas.draw_idle()

    def on_release(self, _event) -> None:  # noqa: ANN001
        self.dragging = False
        self.last_contact = None

    def select_basis_from_box(self, x: float, y: float) -> bool:
        for index, basis in enumerate(("A", "B")):
            bx = self.box_x + 0.17 + index * 0.58
            by = self.box_y + 0.18
            if bx <= x <= bx + 0.48 and by <= y <= by + 0.38:
                self.basis = basis
                return True
        return False

    def inside_box(self, x: float, y: float) -> bool:
        return self.box_x <= x <= self.box_x + self.box_w and self.box_y <= y <= self.box_y + self.box_h

    def resolve_contacts(self) -> None:
        box_center = np.array([self.box_x + self.box_w / 2, self.box_y + self.box_h / 2])
        contact_index = None
        for index, sphere in enumerate(self.machine_spheres):
            distance = np.linalg.norm(box_center - np.array([sphere.x, sphere.y]))
            if distance <= sphere.radius + max(self.box_w, self.box_h) * 0.34:
                contact_index = index
                break

        if contact_index is None:
            self.last_contact = None
            return
        if contact_index == self.last_contact:
            return

        sphere = self.machine_spheres[contact_index]
        if sphere.kind == "small":
            if sphere.state == "orange":
                self.emit_click(sphere.x, sphere.y, PURPLE)
                sphere.state = "red"
                sphere.basis = self.basis
            elif sphere.basis != self.basis:
                self.emit_click(sphere.x, sphere.y, PURPLE)
                sphere.basis = self.basis
        else:
            self.emit_click(sphere.x, sphere.y)
        self.last_contact = contact_index

    def emit_click(self, x: float, y: float, color: str = "#f8fafc") -> None:
        print("\a", end="", flush=True)
        self.click_flash_until = time.monotonic() + 0.32
        self.click_flash_at = (x, y)
        self.click_flash_color = color


def smoothstep(value: float) -> float:
    clamped = max(0.0, min(1.0, value))
    return clamped * clamped * (3.0 - 2.0 * clamped)


def save_story(path: Path, fps: int, speed: float) -> None:
    fig, ax = plt.subplots(figsize=(11, 7))
    fig.patch.set_facecolor(BACKGROUND)
    app = SphereAnimationApp("condensation", fps, speed, interactive=False)
    plt.close(app.fig)
    app.fig = fig
    app.ax = ax
    app.auto_all = True

    chapter_frames = fps * SphereAnimationApp.chapter_seconds
    frames = math.ceil(chapter_frames * CHAPTER_COUNT / speed)

    def render(frame: int) -> None:
        story_frame = frame * speed
        app.chapter = min(CHAPTER_COUNT - 1, int(story_frame // chapter_frames))
        app.frame = story_frame % chapter_frames
        if app.chapter == 2:
            demo_state_machine(app, app.frame / chapter_frames)
        app.draw_current()

    story = animation.FuncAnimation(fig, render, frames=frames, interval=1000 / fps, blit=False)
    story.save(path, fps=fps)


def demo_state_machine(app: SphereAnimationApp, progress: float) -> None:
    if progress < 0.5:
        return
    path = [
        (1.05, 3.0, "A"),
        (4.2, 4.0, "A"),
        (1.1, 3.0, "B"),
        (4.2, 4.0, "B"),
        (1.05, 3.0, "B"),
        (6.95, 3.0, "B"),
    ]
    segment = min(len(path) - 2, int(progress * (len(path) - 1)))
    local = smoothstep(progress * (len(path) - 1) - segment)
    x0, y0, b0 = path[segment]
    x1, y1, b1 = path[segment + 1]
    app.box_x = x0 * (1.0 - local) + x1 * local
    app.box_y = y0 * (1.0 - local) + y1 * local
    app.basis = b1 if local > 0.5 else b0
    if segment >= 1:
        app.machine_spheres[1].state = "red"
        app.machine_spheres[1].basis = "A"
    if segment >= 3:
        app.machine_spheres[1].state = "red"
        app.machine_spheres[1].basis = "B"


def export_snapshots(output: Path, fps: int) -> None:
    output.mkdir(parents=True, exist_ok=True)
    app = SphereAnimationApp("condensation", fps, interactive=False)
    frames = (
        int(fps * 3.6),
        int(fps * 4.5),
        int(fps * 5.8),
        int(fps * 6.0),
    )
    for chapter, frame in enumerate(frames):
        app.chapter = chapter
        app.frame = frame
        if chapter == 2:
            app.reset_state_machine()
        elif chapter == 3:
            app.reset_cat_box()
        app.draw_current()
        app.fig.savefig(output / f"chapter_{chapter + 1}.png", dpi=150, facecolor=app.fig.get_facecolor())
    plt.close(app.fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--chapter",
        choices=(
            "solidification",
            "condensation",
            "fission",
            "fusion",
            "fussion",
            "state",
            "cat",
            "decay",
            "box",
            "all",
        ),
        default="all",
        help="Chapter to open. 'all' starts at chapter 1 and enables Next/Previous navigation.",
    )
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS)
    parser.add_argument("--speed", type=float, default=DEFAULT_SPEED, help="Animation speed multiplier.")
    parser.add_argument("--save", type=Path, help="Save a non-interactive story animation, e.g. sphere_story.gif")
    parser.add_argument("--snapshots", type=Path, help="Export one PNG snapshot for each chapter")
    args = parser.parse_args()

    if args.save:
        save_story(args.save, args.fps, args.speed)
        return
    if args.snapshots:
        export_snapshots(args.snapshots, args.fps)
        return

    app = SphereAnimationApp(args.chapter, args.fps, args.speed)
    app.draw_current()
    plt.show()


if __name__ == "__main__":
    main()
