"""Module 12 lessons: modulation to the third and fourth circles; the
diminished seventh as vehicle.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/12-modulation-2/scenes.py FartherJourneys -w -l
"""

import numpy as np
from manimlib import (
    DOWN,
    PI,
    TAU,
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
from theoria.notation.staff import grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, ORANGE

MAJORS = ("C", "G", "D", "A", "E", "B", "F#/Gb", "Db", "Ab", "Eb", "Bb", "F")
CIRCLE_CENTER = np.array([0.0, -0.5, 0.0])


def _ring(names, radius, font_size, center=CIRCLE_CENTER):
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


class FartherJourneys(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the circle
        title = Text("Farther journeys", font_size=40).to_edge(UP)
        self.play(Write(title))
        majors = _ring(MAJORS, 2.6, 30)
        self.play(FadeIn(majors, lag_ratio=0.06), run_time=2.0)

        # {[2]} Checkpoint: three and four circles, both directions
        c_node = majors[0]
        targets = ((3, BLUE), (4, BLUE), (9, ORANGE), (8, ORANGE))
        arrows = VGroup(
            *(
                Arrow(
                    c_node.get_center(),
                    majors[index].get_center(),
                    buff=0.35,
                    fill_color=color,
                )
                for index, color in targets
            )
        )
        caption = Text(
            "up three to A, four to E — down three to Eb, four to Ab",
            font_size=24,
        )
        caption.to_edge(DOWN, buff=0.35)
        add_pitches_sound(self, ["C4"], duration=0.8)
        self.play(
            c_node.animate.set_color(INK).scale(1.25),
            *(majors[i].animate.set_color(c) for i, c in targets),
            FadeIn(arrows, lag_ratio=0.2),
            FadeIn(caption),
        )
        self.wait(1.5)

        # {[3]} Checkpoint: why not two? later, by way of stations
        self.play(FadeOut(caption))
        two_caption = Text(
            "and two? a harder journey than three — it comes later, by way of stations",
            font_size=23,
            color=MUTED,
        )
        two_caption.to_edge(DOWN, buff=0.35)
        self.play(majors[2].animate.set_color(MUTED).scale(1.15), FadeIn(two_caption))
        self.wait(1.6)

        # {[4]} Checkpoint: the method — one strong foreign chord
        self.play(FadeOut(two_caption))
        closing = Text(
            "one strong foreign chord makes the far key near: V7 or vii°7 of the goal",
            font_size=23,
        )
        closing.to_edge(DOWN, buff=0.35)
        self.play(FadeIn(closing))
        self.wait(2.0)


# realize_modulation([("C", [1, 6]), ("A", [(5,"7"), 1, 4, 5, 1])]) — verified
TO_A = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vi", ("A2", "E4", "A4", "C5")),
    ("A: V7", ("E2", "E4", "G#4", "D5")),
    ("I", ("A2", "E4", "A4", "C#5")),
    ("IV", ("D3", "D4", "A4", "F#5")),
    ("V", ("E3", "B3", "G#4", "E5")),
    ("I", ("A3", "C#4", "A4", "E5")),
)


class ThirdCircleUp(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Three circles up: C to A major", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(TO_A))

        # {[2]} Checkpoint: the door — vi, the shadow of the goal
        chords = {}
        for (label_text, pitches), x in zip(TO_A[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        door = Text(
            "the door: vi — the same tones as A minor, the goal's shadow",
            font_size=24,
            color=HIGHLIGHT,
        )
        door.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(door))
        self.wait(1.2)

        # {[3]} Checkpoint: the means — E7, G sharp announces
        self.play(FadeOut(door))
        chords[xs[2]] = _chord(self, staves, TO_A[2][1], xs[2], TO_A[2][0], duration=1.4)
        means = Text(
            "the means: E7 — G sharp announces the journey", font_size=24, color=ORANGE
        )
        means.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(chords[xs[2]]["G#4"].animate.set_color(ORANGE), FadeIn(means))
        self.wait(1.2)

        # {[4]} Checkpoint: the cadence delivers the rest
        self.play(FadeOut(means))
        for (label_text, pitches), x in zip(TO_A[3:], xs[3:]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        delivered = Text(
            "the cadence delivers the rest: C sharp, then F sharp — settled",
            font_size=24,
            color=BLUE,
        )
        delivered.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[3]]["C#5"].animate.set_color(BLUE),
            chords[xs[4]]["F#5"].animate.set_color(BLUE),
            FadeIn(delivered),
        )
        self.wait(1.2)

        # {[5]} Checkpoint: the whole journey heard
        self.play(FadeOut(delivered))
        closing = Text("three sharps, delivered by one chord and a cadence", font_size=25)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in TO_A], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(6.5)


# realize_modulation([("C", [1, 2]), ("E-", [(5,"7"), 1, 4, 5, 1])]) — verified
TO_EB = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("ii", ("D3", "D4", "F4", "A4")),
    ("Eb: V7", ("B-2", "D4", "F4", "A-4")),
    ("I", ("E-3", "B-3", "E-4", "G4")),
    ("IV", ("A-2", "C4", "E-4", "A-4")),
    ("V", ("B-2", "B-3", "D4", "F4")),
    ("I", ("E-3", "B-3", "E-4", "G4")),
)


class DownwardFar(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Three circles down: C to E flat", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(TO_EB))

        # {[2]} Checkpoint: the door — ii holds two tones of the means
        chords = {}
        for (label_text, pitches), x in zip(TO_EB[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        door = Text(
            "the door: ii — it already holds two tones of the means",
            font_size=24,
            color=HIGHLIGHT,
        )
        door.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[1]]["D4"].animate.set_color(HIGHLIGHT),
            chords[xs[1]]["F4"].animate.set_color(HIGHLIGHT),
            FadeIn(door),
        )
        self.wait(1.2)

        # {[3]} Checkpoint: the means — Bb7 brings the first flats
        self.play(FadeOut(door))
        chords[xs[2]] = _chord(self, staves, TO_EB[2][1], xs[2], TO_EB[2][0], duration=1.4)
        means = Text(
            "Bb7 keeps D and F — and brings the first flats", font_size=24, color=ORANGE
        )
        means.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["B-2"].animate.set_color(ORANGE),
            chords[xs[2]]["A-4"].animate.set_color(ORANGE),
            FadeIn(means),
        )
        self.wait(1.2)

        # {[4]} Checkpoint: the cadence in E flat
        self.play(FadeOut(means))
        for (label_text, pitches), x in zip(TO_EB[3:], xs[3:]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        closing = Text("three flats, and E flat is home", font_size=25)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in TO_EB], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(6.5)


# realize_modulation([("C", [1, 2]), ("A", [(7,"7"), 1, 4, 5, 1])]) — verified
VIA_DIM7 = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("ii", ("D3", "D4", "F4", "A4")),
    ("A: vii°7", ("G#2", "D4", "F4", "B4")),
    ("I", ("A2", "C#4", "E4", "A4")),
    ("IV", ("D3", "D4", "F#4", "A4")),
    ("V", ("E3", "B3", "E4", "G#4")),
    ("I", ("A2", "C#4", "E4", "A4")),
)
# ring indices of the four keys one dim7 resolves into (a minor third apart)
DIM7_DOORS = (3, 0, 9, 6)  # A, C, Eb, F#/Gb


class TheVehicle(Scene):
    def construct(self):
        # {[1]} Checkpoint: title — the promise kept
        title = Text("The vehicle: one chord, four doors", font_size=40).to_edge(UP)
        self.play(Write(title))
        majors = _ring(MAJORS, 2.6, 28)
        majors.set_color(MUTED)
        self.play(FadeIn(majors, lag_ratio=0.06), run_time=1.6)

        # {[2]} Checkpoint: the dim7 at the circle's center
        vagrant = Text("G#°7", font_size=40, color=ORANGE)
        vagrant.move_to(CIRCLE_CENTER)
        add_pitches_sound(self, ["G#2", "B3", "D4", "F4"], duration=2.0)
        self.play(FadeIn(vagrant, scale=0.7))
        doors = VGroup(
            *(
                Arrow(
                    vagrant.get_center(),
                    majors[i].get_center(),
                    buff=0.5,
                    fill_color=ORANGE,
                )
                for i in DIM7_DOORS
            )
        )
        center_caption = Text(
            "one and the same sound is vii°7 of four keys — every door equally near",
            font_size=23,
        )
        center_caption.to_edge(DOWN, buff=0.35)
        self.play(
            *(majors[i].animate.set_color(INK) for i in DIM7_DOORS),
            FadeIn(doors, lag_ratio=0.2),
            FadeIn(center_caption),
        )
        self.wait(1.8)

        # {[3]} Checkpoint: respell one tone, resolve into another world
        self.play(FadeOut(center_caption))
        respell = Text(
            "respell one tone: G#-B-D-F, B-D-F-Ab, D-F-Ab-Cb… four resolutions",
            font_size=23,
            color=ORANGE,
        )
        respell.to_edge(DOWN, buff=0.35)
        add_chord_sequence_sound(
            self,
            [["G#2", "B3", "D4", "F4"], ["A2", "C#4", "E4", "A4"],
             ["G#2", "B3", "D4", "F4"], ["C3", "C4", "E4", "G4"]],
            chord_duration=1.1,
        )
        self.play(FadeIn(respell))
        self.wait(4.6)
        self.play(FadeOut(respell), FadeOut(vagrant), FadeOut(doors), FadeOut(majors))

        # {[4]} Checkpoint: the vagrant carries us from C to A
        staves, xs = _grand(self, len(VIA_DIM7))
        chords = {}
        for (label_text, pitches), x in zip(VIA_DIM7, xs):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        carried = Text(
            "ii shares two tones with the vagrant — the vagrant resolves into A",
            font_size=23,
            color=ORANGE,
        )
        carried.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["G#2"].animate.set_color(ORANGE),
            chords[xs[3]]["A2"].animate.set_color(ORANGE),
            FadeIn(carried),
        )
        self.wait(1.4)

        # {[5]} Checkpoint: closing — at home nowhere, so it goes anywhere
        self.play(FadeOut(carried))
        closing = Text(
            "at home nowhere — exactly why it can take us anywhere",
            font_size=25,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in VIA_DIM7], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(6.5)
