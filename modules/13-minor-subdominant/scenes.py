"""Module 13 lessons: the minor subdominant, the flat six, the Neapolitan.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/13-minor-subdominant/scenes.py TheMinorSubdominant -w -l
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
from theoria.notation.staff import grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, ORANGE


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


# realize_phrase([1, 4, ("b", 4), 5, 1], "C") — verified
DARKENING = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("iv", ("F3", "F4", "A-4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)


class TheMinorSubdominant(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The minor subdominant", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(DARKENING))

        # {[2]} Checkpoint: IV, then iv — the same function darkened
        chords = {}
        for (label_text, pitches), x in zip(DARKENING[:3], xs[:3]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=1.3)
        darken_caption = Text(
            "the same function, darkened: A becomes A flat", font_size=24, color=ORANGE
        )
        darken_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[1]]["A4"].animate.set_color(HIGHLIGHT),
            chords[xs[2]]["A-4"].animate.set_color(ORANGE),
            FadeIn(darken_caption),
        )
        self.wait(1.4)

        # {[3]} Checkpoint: the borrowed tone falls — the chromatic line
        self.play(FadeOut(darken_caption))
        for (label_text, pitches), x in zip(DARKENING[3:], xs[3:]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        line_arrows = VGroup(
            Arrow(chords[xs[1]]["A4"].get_center(), chords[xs[2]]["A-4"].get_center(), buff=0.2, fill_color=ORANGE),
            Arrow(chords[xs[2]]["A-4"].get_center(), chords[xs[3]]["G4"].get_center(), buff=0.2, fill_color=ORANGE),
        )
        line_caption = Text(
            "the borrowed tone keeps its minor manners: A, A flat, G",
            font_size=24,
            color=ORANGE,
        )
        line_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[3]]["G4"].animate.set_color(ORANGE),
            FadeIn(line_arrows, lag_ratio=0.3),
            FadeIn(line_caption),
        )
        self.wait(1.4)

        # {[4]} Checkpoint: the whole phrase heard
        self.play(FadeOut(line_caption))
        closing = Text("one lowered tone — and the cadence gains a shadow", font_size=25)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in DARKENING], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(4.8)


# realize_phrase([1, ("b", 6), ("b", 4), 5, 1], "C") — verified
FLAT_SIX = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("♭VI", ("A-2", "E-4", "A-4", "C5")),
    ("iv", ("F2", "F4", "A-4", "C5")),
    ("V", ("G2", "D4", "G4", "B4")),
    ("I", ("C3", "C4", "G4", "E5")),
)


class TheFlatSix(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The flat six", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(FLAT_SIX))

        # {[2]} Checkpoint: a whole chord on the lowered sixth
        chords = {}
        for (label_text, pitches), x in zip(FLAT_SIX[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=1.3)
        borrowed_caption = Text(
            "flat VI: two borrowed tones — A flat and E flat", font_size=24, color=ORANGE
        )
        borrowed_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[1]]["A-2"].animate.set_color(ORANGE),
            chords[xs[1]]["E-4"].animate.set_color(ORANGE),
            chords[xs[1]]["A-4"].animate.set_color(ORANGE),
            FadeIn(borrowed_caption),
        )
        self.wait(1.4)

        # {[3]} Checkpoint: the darkened road to the close
        self.play(FadeOut(borrowed_caption))
        for (label_text, pitches), x in zip(FLAT_SIX[2:], xs[2:]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        road_caption = Text(
            "through iv to the dominant: the same cadence, in shadow",
            font_size=24,
            color=BLUE,
        )
        road_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(road_caption))
        self.wait(1.4)

        # {[4]} Checkpoint: the door toward the flat keys
        self.play(FadeOut(road_caption))
        closing = Text(
            "and remember it: flat VI looks toward the flat keys — a door for long journeys",
            font_size=22,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in FLAT_SIX], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(4.8)


# realize_phrase([1, "N6", (1, "6/4"), 5, 1], "C") — verified
NEAPOLITAN = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("♭II6", ("F2", "F4", "A-4", "D-5")),
    ("I6/4", ("G2", "E4", "G4", "C5")),
    ("V", ("G2", "D4", "G4", "B4")),
    ("I", ("C3", "C4", "G4", "E5")),
)


class TheNeapolitan(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The Neapolitan sixth", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(NEAPOLITAN))

        # {[2]} Checkpoint: flat II in first inversion, bass doubled
        chords = {}
        for (label_text, pitches), x in zip(NEAPOLITAN[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=1.4)
        dbl_caption = Text(
            "a major triad on flat II — its bass, the subdominant tone, doubled",
            font_size=23,
            color=HIGHLIGHT,
        )
        dbl_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[1]]["F2"].animate.set_color(HIGHLIGHT),
            chords[xs[1]]["F4"].animate.set_color(HIGHLIGHT),
            chords[xs[1]]["D-5"].animate.set_color(ORANGE),
            FadeIn(dbl_caption),
        )
        self.wait(1.4)

        # {[3]} Checkpoint: it leans on the six-four, the flat second falls
        self.play(FadeOut(dbl_caption))
        for (label_text, pitches), x in zip(NEAPOLITAN[2:], xs[2:]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        fall_arrow = Arrow(
            chords[xs[1]]["D-5"].get_center(),
            chords[xs[2]]["C5"].get_center(),
            buff=0.2,
            fill_color=ORANGE,
        )
        fall_caption = Text(
            "it leans on the six-four — and D flat falls to C", font_size=24, color=ORANGE
        )
        fall_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["C5"].animate.set_color(ORANGE),
            FadeIn(fall_arrow),
            FadeIn(fall_caption),
        )
        self.wait(1.4)

        # {[4]} Checkpoint: the whole close heard
        self.play(FadeOut(fall_caption))
        closing = Text(
            "the darkest borrowed chord, resolving into the brightest close",
            font_size=24,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in NEAPOLITAN], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(4.8)
