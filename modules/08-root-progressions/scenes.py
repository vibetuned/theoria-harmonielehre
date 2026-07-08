"""Module 08 lessons: root progressions, no-band connections, plan design.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/08-root-progressions/scenes.py RootProgressions -w -l
"""

from manimlib import (
    DOWN,
    UP,
    Arrow,
    FadeIn,
    FadeOut,
    Scene,
    Text,
    VGroup,
    Write,
)

from theoria.audio import add_chord_sequence_sound, add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead
from theoria.notation.staff import Staff, grand_staff, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, MUTED, ORANGE, RED


def _grand(scene):
    staves = grand_staff()
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(
        Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
    )
    return staves


def _chord(scene, staves, pitches, x, label_text, sound=True, duration=1.2):
    heads, extras = place_satb(staves, pitches, x)
    label = Text(label_text, font_size=26)
    label.move_to(staves["bass"].point_for(x + 0.7, -6))
    if sound:
        add_pitches_sound(scene, list(pitches), duration=duration)
    scene.play(
        FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
        FadeIn(label),
        run_time=0.9,
    )
    return heads, VGroup(extras, label)


def _triad(staff, pitches, x):
    """Stacked plain noteheads + ledgers on a single staff."""
    heads = {}
    group = VGroup()
    for pitch in pitches:
        step = diatonic_steps_from(pitch)
        group.add(staff.ledger_lines(x, step))
        head = Notehead("half", staff_space=staff.staff_space)
        staff.place(head, x, step)
        heads[pitch] = head
        group.add(head)
    return heads, group


# pair, classification, color, explanation
PAIRS = (
    (("C4", "E4", "G4"), ("F4", "A4", "C5"), "I", "IV", "ascending", BLUE,
     "the root leaps a fourth up — the new chord conquers the old"),
    (("C4", "E4", "G4"), ("G3", "B3", "D4"), "I", "V", "descending", ORANGE,
     "the root falls a fourth — the new chord was inside the old"),
    (("C4", "E4", "G4"), ("D4", "F4", "A4"), "I", "ii", "step", HIGHLIGHT,
     "roots a second apart — nothing shared"),
)


class RootProgressions(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Strong and weak progressions", font_size=40).to_edge(UP)
        self.play(Write(title))
        staff = Staff(width_ss=32, staff_space=0.3)
        staff.center()
        staff.shift(UP * 0.6)
        self.play(Write(staff.lines))
        self.play(Write(staff.clef("gClef")))

        # {[2]} Checkpoint: three kinds of root motion, heard and judged
        caption = None
        for i, (from_p, to_p, from_l, to_l, kind, color, why) in enumerate(PAIRS):
            x = 5.0 + i * 10.5
            from_heads, from_group = _triad(staff, from_p, x)
            to_heads, to_group = _triad(staff, to_p, x + 4.5)
            labels = VGroup(
                Text(from_l, font_size=24).move_to(staff.point_for(x + 0.6, -7)),
                Text(to_l, font_size=24).move_to(staff.point_for(x + 5.1, -7)),
            )
            kind_label = Text(kind, font_size=22, color=color)
            kind_label.move_to(staff.point_for(x + 2.8, 12))
            root_arrow = Arrow(
                from_heads[from_p[0]].get_center(),
                to_heads[to_p[0]].get_center(),
                buff=0.2,
                fill_color=color,
            )
            add_chord_sequence_sound(
                self, [list(from_p), list(to_p)], chord_duration=0.9
            )
            self.play(
                FadeIn(VGroup(from_group, to_group), lag_ratio=0.1, scale=0.85),
                FadeIn(labels),
                run_time=0.8,
            )
            self.play(FadeIn(root_arrow), FadeIn(kind_label), run_time=0.5)
            if caption:
                self.play(FadeOut(caption), run_time=0.3)
            caption = Text(why, font_size=24, color=color)
            caption.next_to(staff.lines, DOWN, buff=2.2)
            self.play(FadeIn(caption))
            self.wait(1.2)

        # {[3]} Checkpoint: the advice
        self.play(FadeOut(caption))
        advice = Text(
            "ascend freely — step boldly — embed the descents — never be monotonous",
            font_size=24,
        )
        advice.next_to(staff.lines, DOWN, buff=2.2)
        self.play(FadeIn(advice))
        self.wait(2.0)


# realize_phrase([1, 4, 5, 1], "C") — verified against the rules
NB_PHRASE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)


class NoBandConnection(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the phrase up to IV
        title = Text("No common tone: contrary motion", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)
        chords = {}
        for (label_text, pitches), x in zip(NB_PHRASE[:2], (6.0, 13.0)):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        caption = Text(
            "IV to V: no shared tone — nothing to hold", font_size=26
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(caption))
        self.wait(0.8)

        # {[2]} Checkpoint: the bass rises, the upper voices fall
        chords[20.0], _ = _chord(self, staves, NB_PHRASE[2][1], 20.0, "V", duration=1.2)
        self.play(FadeOut(caption))
        method = Text(
            "the bass rises — every upper voice falls, shortest way",
            font_size=26,
            color=BLUE,
        )
        method.next_to(staves["bass"].lines, DOWN, buff=1.2)
        bass_arrow = Arrow(
            chords[13.0]["F3"].get_center(),
            chords[20.0]["G3"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        upper_arrows = VGroup(
            *(
                Arrow(
                    chords[13.0][src].get_center(),
                    chords[20.0][dst].get_center(),
                    buff=0.2,
                    fill_color=BLUE,
                )
                for src, dst in (("F4", "D4"), ("A4", "G4"), ("C5", "B4"))
            )
        )
        self.play(
            FadeIn(bass_arrow),
            FadeIn(upper_arrows, lag_ratio=0.2),
            FadeIn(method),
        )
        self.wait(1.5)

        # {[3]} Checkpoint: the wrong way — following the bass
        self.play(FadeOut(method))
        wrong_heads, wrong_extras = place_satb(
            staves, ("G3", "G4", "B4", "D5"), 28.0
        )
        wrong_label = Text("not this", font_size=24, color=RED)
        wrong_label.move_to(staves["bass"].point_for(28.5, -6))
        for head in wrong_heads.values():
            head.set_color(RED)
        wrong_arrows = VGroup(
            *(
                Arrow(
                    chords[13.0][src].get_center(),
                    wrong_heads[dst].get_center(),
                    buff=0.2,
                    fill_color=RED,
                )
                for src, dst in (
                    ("F3", "G3"),
                    ("F4", "G4"),
                    ("A4", "B4"),
                    ("C5", "D5"),
                )
            )
        )
        warning = Text(
            "following the bass: parallel octaves and fifths", font_size=26, color=RED
        )
        warning.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_pitches_sound(self, ["G3", "G4", "B4", "D5"], duration=1.2)
        self.play(
            FadeIn(VGroup(wrong_extras, *wrong_heads.values()), lag_ratio=0.15),
            FadeIn(wrong_arrows, lag_ratio=0.2),
            FadeIn(wrong_label),
            FadeIn(warning),
        )
        self.wait(1.5)

        # {[4]} Checkpoint: the method, heard whole
        self.play(FadeOut(warning))
        closing = Text("contrary to the bass, shortest way", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in NB_PHRASE], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(3.8)


# realize_phrase([1, 5, 6, 4, 5, 1], "C") — verified against the rules
DESIGN = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("V", ("G2", "D4", "G4", "B4")),
    ("vi", ("A2", "C4", "E4", "A4")),
    ("IV", ("F2", "C4", "F4", "A4")),
    ("V", ("G2", "B3", "D4", "G4")),
    ("I", ("C3", "C4", "E4", "G4")),
)
TRANSITIONS = (
    ("descending", ORANGE),
    ("step", HIGHLIGHT),
    ("ascending", BLUE),
    ("step", HIGHLIGHT),
    ("ascending", BLUE),
)


class DesignYourPlan(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Design your own phrase", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, DESIGN_X = grand_staff_for(len(DESIGN))
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the plan designed degree by degree, each judged
        labels = VGroup()
        tags = VGroup()
        for i, ((label_text, _), x) in enumerate(zip(DESIGN, DESIGN_X)):
            label = Text(label_text, font_size=28)
            label.move_to(staves["bass"].point_for(x + 0.7, -6))
            labels.add(label)
            if i == 0:
                self.play(FadeIn(label), run_time=0.5)
                continue
            kind, color = TRANSITIONS[i - 1]
            tag = Text(kind, font_size=16, color=color)
            tag.move_to(
                (labels[i - 1].get_center() + label.get_center()) / 2 + DOWN * 0.45
            )
            tags.add(tag)
            self.play(FadeIn(label), FadeIn(tag), run_time=0.55)
        judged = Text(
            "varied, mostly rising, closing strong", font_size=26
        )
        judged.next_to(staves["bass"].lines, DOWN, buff=1.9)
        self.play(FadeIn(judged))
        self.wait(1.2)

        # {[3]} Checkpoint: the design realized in four parts
        self.play(FadeOut(judged))
        for (label_text, pitches), x in zip(DESIGN, DESIGN_X):
            heads, extras = place_satb(staves, pitches, x)
            add_pitches_sound(self, list(pitches), duration=1.0)
            self.play(
                FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
                run_time=0.7,
            )
        self.wait(0.6)

        # {[4]} Checkpoint: your turn
        closing = Text(
            "every law you know — in a phrase you design yourself", font_size=26
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.9)
        add_chord_sequence_sound(
            self, [list(p) for _, p in DESIGN], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(5.5)
