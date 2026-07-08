"""Module 01, lesson: the overtone series and the kinship of tones.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/01-sound-and-overtones/scenes.py OvertoneSeries -w -l
"""

from manimlib import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    FadeIn,
    FadeOut,
    Scene,
    Text,
    VGroup,
    Write,
)

from theoria.audio import add_pitches_sound, add_sequence_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import NamedNotehead, SmuflGlyph
from theoria.notation.staff import Staff
from theoria.theme import HIGHLIGHT, INK, MUTED

# partial number, pitch, staff ("bass" reference G2 / "treble" reference E4)
PARTIALS = (
    (1, "C2", "bass"),
    (2, "C3", "bass"),
    (3, "G3", "bass"),
    (4, "C4", "treble"),
    (5, "E4", "treble"),
    (6, "G4", "treble"),
    (7, "B-4", "treble"),  # audibly flat: notation is an approximation
    (8, "C5", "treble"),
    (9, "D5", "treble"),
    (10, "E5", "treble"),
)
REFERENCE = {"bass": "G2", "treble": "E4"}
SS = 0.28  # staff space for both staves


def _slot_x(partial: int) -> float:
    return 6.0 + (partial - 1) * 2.6


class OvertoneSeries(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the fundamental alone
        title = Text("A tone is a chord in miniature", font_size=40).to_edge(UP)
        self.play(Write(title))

        treble = Staff(width_ss=32, staff_space=SS)
        treble.center()
        treble.shift(UP * 1.5)
        bass = Staff(width_ss=32, staff_space=SS)
        bass.center()
        bass.shift(DOWN * 0.3)
        staves = {"bass": bass, "treble": treble}
        self.play(Write(treble.lines), Write(bass.lines))
        treble_clef = treble.clef("gClef")
        bass_clef = bass.clef("fClef")
        self.play(Write(treble_clef), Write(bass_clef))

        heads: dict[int, NamedNotehead] = {}
        numbers: dict[int, Text] = {}
        extras: dict[int, VGroup] = {}
        for partial, pitch, staff_name in PARTIALS:
            staff = staves[staff_name]
            step = diatonic_steps_from(pitch, REFERENCE[staff_name])
            x = _slot_x(partial)
            color = MUTED if partial == 7 else None
            head = NamedNotehead(
                pitch[0],
                staff_space=SS,
                **({"color": color} if color else {}),
            )
            staff.place(head, x, step)
            group = VGroup(staff.ledger_lines(x, step, color=color or "#FFFFFF"))
            if "-" in pitch:  # flat sign before the head
                flat = SmuflGlyph("accidentalFlat", staff_space=SS, color=color)
                staff.place(flat, x - 1.3, step)
                group.add(flat)
            number = Text(str(partial), font_size=22)
            # one shared number row below the bass staff, whichever staff the
            # partial sits on
            number.move_to(bass.point_for(x + 0.6, -7))
            heads[partial], numbers[partial], extras[partial] = head, number, group

        fundamental = VGroup(heads[1], numbers[1], extras[1])
        add_pitches_sound(self, ["C2"], duration=2.0)
        self.play(FadeIn(fundamental, scale=0.8))
        self.wait(1.2)

        # {[2]} Checkpoint: the overtone series rises above the fundamental
        for partial, pitch, _ in PARTIALS[1:]:
            add_pitches_sound(self, [pitch], duration=1.0, qpm=120)
            self.play(
                FadeIn(VGroup(heads[partial], numbers[partial], extras[partial]), scale=0.8),
                run_time=0.5,
            )
        self.wait(0.8)

        # {[3]} Checkpoint: the first new tone is G, the fifth
        add_pitches_sound(self, ["C3", "G3"], duration=2.0)
        self.play(
            heads[3].animate.set_color(HIGHLIGHT),
            heads[6].animate.set_color(HIGHLIGHT),
        )
        self.wait(0.8)

        # {[4]} Checkpoint: every tone points two ways -- G <- C -> F
        diagram_y = DOWN * 2.7
        c_head = NamedNotehead("C", staff_space=0.55)
        c_head.move_to(diagram_y)
        g_head = NamedNotehead("G", staff_space=0.55, color=HIGHLIGHT)
        g_head.move_to(diagram_y + LEFT * 3.2)
        f_head = NamedNotehead("F", staff_space=0.55, color=HIGHLIGHT)
        f_head.move_to(diagram_y + RIGHT * 3.2)
        to_g = Arrow(c_head.get_center(), g_head.get_center(), buff=0.55, fill_color=INK)
        to_f = Arrow(c_head.get_center(), f_head.get_center(), buff=0.55, fill_color=INK)
        g_caption = Text("its overtone", font_size=24).next_to(g_head, DOWN, buff=0.35)
        f_caption = Text("its origin", font_size=24).next_to(f_head, DOWN, buff=0.35)
        kinship = VGroup(c_head, g_head, f_head, to_g, to_f, g_caption, f_caption)
        add_pitches_sound(self, ["C4"], duration=1.5)
        self.play(FadeIn(c_head, scale=0.8))
        add_pitches_sound(self, ["C3", "G3"], duration=1.5)
        self.play(
            FadeIn(to_g), FadeIn(g_head, scale=0.8), FadeIn(g_caption), run_time=0.9
        )
        add_pitches_sound(self, ["F2", "C3"], duration=1.5)
        self.play(
            FadeIn(to_f), FadeIn(f_head, scale=0.8), FadeIn(f_caption), run_time=0.9
        )
        self.wait(1.2)

        # {[5]} Checkpoint: overtones of F, C, G give the C major scale
        series_block = VGroup(
            treble,
            bass,
            treble_clef,
            bass_clef,
            *heads.values(),
            *numbers.values(),
            *extras.values(),
        )
        self.play(FadeOut(kinship), FadeOut(series_block))
        columns = VGroup()
        triads = {"F": ("F3", "A3", "C4"), "C": ("C4", "E4", "G4"), "G": ("G3", "B3", "D4")}
        for root, tones in (("F", "FAC"), ("C", "CEG"), ("G", "GBD")):
            row = VGroup(
                *(NamedNotehead(t, staff_space=0.34) for t in tones)
            ).arrange(RIGHT, buff=0.25)
            label = Text(f"on {root}", font_size=22)
            column = VGroup(label, row).arrange(DOWN, buff=0.3)
            columns.add(column)
        columns.arrange(RIGHT, buff=1.1)
        columns.move_to(DOWN * 0.2)
        for root, column in zip(("F", "C", "G"), columns):
            add_pitches_sound(self, list(triads[root]), duration=1.2)
            self.play(FadeIn(column, scale=0.9), run_time=0.7)
        self.wait(0.3)

        scale_row = VGroup(
            *(NamedNotehead(letter, staff_space=0.4) for letter in "CDEFGAB")
        ).arrange(RIGHT, buff=0.35)
        scale_label = Text("the C major scale", font_size=26)
        scale = VGroup(scale_row, scale_label).arrange(DOWN, buff=0.35)
        scale.move_to(DOWN * 2.4)
        add_sequence_sound(
            self, ["C4", "D4", "E4", "F4", "G4", "A4", "B4"], note_duration=0.5, qpm=60
        )
        self.play(FadeIn(scale, lag_ratio=0.15), run_time=3.5)
        self.wait(2.0)
