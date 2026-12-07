#!/usr/bin/env python3
"""
Mocha Code — AAA TUI Design Prototype Explorer (Live TrueColor Terminal Edition)

Run directly in any 24-bit TrueColor terminal (Ghostty, Kitty, WezTerm, Alacritty,
Foot, iTerm2, Windows Terminal, GNOME Terminal, Konsole):

    python3 prototypes/mocha_tui_demo.py

Non-interactive snapshot check (renders each concept to stdout):

    python3 prototypes/mocha_tui_demo.py --snapshot --cols 144 --rows 38 --concept 1

Zero external dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import argparse
import os
import select
import shutil
import signal
import sys
import termios
import time
import tty
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# ANSI & Color Helpers
# ---------------------------------------------------------------------------

def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def fg_rgb(h: str, no_color: bool = False) -> str:
    if no_color or not h:
        return ""
    r, g, b = hex_to_rgb(h)
    return f"\x1b[38;2;{r};{g};{b}m"


def bg_rgb(h: str, no_color: bool = False) -> str:
    if no_color or not h:
        return ""
    r, g, b = hex_to_rgb(h)
    return f"\x1b[48;2;{r};{g};{b}m"


RESET = "\x1b[0m"
BOLD = "\x1b[1m"
DIM = "\x1b[2m"
ITALIC = "\x1b[3m"
UNDERLINE = "\x1b[4m"
REVERSE = "\x1b[7m"


ASCII_MAP = str.maketrans({
    "▎": "|", "┃": "|", "│": "|", "─": "-", "━": "=",
    "╭": "+", "╮": "+", "╰": "+", "╯": "+", "┏": "+", "┓": "+",
    "┗": "+", "┛": "+", "├": "+", "┤": "+", "┬": "+", "┴": "+",
    "·": ".", "•": "*", "●": "*", "○": "o", "◌": "o",
    "◈": "*", "◆": "*", "▸": ">", "▾": "v", "✓": "+", "✗": "x",
    "⚠": "!", "▓": "#", "░": ".", "█": "#", "▀": "-", "▄": "_",
    "→": "->", "↑": "^", "↓": "v", "⏎": "CR", "⌘": "^", "…": "...",
    "∙": ".", "∘": "o", "⋯": "...", "═": "=", "║": "|",
})


def glyph(text: str, ascii_mode: bool) -> str:
    if not ascii_mode:
        return text
    return text.translate(ASCII_MAP)


# ---------------------------------------------------------------------------
# Themes & Concepts
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Palette:
    name: str
    canvas: str
    surface: str
    elevated: str
    well: str
    hairline: str
    text: str
    secondary: str
    muted: str
    accent: str
    accent2: str
    accent_bg: str
    green: str
    green_bg: str
    red: str
    red_bg: str
    amber: str
    amber_bg: str
    cyan: str
    cyan_bg: str
    badge_fg: str


PALETTES: Dict[str, Dict[str, Palette]] = {
    "espresso": {
        "dark": Palette(
            name="Espresso Dark",
            canvas="#110F0E", surface="#181513", elevated="#221E1B", well="#0B0A09",
            hairline="#362E28", text="#F3EDE5", secondary="#B8ADA2", muted="#7D736A",
            accent="#E5A96A", accent2="#D48C56", accent_bg="#2E2218",
            green="#7EC692", green_bg="#16261B",
            red="#E27067", red_bg="#2A1716",
            amber="#ECB95F", amber_bg="#2D2312",
            cyan="#7EB9C9", cyan_bg="#152328",
            badge_fg="#14100D",
        ),
        "light": Palette(
            name="Oat Milk Light",
            canvas="#FAF6F1", surface="#F2EBE2", elevated="#E8DFD3", well="#EFE8DF",
            hairline="#D5C8B8", text="#221C18", secondary="#574D44", muted="#8A7E72",
            accent="#B36222", accent2="#8C4A18", accent_bg="#F2E1CE",
            green="#226E3F", green_bg="#E1F1E6",
            red="#B43830", red_bg="#F8E1DF",
            amber="#9B6309", amber_bg="#F7EBD7",
            cyan="#206B80", cyan_bg="#E0EFF3",
            badge_fg="#FAF6F1",
        ),
    },
    "carbon": {
        "dark": Palette(
            name="Carbon Dark",
            canvas="#0B0D11", surface="#12161E", elevated="#1A202C", well="#07090C",
            hairline="#2A3344", text="#EDF2F8", secondary="#A4B0C3", muted="#667389",
            accent="#C6FF5E", accent2="#5CE1E6", accent_bg="#1E2914",
            green="#3ED68D", green_bg="#0E251B",
            red="#FF5F70", red_bg="#2B1218",
            amber="#FFB43B", amber_bg="#2D220E",
            cyan="#5CE1E6", cyan_bg="#10252A",
            badge_fg="#0B0D11",
        ),
        "light": Palette(
            name="Swiss Draft Light",
            canvas="#F5F7FA", surface="#EBEEF4", elevated="#E0E6F0", well="#EEF1F7",
            hairline="#C6CFE0", text="#10141B", secondary="#465266", muted="#76849B",
            accent="#0B7A75", accent2="#1D63DC", accent_bg="#DAF0EE",
            green="#147647", green_bg="#DDF2E7",
            red="#C6283C", red_bg="#FCE3E6",
            amber="#AB6700", amber_bg="#FDF0D4",
            cyan="#1D63DC", cyan_bg="#E2ECFC",
            badge_fg="#FFFFFF",
        ),
    },
    "velvet": {
        "dark": Palette(
            name="Velvet Dark",
            canvas="#0E1017", surface="#151824", elevated="#1E2233", well="#090B11",
            hairline="#303652", text="#EEF0F9", secondary="#A7AEC8", muted="#6B7392",
            accent="#F09B74", accent2="#A3AEFF", accent_bg="#271F26",
            green="#6EE7B7", green_bg="#112722",
            red="#FB7185", red_bg="#2C151E",
            amber="#FBBF24", amber_bg="#2C2312",
            cyan="#93C5FD", cyan_bg="#152136",
            badge_fg="#0E1017",
        ),
        "light": Palette(
            name="Porcelain Light",
            canvas="#F7F8FC", surface="#FFFFFF", elevated="#EDF0F8", well="#EFF2F9",
            hairline="#D3D9E9", text="#181B29", secondary="#4E5570", muted="#8088A6",
            accent="#C85A32", accent2="#4F5BD5", accent_bg="#FBECE5",
            green="#0D7A59", green_bg="#DFF5ED",
            red="#C62C47", red_bg="#FDE3E8",
            amber="#A66700", amber_bg="#FEF0D5",
            cyan="#3559C7", cyan_bg="#E5EBFC",
            badge_fg="#FFFFFF",
        ),
    },
}


CONCEPTS = [
    ("espresso", "1: Espresso Studio (Approved Hybrid)", "Espresso palette + tonal transcript + 1-line Shipwright stepper + floating rounded composer"),
    ("carbon", "2: Carbon Precision", "Swiss Technical Instrument — pipeline stepper & telemetry ledger"),
    ("velvet", "3: Velvet Noir", "Editorial Spatial Canvas — floating rounded cards & quiet top bar"),
]

SCENES = [
    ("coding", "Active Loop + Live Bash"),
    ("welcome", "Welcome & First-Run"),
    ("shipwright", "Shipwright /build Gate"),
    ("approval", "Approval Dock + Taint"),
    ("diff", "/diff Overlay"),
    ("ergonomics", "@ Mention + ! Shell + Queue"),
    ("rewind", "Ctrl+Z Rewind Preview"),
]


# ---------------------------------------------------------------------------
# Cell-Safe Line Compositor
# ---------------------------------------------------------------------------

class Span:
    __slots__ = ("text", "fg", "bg", "bold", "dim", "italic", "underline", "reverse")

    def __init__(
        self,
        text: str,
        fg: str = "",
        bg: str = "",
        bold: bool = False,
        dim: bool = False,
        italic: bool = False,
        underline: bool = False,
        reverse: bool = False,
    ) -> None:
        self.text = text
        self.fg = fg
        self.bg = bg
        self.bold = bold
        self.dim = dim
        self.italic = italic
        self.underline = underline
        self.reverse = reverse


def render_spans(
    spans: List[Span],
    width: int,
    default_bg: str,
    default_fg: str,
    no_color: bool,
    ascii_mode: bool,
) -> str:
    """Render styled spans clipped/padded strictly to `width` visible cells."""
    out: List[str] = []
    used = 0
    for sp in spans:
        if used >= width:
            break
        txt = glyph(sp.text, ascii_mode)
        rem = width - used
        if len(txt) > rem:
            txt = txt[:rem]
        if not txt:
            continue
        seq = []
        bg = sp.bg or default_bg
        fg = sp.fg or default_fg
        if not no_color:
            if bg:
                seq.append(bg_rgb(bg, False))
            if fg:
                seq.append(fg_rgb(fg, False))
        if sp.bold:
            seq.append(BOLD)
        if sp.dim:
            seq.append(DIM)
        if sp.italic:
            seq.append(ITALIC)
        if sp.underline:
            seq.append(UNDERLINE)
        if sp.reverse:
            seq.append(REVERSE)
        out.append("".join(seq) + txt + RESET)
        used += len(txt)
    if used < width:
        pad = " " * (width - used)
        if not no_color and default_bg:
            out.append(bg_rgb(default_bg, False) + pad + RESET)
        else:
            out.append(pad)
    return "".join(out)


def split_lr(
    left: List[Span],
    right: List[Span],
    width: int,
    bg: str,
    fg: str,
) -> List[Span]:
    """Place `left` spans on left and `right` spans flush-right within `width`."""
    l_len = sum(len(s.text) for s in left)
    r_len = sum(len(s.text) for s in right)
    if l_len + r_len + 1 <= width:
        gap = width - l_len - r_len
        return left + [Span(" " * gap, fg=fg, bg=bg)] + right
    # Truncate left gently to preserve right telemetry
    avail_l = max(0, width - r_len - 1)
    trimmed: List[Span] = []
    rem = avail_l
    for sp in left:
        if rem <= 0:
            break
        if len(sp.text) <= rem:
            trimmed.append(sp)
            rem -= len(sp.text)
        else:
            t = sp.text[: max(0, rem - 1)] + ("…" if rem > 1 else "")
            trimmed.append(Span(t, sp.fg, sp.bg, sp.bold, sp.dim, sp.italic, sp.underline, sp.reverse))
            rem = 0
    return trimmed + [Span(" ", fg=fg, bg=bg)] + right


def meter_bar(pct: float, cells: int = 8) -> str:
    filled = max(0, min(cells, int(round(pct * cells))))
    return "▓" * filled + "░" * (cells - filled)


# ---------------------------------------------------------------------------
# Prototype State
# ---------------------------------------------------------------------------

@dataclass
class DemoState:
    concept_idx: int = 0
    scene_idx: int = 0
    theme_mode: str = "dark"  # dark | light | no_color | ascii
    show_rail: bool = True
    animating: bool = True
    dock_choice: int = 0
    tick: int = 0
    banner_visible: bool = True

    @property
    def concept(self) -> str:
        return CONCEPTS[self.concept_idx][0]

    @property
    def scene(self) -> str:
        return SCENES[self.scene_idx][0]

    @property
    def no_color(self) -> bool:
        return self.theme_mode == "no_color"

    @property
    def ascii_mode(self) -> bool:
        return self.theme_mode == "ascii"

    @property
    def palette(self) -> Palette:
        tone = "light" if self.theme_mode == "light" else "dark"
        return PALETTES[self.concept][tone]


# ---------------------------------------------------------------------------
# Component Builders (Header, Transcript, Rail, Dock, Composer)
# ---------------------------------------------------------------------------

def build_header(state: DemoState, cols: int) -> List[List[Span]]:
    p = state.palette
    c = state.concept
    narrow = cols < 90
    stage_label = "build · T-04" if state.scene in ("coding", "shipwright", "approval", "diff") else (
        "none" if state.scene == "welcome" else "build · T-04"
    )
    if state.scene == "approval":
        mode_lbl, mode_fg, mode_bg = "APPROVE", p.amber, p.amber_bg
    elif state.scene == "diff":
        mode_lbl, mode_fg, mode_bg = "REVIEW/PLAN", p.cyan, p.cyan_bg
    else:
        mode_lbl, mode_fg, mode_bg = "AUTO", p.green, p.green_bg

    ctx_pct = 0.42 if state.scene != "welcome" else 0.04
    ctx_str = f"{meter_bar(ctx_pct, 6)} 42%" if not narrow else "42%"

    if c == "espresso":
        left = [
            Span(" ", bg=p.surface),
            Span("◈", fg=p.accent, bg=p.surface, bold=True),
            Span(" MOCHA ", fg=p.text, bg=p.surface, bold=True),
            Span("│ ", fg=p.hairline, bg=p.surface),
            Span("mocha", fg=p.secondary, bg=p.surface),
            Span(" main", fg=p.muted, bg=p.surface),
        ]
        right = [
            Span(f" {mode_lbl} ", fg=mode_fg, bg=mode_bg, bold=True),
            Span("  ", bg=p.surface),
            Span("sonnet-4", fg=p.secondary, bg=p.surface),
            Span(" · ", fg=p.muted, bg=p.surface),
            Span(ctx_str, fg=p.accent, bg=p.surface),
            Span(" · 84% cache " if not narrow else " ", fg=p.muted, bg=p.surface),
        ]
        rows = [split_lr(left, right, cols, p.surface, p.text)]
        # Approved Hybrid: 1-line Shipwright Pipeline Stepper beneath Espresso header
        if state.scene != "welcome":
            if cols >= 122:
                pipe = [
                    Span(" SHIPWRIGHT ", fg=p.muted, bg=p.well, bold=True),
                    Span("✓ context", fg=p.green, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("✓ sharpen", fg=p.green, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("✓ spec", fg=p.green, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("✓ tickets", fg=p.green, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("● BUILD T-04", fg=p.accent, bg=p.accent_bg, bold=True),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("○ verify", fg=p.muted, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("○ review", fg=p.muted, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("○ ship", fg=p.muted, bg=p.well),
                ]
            else:
                pipe = [
                    Span(" SHIPWRIGHT ", fg=p.muted, bg=p.well, bold=True),
                    Span("✓×4 ─ ", fg=p.green, bg=p.well),
                    Span("● BUILD T-04", fg=p.accent, bg=p.accent_bg, bold=True),
                    Span(" ─ ○ verify ─ ○ review ─ ○ ship", fg=p.muted, bg=p.well),
                ]
            gate = (
                [Span(" GATE: TESTS ✓ ", fg=p.green, bg=p.green_bg, bold=True)]
                if state.scene != "shipwright"
                else [Span(" GATE: NOT VERIFIED ", fg=p.amber, bg=p.amber_bg, bold=True)]
            )
            rows.append(split_lr(pipe, gate, cols, p.well, p.text))
        rows.append([Span("─" * cols, fg=p.hairline, bg=p.canvas)])
        return rows

    if c == "carbon":
        left = [
            Span(" MOCHA ", fg=p.badge_fg, bg=p.accent, bold=True),
            Span(" ", bg=p.surface),
            Span("repo:mocha@main", fg=p.text, bg=p.surface),
            Span("  ", bg=p.surface),
            Span(f"[{mode_lbl}]", fg=mode_fg, bg=p.surface, bold=True),
            Span("  ", bg=p.surface),
            Span("[SANDBOX:NET-OFF]" if not narrow else "[NET-OFF]", fg=p.cyan, bg=p.surface),
        ]
        right = [
            Span("claude-sonnet-4 ", fg=p.secondary, bg=p.surface),
            Span("CTX ", fg=p.muted, bg=p.surface),
            Span("42.1k/200k ", fg=p.accent, bg=p.surface, bold=True),
            Span("CACHE 84% " if not narrow else "", fg=p.green, bg=p.surface),
        ]
        rows = [split_lr(left, right, cols, p.surface, p.text)]
        # Signature Carbon 1-line Shipwright Pipeline Track
        if state.scene != "welcome":
            if cols >= 122:
                pipe = [
                    Span(" SHIPWRIGHT ", fg=p.muted, bg=p.well, bold=True),
                    Span("✓ context", fg=p.green, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("✓ sharpen", fg=p.green, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("✓ spec", fg=p.green, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("✓ tickets", fg=p.green, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("● BUILD T-04", fg=p.accent, bg=p.accent_bg, bold=True),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("○ verify", fg=p.muted, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("○ review", fg=p.muted, bg=p.well),
                    Span(" ─ ", fg=p.hairline, bg=p.well),
                    Span("○ ship", fg=p.muted, bg=p.well),
                ]
            else:
                pipe = [
                    Span(" SHIPWRIGHT ", fg=p.muted, bg=p.well, bold=True),
                    Span("✓×4 ─ ", fg=p.green, bg=p.well),
                    Span("● BUILD T-04", fg=p.accent, bg=p.accent_bg, bold=True),
                    Span(" ─ ○ verify ─ ○ review ─ ○ ship", fg=p.muted, bg=p.well),
                ]
            gate = (
                [Span(" GATE: TESTS ✓ ", fg=p.green, bg=p.green_bg, bold=True)]
                if state.scene != "shipwright"
                else [Span(" GATE: NOT VERIFIED ", fg=p.amber, bg=p.amber_bg, bold=True)]
            )
            rows.append(split_lr(pipe, gate, cols, p.well, p.text))
        else:
            rows.append([Span("━" * cols, fg=p.hairline, bg=p.canvas)])
        return rows

    # Velvet Noir — ultra-quiet editorial header
    left = [
        Span("  ", bg=p.canvas),
        Span("●", fg=p.accent, bg=p.canvas),
        Span(" mocha", fg=p.text, bg=p.canvas, bold=True),
        Span("   ~/dev/mocha", fg=p.muted, bg=p.canvas),
        Span(" · main", fg=p.accent2, bg=p.canvas),
    ]
    right = [
        Span("sonnet-4 ", fg=p.secondary, bg=p.canvas),
        Span("· ", fg=p.hairline, bg=p.canvas),
        Span(ctx_str + "  ", fg=p.muted, bg=p.canvas),
    ]
    return [split_lr(left, right, cols, p.canvas, p.text)]


def build_rail(state: DemoState, rail_w: int, height: int) -> List[List[Span]]:
    p = state.palette
    c = state.concept
    bg = p.surface if c != "velvet" else p.canvas
    card_bg = p.surface if c == "velvet" else bg
    lines: List[List[Span]] = []

    def add_section_hdr(title: str, tag: str = "") -> None:
        if c == "velvet":
            inner = rail_w - 4
            t_str = f"─ {title} "
            fill = "─" * max(0, inner - len(t_str) - len(tag))
            lines.append([
                Span(" ╭", fg=p.hairline, bg=p.canvas),
                Span(t_str, fg=p.accent2, bg=p.canvas, bold=True),
                Span(fill, fg=p.hairline, bg=p.canvas),
                Span(tag, fg=p.muted, bg=p.canvas),
                Span("╮ ", fg=p.hairline, bg=p.canvas),
            ])
        elif c == "carbon":
            lines.append(split_lr(
                [Span(f" {title.upper()}", fg=p.accent2, bg=p.elevated, bold=True)],
                [Span(f"{tag} ", fg=p.muted, bg=p.elevated)],
                rail_w, p.elevated, p.text,
            ))
        else:
            lines.append([Span(f"  {title.upper()}", fg=p.muted, bg=bg, bold=True)])

    def add_row(spans: List[Span]) -> None:
        if c == "velvet":
            inner_w = rail_w - 4
            trimmed: List[Span] = []
            used = 0
            for sp in spans:
                rem = inner_w - used
                if rem <= 0:
                    break
                t = sp.text[:rem]
                trimmed.append(Span(t, sp.fg, sp.bg or card_bg, sp.bold, sp.dim, sp.italic))
                used += len(t)
            pad = " " * max(0, inner_w - used)
            lines.append(
                [Span(" │", fg=p.hairline, bg=p.canvas)]
                + trimmed
                + [Span(pad, bg=card_bg), Span("│ ", fg=p.hairline, bg=p.canvas)]
            )
        else:
            lines.append([Span("  ", bg=bg)] + spans)

    def end_card() -> None:
        if c == "velvet":
            lines.append([Span(" ╰" + "─" * (rail_w - 4) + "╯ ", fg=p.hairline, bg=p.canvas)])
        else:
            lines.append([Span("", bg=bg)])

    # Section 1: Shipwright Workflow & Done Gate
    add_section_hdr("Workflow", "FR-025")
    add_row([
        Span("Stage  ", fg=p.muted, bg=card_bg),
        Span("build", fg=p.accent, bg=card_bg, bold=True),
        Span(" (auto)", fg=p.secondary, bg=card_bg),
    ])
    add_row([
        Span("Ticket ", fg=p.muted, bg=card_bg),
        Span("T-04 ", fg=p.text, bg=card_bg, bold=True),
        Span("Read ledger", fg=p.secondary, bg=card_bg),
    ])
    if state.scene == "shipwright":
        add_row([
            Span("Gate   ", fg=p.muted, bg=card_bg),
            Span("⚠ not verified", fg=p.amber, bg=p.amber_bg, bold=True),
        ])
        add_row([Span("  1 edit since last test", fg=p.amber, bg=card_bg)])
    else:
        add_row([
            Span("Gate   ", fg=p.muted, bg=card_bg),
            Span("✓ tests passing", fg=p.green, bg=p.green_bg, bold=True),
        ])
        add_row([Span("  ev#09 · 18/18 · 1.4s", fg=p.muted, bg=card_bg)])
    end_card()

    # Section 2: Tasks (todo_updated)
    add_section_hdr("Tasks", "3/4")
    tasks = [
        ("✓", p.green, "Failing stale-edit test"),
        ("✓", p.green, "Canonical path ledger"),
        ("●", p.accent, "Atomic write O_EXCL"),
        ("○", p.muted, "Verify workspace suite"),
    ]
    for mark, col, label in tasks:
        add_row([
            Span(f"{mark} ", fg=col, bg=card_bg, bold=(mark == "●")),
            Span(label, fg=p.text if mark == "●" else p.secondary, bg=card_bg),
        ])
    end_card()

    # Section 3: Changed Files
    add_section_hdr("Changed", "3 files")
    files = [
        ("crates/engine/ledger.rs", "+48", "-12"),
        ("crates/tools/edit.rs", "+19", "-4"),
        ("crates/tools/tests.rs", "+62", "-0"),
    ]
    for fname, plus, minus in files:
        short = fname[-20:] if len(fname) > 20 else fname
        add_row([
            Span(short + " ", fg=p.secondary, bg=card_bg),
            Span(plus, fg=p.green, bg=card_bg),
            Span(" ", bg=card_bg),
            Span(minus, fg=p.red, bg=card_bg),
        ])
    end_card()

    # Section 4: Checkpoints & Containment
    add_section_hdr("Checkpoints", "Ctrl+Z")
    add_row([
        Span("◆ cp-03 ", fg=p.accent, bg=card_bg, bold=True),
        Span("pre-edit ledger.rs", fg=p.secondary, bg=card_bg),
    ])
    add_row([
        Span("◇ cp-02 ", fg=p.muted, bg=card_bg),
        Span("red test baseline", fg=p.muted, bg=card_bg),
    ])
    add_row([
        Span("Sandbox ", fg=p.muted, bg=card_bg),
        Span("net-off", fg=p.cyan, bg=card_bg),
        Span(" · ", fg=p.muted, bg=card_bg),
        Span("trusted", fg=p.green, bg=card_bg),
    ])
    end_card()

    while len(lines) < height:
        lines.append([Span("", bg=bg)])
    return lines[:height]


def build_transcript(state: DemoState, w: int, h: int) -> List[List[Span]]:
    p = state.palette
    c = state.concept
    sc = state.scene
    lines: List[List[Span]] = []

    def blank() -> None:
        lines.append([Span("", bg=p.canvas)])

    def user_prompt(text: str, meta: str = "") -> None:
        if c == "espresso":
            lines.append(split_lr(
                [Span("▎ ", fg=p.accent, bg=p.surface, bold=True), Span(text, fg=p.text, bg=p.surface, bold=True)],
                [Span(f"{meta} ", fg=p.muted, bg=p.surface)],
                w, p.surface, p.text,
            ))
        elif c == "carbon":
            lines.append(split_lr(
                [Span("┃ ", fg=p.accent, bg=p.surface, bold=True), Span("YOU ", fg=p.accent, bg=p.surface, bold=True), Span(text, fg=p.text, bg=p.surface)],
                [Span(f"{meta} ", fg=p.muted, bg=p.surface)],
                w, p.surface, p.text,
            ))
        else:
            lines.append([Span("  ╭─ you " + ("· " + meta + " " if meta else "") + "─" * max(0, min(28, w - 22)), fg=p.hairline, bg=p.canvas)])
            lines.append([Span("  │ ", fg=p.accent, bg=p.canvas), Span(text, fg=p.text, bg=p.canvas, bold=True)])
            lines.append([Span("  ╰" + "─" * max(0, min(36, w - 6)), fg=p.hairline, bg=p.canvas)])

    def tool_row(status: str, status_col: str, tool: str, target: str, telemetry: str) -> None:
        if c == "carbon":
            lines.append(split_lr(
                [
                    Span("  ", bg=p.canvas),
                    Span(f"{status} ", fg=status_col, bg=p.canvas, bold=True),
                    Span(f"{tool.upper():<5} ", fg=p.accent2, bg=p.canvas, bold=True),
                    Span(target, fg=p.text, bg=p.canvas),
                ],
                [Span(telemetry + " ", fg=p.muted, bg=p.canvas)],
                w, p.canvas, p.text,
            ))
        elif c == "espresso":
            lines.append(split_lr(
                [
                    Span("▎ ", fg=status_col, bg=p.canvas),
                    Span(f"{status} ", fg=status_col, bg=p.canvas, bold=True),
                    Span(f"{tool} ", fg=p.secondary, bg=p.canvas, bold=True),
                    Span(target, fg=p.text, bg=p.canvas),
                ],
                [Span(telemetry + " ", fg=p.muted, bg=p.canvas)],
                w, p.canvas, p.text,
            ))
        else:
            lines.append(split_lr(
                [
                    Span("  ▸ ", fg=p.muted, bg=p.canvas),
                    Span(f"{status} ", fg=status_col, bg=p.canvas, bold=True),
                    Span(f"{tool} ", fg=p.accent2, bg=p.canvas),
                    Span(target, fg=p.secondary, bg=p.canvas),
                ],
                [Span(telemetry + "  ", fg=p.muted, bg=p.canvas)],
                w, p.canvas, p.text,
            ))

    # --- SCENE: WELCOME ---
    if sc == "welcome":
        blank()
        steam_frames = ["  ) (  ", " (  )  ", "  ) )  ", " ( (   "]
        steam = steam_frames[(state.tick // 3) % len(steam_frames)] if state.animating else "  ) (  "
        if c == "espresso":
            mark = [
                (steam, p.accent),
                (" ╭────╮╮", p.accent),
                (" │▓▓▓▓├╯", p.accent),
                (" ╰────╯ ", p.accent),
            ]
            for i, (m, col) in enumerate(mark):
                info = [
                    Span("   MOCHA CODE", fg=p.text, bg=p.canvas, bold=True) if i == 1 else
                    Span("   Terminal Coding Workbench · Built-in Shipwright", fg=p.secondary, bg=p.canvas) if i == 2 else
                    Span("   v0.1.0 · Static Linux Rust · Protocol v1", fg=p.muted, bg=p.canvas) if i == 3 else
                    Span("", bg=p.canvas)
                ]
                lines.append([Span("  " + m, fg=col, bg=p.canvas, bold=(i > 0))] + info)
        elif c == "carbon":
            lines.append([Span("  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓", fg=p.hairline, bg=p.canvas)])
            lines.append([
                Span("  ┃ ", fg=p.hairline, bg=p.canvas),
                Span("MOCHA CODE", fg=p.accent, bg=p.canvas, bold=True),
                Span("  //  SHIPWRIGHT ENGINEERING WORKBENCH       ", fg=p.secondary, bg=p.canvas),
                Span("v0.1", fg=p.muted, bg=p.canvas),
                Span(" ┃", fg=p.hairline, bg=p.canvas),
            ])
            lines.append([Span("  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛", fg=p.hairline, bg=p.canvas)])
        else:
            lines.append([Span("    " + steam, fg=p.accent, bg=p.canvas)])
            lines.append([
                Span("   ◈ ", fg=p.accent, bg=p.canvas, bold=True),
                Span("Mocha Code", fg=p.text, bg=p.canvas, bold=True),
                Span("   Calm, evidence-backed coding in your terminal.", fg=p.secondary, bg=p.canvas),
            ])
        blank()
        lines.append([
            Span("  Workspace   ", fg=p.muted, bg=p.canvas),
            Span("~/Documents/dev-projects/mocha", fg=p.text, bg=p.canvas, bold=True),
            Span("  (main · trusted ✓)", fg=p.green, bg=p.canvas),
        ])
        lines.append([
            Span("  Connection  ", fg=p.muted, bg=p.canvas),
            Span("Anthropic", fg=p.text, bg=p.canvas),
            Span(" · claude-sonnet-4 ", fg=p.accent, bg=p.canvas),
            Span("(default · keychain ✓)", fg=p.green, bg=p.canvas),
        ])
        lines.append([
            Span("  Containment ", fg=p.muted, bg=p.canvas),
            Span("Landlock + seccomp active", fg=p.cyan, bg=p.canvas),
            Span(" · profile: net-off", fg=p.muted, bg=p.canvas),
        ])
        lines.append([
            Span("  Shipwright  ", fg=p.muted, bg=p.canvas),
            Span("AGENTS.md found", fg=p.text, bg=p.canvas),
            Span(" · 3 ready tickets in docs/tickets/ · run ", fg=p.secondary, bg=p.canvas),
            Span("/workflow", fg=p.accent, bg=p.canvas, bold=True),
        ])
        blank()
        lines.append([Span("  RECENT SESSIONS", fg=p.muted, bg=p.canvas, bold=True)])
        recent = [
            ("1", "s-9a2f", "build · T-04", "Harness read-ledger atomic write", "12m ago · 4 checkpoints"),
            ("2", "s-8c11", "review", "3-axis review on protocol v1 schema", "2h ago · verdict: ship"),
            ("3", "s-7b04", "freeform", "Fix musl static linking in xtask", "yesterday · done ✓"),
        ]
        for idx, sid, stg, desc, ago in recent:
            lines.append(split_lr(
                [
                    Span(f"  [{idx}] ", fg=p.accent, bg=p.canvas, bold=True),
                    Span(f"{stg:<13}", fg=p.accent2, bg=p.canvas),
                    Span(desc, fg=p.text, bg=p.canvas),
                ],
                [Span(ago + "  ", fg=p.muted, bg=p.canvas)],
                w, p.canvas, p.text,
            ))
        blank()
        lines.append([
            Span("  Tips  ", fg=p.muted, bg=p.canvas),
            Span("/workflow", fg=p.accent, bg=p.canvas),
            Span(" start Shipwright  ·  ", fg=p.muted, bg=p.canvas),
            Span("@file", fg=p.accent, bg=p.canvas),
            Span(" attach context  ·  ", fg=p.muted, bg=p.canvas),
            Span("!cmd", fg=p.accent, bg=p.canvas),
            Span(" local shell  ·  ", fg=p.muted, bg=p.canvas),
            Span("/model", fg=p.accent, bg=p.canvas),
            Span(" switch provider", fg=p.muted, bg=p.canvas),
        ])

    # --- SCENE: ACTIVE CODING + LIVE BASH ---
    elif sc == "coding":
        user_prompt("Implement atomic O_EXCL new-file creation in write tool & add stale-hash guard", "14:22")
        blank()
        # Collapsible thinking trace (thinking_delta)
        lines.append([
            Span("  ◌ ", fg=p.accent2, bg=p.canvas),
            Span("Thinking (medium · 1.2s) ", fg=p.muted, bg=p.canvas, italic=True),
            Span("Read ledger already tracks canonical path + blake3 hash; new files bypass prior read via O_CREAT|O_EXCL…", fg=p.muted, bg=p.canvas, dim=True),
        ])
        blank()
        tool_row("✓", p.green, "read", "crates/mocha-tools/src/write.rs (lines 1-142)", "3ms · ledger#14")
        tool_row("✓", p.green, "edit", "crates/mocha-tools/src/write.rs", "+31 -8 · cp-03 · 11ms")
        # Inline compact tinted diff preview
        diff_rows = [
            ("  - ", p.red, p.red_bg, "let mut f = File::create(&canonical)?;"),
            ("  + ", p.green, p.green_bg, "let mut f = OpenOptions::new().write(true).create_new(true).open(&canonical)?;"),
            ("  + ", p.green, p.green_bg, "f.sync_all()?; sync_parent_dir(&canonical)?;"),
        ]
        for pref, fg_c, bg_c, code in diff_rows:
            lines.append([
                Span("  " if c != "espresso" else "▎ ", fg=p.hairline, bg=p.canvas),
                Span(pref, fg=fg_c, bg=bg_c, bold=True),
                Span(code, fg=fg_c, bg=bg_c),
            ])
        blank()
        # Live streaming bash output (tool_output_delta)
        spin = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴"][state.tick % 6] if state.animating else "⠸"
        tool_row(spin, p.accent, "bash", "cargo test -p mocha-tools -- --nocapture", "live · 1.8s · net-off")
        stream_lines = [
            "   Compiling mocha-tools v0.1.0 (/workspace/crates/mocha-tools)",
            "    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.12s",
            "     Running unittests src/lib.rs (target/debug/deps/mocha_tools-8a2f)",
            "test write::tests::creates_brand_new_file_without_prior_read ... ok",
            "test write::tests::refuses_existing_target_without_mutation ... ok",
            "test write::tests::rejects_stale_observation_after_external_edit ... ok",
        ]
        vis = len(stream_lines) if not state.animating else min(len(stream_lines), 3 + (state.tick // 4) % 4)
        for sl in stream_lines[:vis]:
            ok_col = p.green if sl.endswith("... ok") else p.secondary
            lines.append([
                Span("  ┃ " if c != "velvet" else "    │ ", fg=p.accent, bg=p.well),
                Span(sl, fg=ok_col, bg=p.well),
            ])
        blank()
        lines.append([
            Span("  Updated ", fg=p.text, bg=p.canvas),
            Span("write.rs", fg=p.accent, bg=p.canvas, bold=True),
            Span(" to create brand-new targets atomically via ", fg=p.text, bg=p.canvas),
            Span("create_new(true)", fg=p.cyan, bg=p.canvas),
            Span(" + parent-dir fsync.", fg=p.text, bg=p.canvas),
        ])
        lines.append([
            Span("  Existing files still verify canonical path, inode, and blake3 hash against the read ledger.", fg=p.secondary, bg=p.canvas),
        ])
        blank()
        # Evidence receipt footer (FR-005)
        lines.append(split_lr(
            [
                Span("  ", bg=p.canvas),
                Span(" EVIDENCE ", fg=p.badge_fg, bg=p.green, bold=True),
                Span(" 18 passed · 0 failed · write.rs sha:9f4c2b · durable fsync 6ms", fg=p.green, bg=p.green_bg),
            ],
            [Span("ev#09 · 1.8s ", fg=p.muted, bg=p.canvas)],
            w, p.canvas, p.text,
        ))

    # --- SCENE: SHIPWRIGHT /build + EVIDENCE GATE ---
    elif sc == "shipwright":
        user_prompt("/build T-04", "shipwright")
        blank()
        lines.append([
            Span("  ◈ ", fg=p.accent, bg=p.canvas, bold=True),
            Span("Shipwright Stage: ", fg=p.secondary, bg=p.canvas),
            Span("build", fg=p.accent, bg=p.canvas, bold=True),
            Span("  ·  Bound Ticket: ", fg=p.muted, bg=p.canvas),
            Span("T-04 Harness Read Ledger & Flat Tools", fg=p.text, bg=p.canvas, bold=True),
        ])
        blank()
        lines.append([Span("  DONE-WHEN CHECKLIST (docs/tickets/M1/04-read-ledger.md)", fg=p.muted, bg=p.canvas, bold=True)])
        checks = [
            ("✓", p.green, "Red test written first at mocha-tools seam", "ev#05"),
            ("✓", p.green, "Brand-new file write works in 1 call (O_EXCL)", "ev#07"),
            ("✓", p.green, "Stale hash edit refuses with reread hint", "ev#08"),
            ("⚠", p.amber, "Full workspace checks pass AFTER final edit", "pending"),
        ]
        for mark, col, txt, ev in checks:
            lines.append(split_lr(
                [Span(f"  {mark} ", fg=col, bg=p.canvas, bold=True), Span(txt, fg=p.text if mark == "⚠" else p.secondary, bg=p.canvas)],
                [Span(ev + "  ", fg=col if mark == "⚠" else p.muted, bg=p.canvas)],
                w, p.canvas, p.text,
            ))
        blank()
        tool_row("✓", p.green, "edit", "crates/mocha-tools/src/edit.rs (refactor whitespace hint)", "+6 -3 · cp-04 · 9ms")
        blank()
        # Honest Done Gate Warning (FR-025)
        lines.append([
            Span("  ", bg=p.canvas),
            Span(" DONE GATE HELD ", fg=p.badge_fg, bg=p.amber, bold=True),
            Span(" done · not verified — 1 workspace edit occurred after last passing check (ev#08).", fg=p.amber, bg=p.amber_bg),
        ])
        lines.append([
            Span("  Mocha will not advance T-04 to done until ", fg=p.secondary, bg=p.canvas),
            Span("cargo test --workspace", fg=p.text, bg=p.canvas, bold=True),
            Span(" records passing evidence.", fg=p.secondary, bg=p.canvas),
        ])

    # --- SCENE: APPROVAL DOCK + TAINT ---
    elif sc == "approval":
        user_prompt("/ship", "shipwright · irreversible gate")
        blank()
        tool_row("✓", p.green, "bash", "cargo test --workspace && git status --short", "42 passed · 2.3s · ev#12")
        tool_row("✓", p.green, "bash", "git diff --stat main..HEAD", "3 files, +129 -16 · ev#13")
        blank()
        lines.append([
            Span("  Session notice: ", fg=p.amber, bg=p.canvas, bold=True),
            Span("TAINTED", fg=p.badge_fg, bg=p.amber, bold=True),
            Span(" (external file/tool output observed in turn 2 — outbound & ship actions elevated to Ask).", fg=p.secondary, bg=p.canvas),
        ])
        blank()
        lines.append([
            Span("  Ready to push branch ", fg=p.text, bg=p.canvas),
            Span("feat/t04-read-ledger", fg=p.accent, bg=p.canvas, bold=True),
            Span(" and open a draft pull request. Awaiting explicit human confirmation in the dock below.", fg=p.text, bg=p.canvas),
        ])

    # --- SCENE: /diff OVERLAY ---
    elif sc == "diff":
        lines.append(split_lr(
            [
                Span("  DIFF VIEWER ", fg=p.badge_fg, bg=p.accent, bold=True),
                Span("  3 files changed  ", fg=p.text, bg=p.surface, bold=True),
                Span("+129 ", fg=p.green, bg=p.surface, bold=True),
                Span("-16", fg=p.red, bg=p.surface, bold=True),
            ],
            [Span("j/k scroll · Tab file · c copy · Esc close ", fg=p.muted, bg=p.surface)],
            w, p.surface, p.text,
        ))
        lines.append([
            Span("  [1] ", fg=p.accent, bg=p.accent_bg, bold=True),
            Span("ledger.rs +48 -12 ", fg=p.text, bg=p.accent_bg, bold=True),
            Span("   [2] edit.rs +19 -4    [3] tests.rs +62 -0", fg=p.muted, bg=p.canvas),
        ])
        blank()
        lines.append([Span("  @@ -84,7 +84,11 @@ impl ReadLedger {", fg=p.cyan, bg=p.cyan_bg)])
        hunk = [
            ("  84  ", " ", p.muted, p.canvas, "    pub fn verify_fresh(&self, path: &CanonicalPath) -> Result<(), LedgerErr> {"),
            ("  85  ", " ", p.muted, p.canvas, "        let entry = self.entries.get(path).ok_or(LedgerErr::UnreadTarget)?;"),
            ("  86  ", "-", p.red, p.red_bg, "        if entry.mtime != fs::metadata(path)?.modified()? {"),
            ("  86  ", "+", p.green, p.green_bg, "        let meta = fs::metadata(path)?;"),
            ("  87  ", "+", p.green, p.green_bg, "        let current_hash = blake3_file(path)?;"),
            ("  88  ", "+", p.green, p.green_bg, "        if entry.ino != meta.ino() || entry.hash != current_hash {"),
            ("  89  ", "+", p.green, p.green_bg, "            return Err(LedgerErr::StaleObservation { reread_hint: true });"),
            ("  90  ", " ", p.muted, p.canvas, "        }"),
            ("  91  ", " ", p.muted, p.canvas, "        Ok(())"),
            ("  92  ", " ", p.muted, p.canvas, "    }"),
        ]
        for ln, sign, fg_c, bg_c, code in hunk:
            lines.append([
                Span(ln, fg=p.muted, bg=p.canvas),
                Span(f" {sign} ", fg=fg_c, bg=bg_c, bold=(sign != " ")),
                Span(code, fg=fg_c if sign != " " else p.text, bg=bg_c),
            ])

    # --- SCENE: COMPOSER ERGONOMICS (@, !, Queue) ---
    elif sc == "ergonomics":
        # User direct shell escape (!cmd) — visually distinct from agent tools!
        lines.append(split_lr(
            [
                Span("  ! ", fg=p.badge_fg, bg=p.cyan, bold=True),
                Span(" USER SHELL ", fg=p.cyan, bg=p.cyan_bg, bold=True),
                Span(" git status --short", fg=p.text, bg=p.surface, bold=True),
            ],
            [Span("user-initiated · exit 0 · 14ms ", fg=p.muted, bg=p.surface)],
            w, p.surface, p.text,
        ))
        lines.append([Span("    M crates/mocha-tools/src/write.rs", fg=p.amber, bg=p.well)])
        lines.append([Span("    A crates/mocha-tools/src/ledger.rs", fg=p.green, bg=p.well)])
        blank()
        user_prompt("Check @docs/contracts/tools-and-policy.md against @crates/mocha-tools/src/write.rs", "14:26")
        blank()
        lines.append([
            Span("  Comparing ", fg=p.text, bg=p.canvas),
            Span("@tools-and-policy.md", fg=p.accent, bg=p.accent_bg),
            Span(" with ", fg=p.text, bg=p.canvas),
            Span("@write.rs", fg=p.accent, bg=p.accent_bg),
            Span(" — checking symlink escape & redaction-gap rules…", fg=p.secondary, bg=p.canvas),
        ])
        blank()
        # Queued follow-up pill (Tab queue)
        lines.append([
            Span("  QUEUED (1/16) ", fg=p.badge_fg, bg=p.accent2, bold=True),
            Span(" \"After that, run /review on the full diff\"  ", fg=p.text, bg=p.elevated),
            Span("[Ctrl+X cancel]", fg=p.muted, bg=p.elevated),
        ])
        blank()
        # Live @ Mention Fuzzy Picker Popover
        lines.append([Span("  ╭─ @ Workspace Files (respecting .gitignore) ──────────────────────────╮", fg=p.accent, bg=p.canvas)])
        matches = [
            (True, "docs/contracts/tools-and-policy.md", "11.4 KiB"),
            (False, "crates/mocha-tools/src/write.rs", "4.8 KiB"),
            (False, "crates/mocha-tools/src/ledger.rs", "6.2 KiB"),
            (False, "docs/slices/SLICE-004/spec.md", "3.9 KiB"),
        ]
        for sel, path, sz in matches:
            bg_m = p.accent_bg if sel else p.elevated
            fg_m = p.accent if sel else p.text
            lines.append([
                Span("  │ ", fg=p.accent, bg=p.canvas),
                Span("▸ " if sel else "  ", fg=p.accent, bg=bg_m, bold=True),
                Span(f"{path:<46}", fg=fg_m, bg=bg_m, bold=sel),
                Span(f"{sz:>10} ", fg=p.muted, bg=bg_m),
                Span("│", fg=p.accent, bg=p.canvas),
            ])
        lines.append([Span("  ╰──────────────────────────────────────────────────────────────────────╯", fg=p.accent, bg=p.canvas)])

    # --- SCENE: REWIND PREVIEW (Ctrl+Z) ---
    elif sc == "rewind":
        lines.append([
            Span("  ◆ ", fg=p.accent, bg=p.canvas, bold=True),
            Span("Checkpoint Timeline — Shadow Git Recovery (user refs/index untouched)", fg=p.text, bg=p.canvas, bold=True),
        ])
        blank()
        cps = [
            (True, "cp-03", "14:22", "Before edit crates/mocha-tools/src/write.rs", "3 covered files"),
            (False, "cp-02", "14:15", "After red test baseline (T-04)", "2 covered files"),
            (False, "cp-01", "14:04", "Session start clean snapshot", "0 deltas"),
        ]
        for sel, cid, ts, desc, cov in cps:
            bg_c = p.accent_bg if sel else p.surface
            lines.append(split_lr(
                [
                    Span("  ▸ " if sel else "    ", fg=p.accent, bg=bg_c, bold=True),
                    Span(f"{cid} ", fg=p.accent if sel else p.secondary, bg=bg_c, bold=sel),
                    Span(f"{ts}  ", fg=p.muted, bg=bg_c),
                    Span(desc, fg=p.text, bg=bg_c, bold=sel),
                ],
                [Span(cov + " ", fg=p.muted, bg=bg_c)],
                w, bg_c, p.text,
            ))
        blank()
        lines.append([Span("  RECOVERY COVERAGE HONESTY (FR-014)", fg=p.muted, bg=p.canvas, bold=True)])
        lines.append([Span("  ✓ Covered:  write.rs, ledger.rs, edit.rs (atomic workspace restore)", fg=p.green, bg=p.canvas)])
        lines.append([Span("  ○ Excluded: .env, target/, gitignored build artifacts (never copied into shadow repo)", fg=p.amber, bg=p.canvas)])
        lines.append([Span("  ○ External: Remote API/push effects are never undone by local rewind", fg=p.muted, bg=p.canvas)])

    # Pad transcript vertically
    while len(lines) < h:
        lines.append([Span("", bg=p.canvas)])
    return lines[:h]


def build_dock_or_pour(state: DemoState, cols: int) -> List[List[Span]]:
    p = state.palette
    c = state.concept
    rows: List[List[Span]] = []

    if state.scene == "approval":
        # Interactive Approval Dock (FR-011 & FR-025 /ship gate)
        opts = [
            ("y", "Approve once"),
            ("s", "Session grant"),
            ("d", "Inspect diff"),
            ("n", "Deny"),
        ]
        if c in ("velvet", "espresso"):
            rows.append([Span("  ╭─ ⚠ APPROVAL REQUIRED · /ship Irreversible Action · Session Tainted " + "─" * max(0, cols - 72) + "╮", fg=p.amber, bg=p.canvas, bold=True)])
            rows.append([
                Span("  │ ", fg=p.amber, bg=p.canvas),
                Span("Action: ", fg=p.muted, bg=p.elevated),
                Span("git push -u origin feat/t04-read-ledger", fg=p.text, bg=p.elevated, bold=True),
                Span("   Remote: ", fg=p.muted, bg=p.elevated),
                Span("github.com/Fchery87/mocha", fg=p.cyan, bg=p.elevated),
            ])
            opt_spans: List[Span] = [Span("  │ ", fg=p.amber, bg=p.canvas)]
            for idx, (k, lbl) in enumerate(opts):
                sel = (idx == state.dock_choice % len(opts))
                opt_spans.append(Span(f" [{k}] {lbl} ", fg=p.badge_fg if sel else p.text, bg=p.amber if sel else p.surface, bold=sel))
                opt_spans.append(Span("  ", bg=p.canvas))
            rows.append(opt_spans)
            rows.append([Span("  ╰" + "─" * max(0, cols - 5) + "╯", fg=p.amber, bg=p.canvas)])
        else:
            hdr_l = [
                Span(" ⚠ APPROVAL REQUIRED ", fg=p.badge_fg, bg=p.amber, bold=True),
                Span(" /ship irreversible action · ", fg=p.amber, bg=p.amber_bg, bold=True),
                Span("tainted session · network-on push", fg=p.text, bg=p.amber_bg),
            ]
            hdr_r = [Span("Esc deny ", fg=p.amber, bg=p.amber_bg)]
            rows.append(split_lr(hdr_l, hdr_r, cols, p.amber_bg, p.text))
            rows.append([
                Span("  Command: ", fg=p.muted, bg=p.elevated),
                Span("git push -u origin feat/t04-read-ledger", fg=p.text, bg=p.elevated, bold=True),
                Span("   Dest: ", fg=p.muted, bg=p.elevated),
                Span("github.com/Fchery87/mocha", fg=p.cyan, bg=p.elevated),
            ])
            opt_spans = [Span("  ", bg=p.elevated)]
            for idx, (k, lbl) in enumerate(opts):
                sel = (idx == state.dock_choice % len(opts))
                opt_spans.append(Span(f" [{k.upper()}] {lbl} ", fg=p.badge_fg if sel else p.text, bg=p.amber if sel else p.surface, bold=sel))
                opt_spans.append(Span(" ", bg=p.elevated))
            rows.append(opt_spans)
        return rows

    if state.scene == "rewind":
        rows.append(split_lr(
            [
                Span(" ◆ REWIND PREVIEW ", fg=p.badge_fg, bg=p.accent, bold=True),
                Span(" Restore to cp-03 (14:22)? ", fg=p.text, bg=p.elevated, bold=True),
                Span(" [1] Code + Chat ", fg=p.badge_fg, bg=p.accent, bold=True),
                Span(" [2] Code only ", fg=p.text, bg=p.surface),
                Span(" [3] Chat only ", fg=p.text, bg=p.surface),
            ],
            [Span("Enter confirm · Esc cancel ", fg=p.muted, bg=p.elevated)],
            cols, p.elevated, p.text,
        ))
        return rows

    # Live "The Pour" Activity Bar (honest activity, no fabricated percentage!)
    pour_frames = [
        "∙∘●∘∙··",
        "·∙∘●∘∙·",
        "··∙∘●∘∙",
        "···∙∘●∘",
        "∘···∙∘●",
        "●∘···∙∘",
    ]
    wave = pour_frames[state.tick % len(pour_frames)] if state.animating else "∙∘●∘∙··"
    if state.scene == "coding":
        elapsed = f"{1.8 + (state.tick % 30) * 0.1:.1f}s" if state.animating else "1.8s"
        left = [
            Span("  " + wave + " ", fg=p.accent, bg=p.canvas, bold=True),
            Span("Running ", fg=p.secondary, bg=p.canvas),
            Span("cargo test -p mocha-tools", fg=p.text, bg=p.canvas, bold=True),
            Span(f" · {elapsed}", fg=p.muted, bg=p.canvas),
        ]
        right = [Span("Esc interrupt · Tab queue · Ctrl+⏎ interject  ", fg=p.muted, bg=p.canvas)]
        rows.append(split_lr(left, right, cols, p.canvas, p.text))
    elif state.scene == "shipwright":
        rows.append(split_lr(
            [Span("  ○ Idle · Shipwright build gate awaiting verification check", fg=p.amber, bg=p.canvas)],
            [Span("run /verify or cargo test  ", fg=p.muted, bg=p.canvas)],
            cols, p.canvas, p.text,
        ))
    else:
        rows.append([Span("", bg=p.canvas)])
    return rows


def build_composer(state: DemoState, cols: int) -> List[List[Span]]:
    p = state.palette
    c = state.concept
    narrow = cols < 90
    prompt_txt = {
        "welcome": "Ask Mocha anything, or type /workflow to start Shipwright…",
        "coding": "Queue a follow-up (Tab) or interject (Ctrl+Enter)…",
        "shipwright": "Run cargo test --workspace to clear the T-04 done gate",
        "approval": "Waiting on dock confirmation above (y / s / d / n)…",
        "diff": "Viewing diff overlay · Esc to return to composer",
        "ergonomics": "Check @docs/contracts/tools",
        "rewind": "Select rewind scope above (1 / 2 / 3) or Esc to cancel",
    }[state.scene]
    is_placeholder = state.scene not in ("ergonomics", "shipwright")
    cursor = "█" if (state.tick // 5) % 2 == 0 or not state.animating else " "

    if c == "espresso":
        # Approved Hybrid: Velvet-inspired Floating Rounded Composer Card in Espresso tones
        inner = max(10, cols - 6)
        top_border = "  ╭" + "─" * inner + "╮  "
        bot_border = "  ╰" + "─" * inner + "╯  "
        inp_text = prompt_txt[: max(0, inner - 5)]
        pad1 = " " * max(0, inner - len(inp_text) - 4)
        chrome_l = " ◈ build · T-04   auto   sandbox:net-off   sonnet-4 [med]"
        chrome_r = "@file · !sh · ^G editor · ^Z cp "
        if len(chrome_l) + len(chrome_r) > inner:
            chrome_l = " ◈ build·T-04  auto · net-off"
            chrome_r = "^G · ^Z "
        pad2 = " " * max(0, inner - len(chrome_l) - len(chrome_r))
        return [
            [Span(top_border, fg=p.accent if state.scene == "ergonomics" else p.hairline, bg=p.canvas)],
            [
                Span("  │", fg=p.hairline, bg=p.canvas),
                Span(" ❯ ", fg=p.accent, bg=p.surface, bold=True),
                Span(inp_text, fg=p.muted if is_placeholder else p.text, bg=p.surface),
                Span(cursor, fg=p.accent, bg=p.surface),
                Span(pad1, bg=p.surface),
                Span("│  ", fg=p.hairline, bg=p.canvas),
            ],
            [
                Span("  │", fg=p.hairline, bg=p.canvas),
                Span(chrome_l, fg=p.secondary, bg=p.elevated),
                Span(pad2, bg=p.elevated),
                Span(chrome_r, fg=p.muted, bg=p.elevated),
                Span("│  ", fg=p.hairline, bg=p.canvas),
            ],
            [Span(bot_border, fg=p.hairline, bg=p.canvas)],
        ]

    if c == "carbon":
        return [
            [Span("━" * cols, fg=p.accent if state.scene == "ergonomics" else p.hairline, bg=p.canvas)],
            split_lr(
                [
                    Span(" CMD ▸ ", fg=p.badge_fg, bg=p.accent, bold=True),
                    Span(" ", bg=p.elevated),
                    Span(prompt_txt, fg=p.muted if is_placeholder else p.text, bg=p.elevated),
                    Span(cursor, fg=p.accent, bg=p.elevated),
                ],
                [Span(" [ENTER] SEND  [TAB] QUEUE  [^G] $EDITOR ", fg=p.muted, bg=p.elevated) if not narrow else Span("", bg=p.elevated)],
                cols, p.elevated, p.text,
            ),
            split_lr(
                [Span("  THINK:MED │ CACHE:84% │ LEDGER:14 FILES │ CP:3 │ ^T SEARCH", fg=p.muted, bg=p.well)],
                [Span("ESC CANCEL │ ^C×2 EXIT ", fg=p.muted, bg=p.well)],
                cols, p.well, p.text,
            ),
        ]

    # Velvet Noir — Floating Rounded Composer Card with Unified Bottom Chrome
    inner = max(10, cols - 6)
    top_border = "  ╭" + "─" * inner + "╮  "
    bot_border = "  ╰" + "─" * inner + "╯  "
    # Composer input line
    inp_text = prompt_txt[: max(0, inner - 5)]
    pad1 = " " * max(0, inner - len(inp_text) - 4)
    # Unified chrome inside bottom of floating composer
    chrome_l = " ◈ build · T-04   auto · net-off   sonnet-4 [med]"
    chrome_r = "@file · !sh · ^G "
    if len(chrome_l) + len(chrome_r) > inner:
        chrome_l = " ◈ build·T-04  auto · net-off"
        chrome_r = "^G "
    pad2 = " " * max(0, inner - len(chrome_l) - len(chrome_r))
    return [
        [Span(top_border, fg=p.accent2 if state.scene == "ergonomics" else p.hairline, bg=p.canvas)],
        [
            Span("  │", fg=p.hairline, bg=p.canvas),
            Span(" ❯ ", fg=p.accent, bg=p.surface, bold=True),
            Span(inp_text, fg=p.muted if is_placeholder else p.text, bg=p.surface),
            Span(cursor, fg=p.accent, bg=p.surface),
            Span(pad1, bg=p.surface),
            Span("│  ", fg=p.hairline, bg=p.canvas),
        ],
        [
            Span("  │", fg=p.hairline, bg=p.canvas),
            Span(chrome_l, fg=p.secondary, bg=p.elevated),
            Span(pad2, bg=p.elevated),
            Span(chrome_r, fg=p.muted, bg=p.elevated),
            Span("│  ", fg=p.hairline, bg=p.canvas),
        ],
        [Span(bot_border, fg=p.hairline, bg=p.canvas)],
    ]


def build_demo_bar(state: DemoState, cols: int) -> List[Span]:
    p = state.palette
    cname = CONCEPTS[state.concept_idx][1]
    sname = SCENES[state.scene_idx][1]
    left = [
        Span(" PROTOTYPE ", fg=p.badge_fg, bg=p.accent2, bold=True),
        Span(f" {cname} ", fg=p.text, bg=p.well, bold=True),
        Span(f"· {sname} ", fg=p.accent, bg=p.well),
        Span(f"· {state.theme_mode} ", fg=p.muted, bg=p.well),
    ]
    right = [
        Span("[1/2/3] Concept  [←/→] Scene  [t] Theme  [r] Rail  [q] Quit ", fg=p.muted, bg=p.well),
    ]
    return split_lr(left, right, cols, p.well, p.text)


# ---------------------------------------------------------------------------
# Full Frame Assembly
# ---------------------------------------------------------------------------

def render_frame(state: DemoState, cols: int, rows: int) -> str:
    p = state.palette
    cols = max(80, cols)
    rows = max(24, rows)

    top_rows = build_header(state, cols)
    dock_rows = build_dock_or_pour(state, cols)
    comp_rows = build_composer(state, cols)
    demo_row = [build_demo_bar(state, cols)] if state.banner_visible else []

    chrome_h = len(top_rows) + len(dock_rows) + len(comp_rows) + len(demo_row)
    body_h = max(4, rows - chrome_h)

    use_rail = state.show_rail and cols >= 136 and state.scene != "diff"
    rail_w = 36 if use_rail else 0
    main_w = cols - rail_w - (1 if use_rail else 0)

    main_lines = build_transcript(state, main_w, body_h)
    rail_lines = build_rail(state, rail_w, body_h) if use_rail else []

    out_lines: List[str] = []

    for r in demo_row + top_rows:
        out_lines.append(render_spans(r, cols, p.canvas, p.text, state.no_color, state.ascii_mode))

    for i in range(body_h):
        if use_rail:
            left_s = render_spans(main_lines[i], main_w, p.canvas, p.text, state.no_color, state.ascii_mode)
            div = (
                fg_rgb(p.hairline, state.no_color)
                + bg_rgb(p.canvas, state.no_color)
                + glyph("│" if state.concept != "velvet" else " ", state.ascii_mode)
                + RESET
            )
            r_bg = p.surface if state.concept != "velvet" else p.canvas
            right_s = render_spans(rail_lines[i], rail_w, r_bg, p.text, state.no_color, state.ascii_mode)
            out_lines.append(left_s + div + right_s)
        else:
            out_lines.append(render_spans(main_lines[i], cols, p.canvas, p.text, state.no_color, state.ascii_mode))

    for r in dock_rows + comp_rows:
        out_lines.append(render_spans(r, cols, p.canvas, p.text, state.no_color, state.ascii_mode))

    return "\r\n".join(out_lines[:rows])


# ---------------------------------------------------------------------------
# Interactive Terminal Loop
# ---------------------------------------------------------------------------

def run_interactive(initial_concept: int = 0) -> None:
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print("Not a TTY. Run with --snapshot to render static frames.", file=sys.stderr)
        sys.exit(1)

    state = DemoState(concept_idx=initial_concept)
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    resized = True

    def on_winch(_sig, _frame):
        nonlocal resized
        resized = True

    signal.signal(signal.SIGWINCH, on_winch)

    try:
        tty.setraw(fd)
        # Enter alternate screen + hide cursor
        sys.stdout.write("\x1b[?1049h\x1b[?25l")
        sys.stdout.flush()

        themes = ["dark", "light", "no_color", "ascii"]
        last_tick = time.monotonic()

        while True:
            now = time.monotonic()
            if state.animating and now - last_tick >= 0.16:
                state.tick += 1
                last_tick = now
                resized = True

            if resized:
                sz = shutil.get_terminal_size((120, 36))
                frame = render_frame(state, sz.columns, sz.lines)
                sys.stdout.write("\x1b[H" + frame)
                sys.stdout.flush()
                resized = False

            rlist, _, _ = select.select([sys.stdin], [], [], 0.08)
            if not rlist:
                continue

            ch = os.read(fd, 8)
            if not ch:
                break

            if ch in (b"q", b"Q", b"\x03"):
                break
            elif ch == b"1":
                state.concept_idx = 0
            elif ch == b"2":
                state.concept_idx = 1
            elif ch == b"3":
                state.concept_idx = 2
            elif ch in (b"\x1b[C", b"l", b"n"):
                state.scene_idx = (state.scene_idx + 1) % len(SCENES)
            elif ch in (b"\x1b[D", b"h", b"p"):
                state.scene_idx = (state.scene_idx - 1) % len(SCENES)
            elif ch in (b"t", b"T"):
                idx = (themes.index(state.theme_mode) + 1) % len(themes)
                state.theme_mode = themes[idx]
            elif ch in (b"r", b"R", b"\x1br"):
                state.show_rail = not state.show_rail
            elif ch == b" ":
                state.animating = not state.animating
            elif ch in (b"b", b"B"):
                state.banner_visible = not state.banner_visible
            elif ch in (b"\t", b"\x1b[B", b"j") and state.scene == "approval":
                state.dock_choice = (state.dock_choice + 1) % 4
            elif ch in (b"\x1b[A", b"k") and state.scene == "approval":
                state.dock_choice = (state.dock_choice - 1) % 4
            elif ch == b"w":
                state.scene_idx = 1
            elif ch == b"c":
                state.scene_idx = 0
            elif ch == b"s":
                state.scene_idx = 2
            elif ch == b"a":
                state.scene_idx = 3
            elif ch == b"d":
                state.scene_idx = 4
            elif ch == b"e":
                state.scene_idx = 5
            elif ch == b"z":
                state.scene_idx = 6

            resized = True
    finally:
        # Restore cursor + exit alternate screen + restore terminal mode
        sys.stdout.write("\x1b[?25h\x1b[?1049l" + RESET)
        sys.stdout.flush()
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def main() -> None:
    parser = argparse.ArgumentParser(description="Mocha AAA TUI Design Prototype Explorer")
    parser.add_argument("--concept", type=int, choices=[1, 2, 3], default=1, help="Initial concept (1-3)")
    parser.add_argument("--scene", choices=[s[0] for s in SCENES], default="coding", help="Initial scene")
    parser.add_argument("--theme", choices=["dark", "light", "no_color", "ascii"], default="dark")
    parser.add_argument("--snapshot", action="store_true", help="Render one frame to stdout and exit")
    parser.add_argument("--cols", type=int, default=144)
    parser.add_argument("--rows", type=int, default=36)
    args = parser.parse_args()

    if args.snapshot:
        st = DemoState(
            concept_idx=args.concept - 1,
            scene_idx=[s[0] for s in SCENES].index(args.scene),
            theme_mode=args.theme,
            animating=False,
        )
        print(render_frame(st, args.cols, args.rows).replace("\r\n", "\n"))
        return

    run_interactive(args.concept - 1)


if __name__ == "__main__":
    main()
