"""Module 11 lessons: secondary dominants, the diminished seventh,
meter and harmony.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/11-secondary-dominants/scenes.py SecondaryDominants -w -l
"""

from manimlib import (
    DOWN,
    Line,
    UP,
    Arrow,
    FadeIn,
    FadeOut,
    Scene,
    Text,
    VGroup,
    Write,
)

import numpy as np

from theoria.audio import add_chord_sequence_sound, add_pitches_sound
from theoria.notation.staff import grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, ORANGE, RED

MAJORS = ("C", "G", "D", "A", "E", "B", "F#/Gb", "Db", "Ab", "Eb", "Bb", "F")
CIRCLE_CENTER = np.array([0.0, -0.5, 0.0])
# the four keys one dim7 resolves into, a minor third apart on the ring
DIM7_DOORS = (0, 3, 9, 6)  # C, A, Eb, F#/Gb


def _ring(names, radius, font_size, center=CIRCLE_CENTER):
    from manimlib import PI, TAU

    ring = VGroup()
    for i, name in enumerate(names):
        angle = PI / 2 - i * TAU / 12
        position = center + radius * np.array([np.cos(angle), np.sin(angle), 0.0])
        label = Text(name, font_size=font_size)
        label.move_to(position)
        ring.add(label)
    return ring


def _grand(scene, n_slots):
    staves, xs = grand_staff_for(n_slots)
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(
        Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
    )
    return staves, xs


def _chord(scene, staves, pitches, x, label_text, duration=1.1, label_size=22):
    heads, extras = place_satb(staves, pitches, x)
    label = Text(label_text, font_size=label_size)
    label.move_to(staves["bass"].point_for(x + 0.7, -6))
    add_pitches_sound(scene, list(pitches), duration=duration)
    scene.play(
        FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
        FadeIn(label),
        run_time=0.8,
    )
    return heads


# realize_phrase — verified against the rules
V_OF_II = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("V/ii", ("A2", "E4", "A4", "C#5")),
    ("ii", ("D3", "F4", "A4", "D5")),
    ("V", ("G3", "G4", "B4", "D5")),
    ("I", ("C4", "G4", "C5", "E5")),
)
V7_OF_V = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("V7/V", ("D3", "D4", "F#4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)


class SecondaryDominants(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Secondary dominants", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 10)

        # {[2]} Checkpoint: V of ii — the artificial leading tone rises
        chords = {}
        for (label_text, pitches), x in zip(V_OF_II, xs[:5]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        lt_arrow = Arrow(
            chords[xs[1]]["C#5"].get_center(),
            chords[xs[2]]["D5"].get_center(),
            buff=0.2,
            fill_color=ORANGE,
        )
        lt_caption = Text(
            "C sharp: an artificial leading tone — it rises to ii",
            font_size=24,
            color=ORANGE,
        )
        lt_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[1]]["C#5"].animate.set_color(ORANGE),
            FadeIn(lt_arrow),
            FadeIn(lt_caption),
        )
        self.wait(1.4)

        # {[3]} Checkpoint: with a seventh — both duties at once
        self.play(FadeOut(lt_caption))
        for (label_text, pitches), x in zip(V7_OF_V, xs[6:10]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        duties = VGroup(
            Arrow(chords[xs[7]]["F#4"].get_center(), chords[xs[8]]["G4"].get_center(), buff=0.2, fill_color=ORANGE),
            Arrow(chords[xs[7]]["C5"].get_center(), chords[xs[8]]["B4"].get_center(), buff=0.2, fill_color=BLUE),
        )
        duties_caption = Text(
            "V7 of V: the leading tone rises, the seventh falls",
            font_size=24,
        )
        duties_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[7]]["F#4"].animate.set_color(ORANGE),
            chords[xs[7]]["C5"].animate.set_color(BLUE),
            FadeIn(duties, lag_ratio=0.3),
            FadeIn(duties_caption),
        )
        self.wait(1.4)

        # {[4]} Checkpoint: the guidelines
        self.play(FadeOut(duties_caption))
        closing = Text(
            "it stands where its target could stand — and it is a spice, not a diet",
            font_size=23,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in V7_OF_V], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(3.5)


# realize_phrase — verified against the rules
DIM7_MAJOR = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("vii°7", ("B2", "F4", "A-4", "D5")),
    ("I", ("C3", "E4", "G4", "C5")),
)
DIM7_MINOR = (
    ("i", ("A2", "E4", "A4", "C5")),
    ("iv", ("D3", "D4", "A4", "F5")),
    ("vii°7", ("G#2", "D4", "B4", "F5")),
    ("i", ("A2", "C4", "A4", "E5")),
)


class DiminishedSeventh(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The diminished seventh", font_size=40).to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: the sound at the circle's center
        majors = _ring(MAJORS, 2.6, 28)
        majors.set_color(MUTED)
        self.play(FadeIn(majors, lag_ratio=0.06), run_time=1.6)
        vagrant_label = Text("B°7", font_size=40, color=ORANGE)
        vagrant_label.move_to(CIRCLE_CENTER)
        add_pitches_sound(self, ["B2", "D4", "F4", "A-4"], duration=2.2)
        self.play(FadeIn(vagrant_label, scale=0.7))
        vagrant = Text(
            "three minor thirds — at home nowhere, welcome everywhere",
            font_size=24,
            color=ORANGE,
        )
        vagrant.to_edge(DOWN, buff=0.35)
        self.play(FadeIn(vagrant))
        self.wait(1.5)

        # {[3]} Checkpoint: equally near to four keys — a promise
        doors = VGroup(
            *(
                Arrow(
                    vagrant_label.get_center(),
                    majors[i].get_center(),
                    buff=0.5,
                    fill_color=ORANGE,
                )
                for i in DIM7_DOORS
            )
        )
        promise = Text(
            "its equal thirds put it at the circle's center — four keys, equally near",
            font_size=23,
        )
        promise.to_edge(DOWN, buff=0.35)
        self.play(
            *(majors[i].animate.set_color(INK) for i in DIM7_DOORS),
            FadeIn(doors, lag_ratio=0.2),
            FadeOut(vagrant),
            FadeIn(promise),
        )
        self.wait(1.8)
        self.play(
            FadeOut(promise),
            FadeOut(doors),
            FadeOut(vagrant_label),
            FadeOut(majors),
        )
        staves, xs = _grand(self, 9)

        # {[4]} Checkpoint: in major — free entry, dutiful exit
        chords = {}
        for (label_text, pitches), x in zip(DIM7_MAJOR, xs[:4]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        exit_arrows = VGroup(
            Arrow(chords[xs[2]]["A-4"].get_center(), chords[xs[3]]["G4"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(chords[xs[2]]["B2"].get_center(), chords[xs[3]]["C3"].get_center(), buff=0.2, fill_color=ORANGE),
        )
        major_caption = Text(
            "no preparation needed — but on leaving, every duty holds",
            font_size=24,
        )
        major_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["A-4"].animate.set_color(BLUE),
            chords[xs[2]]["B2"].animate.set_color(ORANGE),
            FadeIn(exit_arrows, lag_ratio=0.3),
            FadeIn(major_caption),
        )
        self.wait(1.4)

        # {[5]} Checkpoint: in minor — the same vagrant
        self.play(FadeOut(major_caption))
        for (label_text, pitches), x in zip(DIM7_MINOR, xs[5:9]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        minor_arrows = VGroup(
            Arrow(chords[xs[7]]["F5"].get_center(), chords[xs[8]]["E5"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(chords[xs[7]]["G#2"].get_center(), chords[xs[8]]["A2"].get_center(), buff=0.2, fill_color=ORANGE),
        )
        minor_caption = Text(
            "in minor the same: F falls, G sharp rises — both pulled home",
            font_size=24,
        )
        minor_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[7]]["F5"].animate.set_color(BLUE),
            chords[xs[7]]["G#2"].animate.set_color(ORANGE),
            FadeIn(minor_arrows, lag_ratio=0.3),
            FadeIn(minor_caption),
        )
        self.wait(1.4)

        # {[6]} Checkpoint: the promise — the vehicle for far journeys
        self.play(FadeOut(minor_caption))
        closing = Text(
            "remember its symmetry: when we travel far, this chord is the vehicle",
            font_size=23,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in DIM7_MINOR], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(3.5)


# realize_phrase([1, 6, 4, 5, (1, "6/4"), 5, 1], "C") — verified
METER_PHRASE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vi", ("A2", "E4", "A4", "C5")),
    ("IV", ("F2", "F4", "A4", "C5")),
    ("V", ("G2", "D4", "G4", "B4")),
    ("I6/4", ("G2", "E4", "G4", "C5")),
    ("V", ("G2", "D4", "G4", "B4")),
    ("I", ("C3", "C4", "G4", "E5")),
)
# realize_phrase([1, 4, 4, 5], "C") — the limping counterexample
LIMP = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
)


def _barline(staves, x, color=MUTED):
    bottom = staves["bass"].point_for(x, 0)
    top = staves["treble"].point_for(x, 8)
    return Line(bottom, top, stroke_width=2.2, stroke_color=color)


class MeterAndHarmony(Scene):
    def construct(self):
        # {[1]} Checkpoint: title, staves, and barlines — two chords to the bar
        title = Text("Meter and harmony", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 8)
        pair_gap = (xs[1] - xs[0]) / 2
        barlines = VGroup(
            *(_barline(staves, xs[i] + pair_gap + 0.6) for i in (1, 3, 5))
        )
        self.play(FadeIn(barlines, lag_ratio=0.2))
        intro = Text("two chords to the bar — the barline becomes a force", font_size=24)
        intro.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(intro))
        self.wait(0.8)

        # {[2]} Checkpoint: the harmony changes across the barline
        self.play(FadeOut(intro))
        chords = {}
        slots = (xs[0], xs[1], xs[2], xs[3], xs[4], xs[5], xs[6])
        for (label_text, pitches), x in zip(METER_PHRASE, slots):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        across = Text(
            "the harmony changes across the barline — arrival on the strong beat",
            font_size=23,
            color=BLUE,
        )
        across.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(across))
        self.wait(1.3)

        # {[3]} Checkpoint: the six-four takes the strong beat
        self.play(FadeOut(across))
        strong = Text("the six-four takes the strong beat", font_size=24, color=HIGHLIGHT)
        strong.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            *(head.animate.set_color(HIGHLIGHT) for head in chords[xs[4]].values()),
            FadeIn(strong),
        )
        self.wait(1.3)

        # {[4]} Checkpoint: the limping bar — weak into strong
        self.play(
            FadeOut(strong),
            *(
                FadeOut(VGroup(*chords[x].values()))
                for x in slots
            ),
        )
        limp_chords = {}
        for (label_text, pitches), x in zip(LIMP, xs[2:6]):
            limp_chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        for head in limp_chords[xs[3]].values():
            head.set_color(RED)
        for head in limp_chords[xs[4]].values():
            head.set_color(RED)
        limp_caption = Text(
            "the same chord from weak into strong: the bar limps",
            font_size=24,
            color=RED,
        )
        limp_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in LIMP], chord_duration=1.0)
        self.play(FadeIn(limp_caption))
        self.wait(3.0)

        # {[5]} Checkpoint: closing rule
        self.play(FadeOut(limp_caption))
        closing = Text("the barline is a doorway: arrive through it", font_size=26)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(closing))
        self.wait(1.5)
