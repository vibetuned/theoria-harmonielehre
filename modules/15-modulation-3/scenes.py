"""Module 15 lessons: the long journeys, by way of stations.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/15-modulation-3/scenes.py ByWayOfStations -w -l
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


def _chord(scene, staves, pitches, x, label_text, duration=1.0, label_size=21):
    heads, extras = place_satb(staves, pitches, x)
    label = Text(label_text, font_size=label_size)
    label.move_to(staves["bass"].point_for(x + 0.7, -6))
    add_pitches_sound(scene, list(pitches), duration=duration)
    scene.play(
        FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
        FadeIn(label),
        run_time=0.75,
    )
    return heads


class ByWayOfStations(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the circle
        title = Text("By way of stations", font_size=40).to_edge(UP)
        self.play(Write(title))
        majors = _ring(MAJORS, 2.6, 30)
        self.play(FadeIn(majors, lag_ratio=0.06), run_time=2.0)

        # {[2]} Checkpoint: the second circle — near on paper, little shared
        direct = Arrow(
            majors[0].get_center(), majors[2].get_center(), buff=0.35, fill_color=MUTED
        )
        puzzle = Text(
            "C to D: so near on paper — so little shared in tones",
            font_size=24,
            color=MUTED,
        )
        puzzle.to_edge(DOWN, buff=0.35)
        add_pitches_sound(self, ["C4"], duration=0.8)
        self.play(
            majors[0].animate.set_color(INK).scale(1.25),
            majors[2].animate.set_color(MUTED).scale(1.15),
            FadeIn(direct),
            FadeIn(puzzle),
        )
        self.wait(1.4)

        # {[3]} Checkpoint: divide the road — the station
        self.play(FadeOut(puzzle), FadeOut(direct))
        leg1 = Arrow(
            majors[0].get_center(), majors[1].get_center(), buff=0.35, fill_color=BLUE
        )
        leg2 = Arrow(
            majors[1].get_center(), majors[2].get_center(), buff=0.35, fill_color=BLUE
        )
        divide = Text(
            "divide the road: C to G you know — G to D you know",
            font_size=24,
            color=BLUE,
        )
        divide.to_edge(DOWN, buff=0.35)
        add_pitches_sound(self, ["C4", "G4"], duration=0.8, qpm=90)
        add_pitches_sound(self, ["G4", "D5"], duration=0.8, qpm=90)
        self.play(
            majors[1].animate.set_color(HIGHLIGHT).scale(1.15),
            majors[2].animate.set_color(BLUE),
            FadeIn(leg1),
            FadeIn(leg2),
            FadeIn(divide),
        )
        self.wait(1.5)

        # {[4]} Checkpoint: the principle generalizes
        self.play(FadeOut(divide))
        closing = Text(
            "the middle key is a station: touch it, don't settle it — every distance falls",
            font_size=22,
        )
        closing.to_edge(DOWN, buff=0.35)
        self.play(FadeIn(closing))
        self.wait(2.0)


# realize_modulation([("C", [1, 6]), ("G", [(5,"7"), 1]), ("D", [(5,"7"), 1, 4, 5, 1])])
VIA_G = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vi", ("A2", "E4", "A4", "C5")),
    ("G: V7", ("D3", "F#4", "A4", "C5")),
    ("I", ("G3", "D4", "G4", "B4")),
    ("D: V7", ("A3", "C#4", "G4", "E5")),
    ("I", ("D3", "A3", "F#4", "F#5")),
    ("IV", ("G2", "B3", "D4", "G5")),
    ("V", ("A2", "A3", "C#4", "E5")),
    ("I", ("D3", "A3", "D4", "F#5")),
)


class TheSecondCircle(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The second circle: C to D, through G", font_size=38).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(VIA_G))

        # {[2]} Checkpoint: the first leg — the familiar door toward G
        chords = {}
        for (label_text, pitches), x in zip(VIA_G[:4], xs[:4]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        leg1 = Text(
            "the first leg you know: vi, then G's dominant — touching G",
            font_size=23,
            color=HIGHLIGHT,
        )
        leg1.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(leg1))
        self.wait(1.2)

        # {[3]} Checkpoint: a station, not a home — G's tonic is IV of D
        self.play(FadeOut(leg1))
        station = Text(
            "no cadence: G is a station — its tonic is already IV of D",
            font_size=23,
            color=ORANGE,
        )
        station.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            *(head.animate.set_color(ORANGE) for head in chords[xs[3]].values()),
            FadeIn(station),
        )
        self.wait(1.3)

        # {[4]} Checkpoint: the second leg settles D
        self.play(FadeOut(station))
        for (label_text, pitches), x in zip(VIA_G[4:], xs[4:]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.85)
        settle = Text(
            "the second leg: D's dominant — and the cadence settles home",
            font_size=23,
            color=BLUE,
        )
        settle.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(settle))
        self.wait(1.2)

        # {[5]} Checkpoint: the whole journey heard
        self.play(FadeOut(settle))
        closing = Text("two sharps, two legs, one journey", font_size=25)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in VIA_G], chord_duration=0.9)
        self.play(FadeIn(closing))
        self.wait(8.5)


# realize_modulation([("C", [1, 3]), ("E", [(5,"7"), 1]), ("B", [(5,"7"), 1, 4, 5, 1])])
VIA_E = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("iii", ("E3", "E4", "G4", "B4")),
    ("E: V7", ("B2", "D#4", "A4", "B4")),
    ("I", ("E3", "E4", "G#4", "B4")),
    ("B: V7", ("F#3", "E4", "F#4", "A#4")),
    ("I", ("B2", "D#4", "F#4", "B4")),
    ("IV", ("E3", "E4", "G#4", "B4")),
    ("V", ("F#3", "C#4", "F#4", "A#4")),
    ("I", ("B2", "D#4", "F#4", "B4")),
)


class TheLongJourneys(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The long journeys: C to B, through E", font_size=38).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(VIA_E))

        # {[2]} Checkpoint: the strong first leg — three circles at once
        chords = {}
        for (label_text, pitches), x in zip(VIA_E[:4], xs[:4]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        leg1 = Text(
            "first leg: to E with one strong chord — four circles at once",
            font_size=23,
            color=HIGHLIGHT,
        )
        leg1.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["D#4"].animate.set_color(ORANGE),
            FadeIn(leg1),
        )
        self.wait(1.3)

        # {[3]} Checkpoint: station, then the second leg
        self.play(FadeOut(leg1))
        for (label_text, pitches), x in zip(VIA_E[4:], xs[4:]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.85)
        leg2 = Text(
            "station — then B's dominant, and the cadence settles five sharps",
            font_size=23,
            color=BLUE,
        )
        leg2.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[4]]["A#4"].animate.set_color(ORANGE),
            FadeIn(leg2),
        )
        self.wait(1.3)

        # {[4]} Checkpoint: the map is closed
        self.play(FadeOut(leg2))
        closing = Text(
            "the map is closed: from any key, every key is reachable",
            font_size=24,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in VIA_E], chord_duration=0.9)
        self.play(FadeIn(closing))
        self.wait(8.5)


# realize_modulation([("C", [1, 2]), ("E-", [(5,"7"), 1]), ("G-", [(5,"7"), 1, 4, 5, 1])])
VIA_EB = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("ii", ("D3", "D4", "F4", "A4")),
    ("Eb: V7", ("B-2", "D4", "F4", "A-4")),
    ("I", ("E-3", "B-3", "E-4", "G4")),
    ("Gb: V7", ("D-3", "C-4", "F4", "A-4")),
    ("I", ("G-3", "B-3", "D-4", "G-4")),
    ("IV", ("C-3", "C-4", "E-4", "G-4")),
    ("V", ("D-3", "A-3", "D-4", "F4")),
    ("I", ("G-2", "B-3", "D-4", "G-4")),
)


class TheMeetingPoint(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the circle
        title = Text("The meeting point", font_size=40).to_edge(UP)
        self.play(Write(title))
        majors = _ring(MAJORS, 2.6, 30)
        self.play(FadeIn(majors, lag_ratio=0.06), run_time=2.0)

        # {[2]} Checkpoint: two roads, one destination
        sharp_road = VGroup(
            Arrow(majors[0].get_center(), majors[3].get_center(), buff=0.35, fill_color=BLUE),
            Arrow(majors[3].get_center(), majors[6].get_center(), buff=0.35, fill_color=BLUE),
        )
        flat_road = VGroup(
            Arrow(majors[0].get_center(), majors[9].get_center(), buff=0.35, fill_color=ORANGE),
            Arrow(majors[9].get_center(), majors[6].get_center(), buff=0.35, fill_color=ORANGE),
        )
        roads = Text(
            "up six through A, or down six through E flat: the same tones",
            font_size=23,
        )
        roads.to_edge(DOWN, buff=0.35)
        add_pitches_sound(self, ["F#3", "F#4"], duration=1.5)
        self.play(
            majors[0].animate.set_color(INK).scale(1.25),
            majors[3].animate.set_color(BLUE),
            majors[9].animate.set_color(ORANGE),
            majors[6].animate.set_color(HIGHLIGHT).scale(1.2),
            FadeIn(sharp_road, lag_ratio=0.3),
            FadeIn(flat_road, lag_ratio=0.3),
            FadeIn(roads),
        )
        self.wait(1.8)

        # {[3]} Checkpoint: the flat road, worked — arriving in G flat
        self.play(
            FadeOut(roads), FadeOut(sharp_road), FadeOut(flat_road), FadeOut(majors)
        )
        staves, xs = _grand(self, len(VIA_EB))
        chords = {}
        for (label_text, pitches), x in zip(VIA_EB, xs):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.85)
        spelled = Text(
            "arrived from the flat side: everything spelled in flats — down to C flat",
            font_size=22,
            color=ORANGE,
        )
        spelled.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[6]]["C-3"].animate.set_color(ORANGE),
            chords[xs[6]]["C-4"].animate.set_color(ORANGE),
            FadeIn(spelled),
        )
        self.wait(1.5)

        # {[4]} Checkpoint: the seventh and eighth circles — count the other way
        self.play(FadeOut(spelled))
        wrap = Text(
            "the seventh circle? beyond the seam you are nearer the other way:",
            font_size=23,
        )
        wrap2 = Text(
            "seven sharps IS five flats — eight is four",
            font_size=23,
            color=HIGHLIGHT,
        )
        group = VGroup(wrap, wrap2).arrange(DOWN, buff=0.25)
        group.next_to(staves["bass"].lines, DOWN, buff=1.0)
        self.play(FadeIn(group))
        self.wait(1.8)

        # {[5]} Checkpoint: why the map closes at six
        self.play(FadeOut(group))
        closing = Text(
            "the circle turns every far journey into a short one — the map closes at six",
            font_size=22,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in VIA_EB], chord_duration=0.9)
        self.play(FadeIn(closing))
        self.wait(8.5)
