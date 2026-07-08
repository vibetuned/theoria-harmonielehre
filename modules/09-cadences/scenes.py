"""Module 09 lessons: cadences, deceptive cadences, the cadential six-four,
and the freer seventh degree.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/09-cadences/scenes.py Cadences -w -l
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
    """Grand staff sized for n chord slots; returns (staves, xs)."""
    staves, xs = grand_staff_for(n_slots)
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(
        Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
    )
    return staves, xs


def _chord(scene, staves, pitches, x, label_text, sound=True, duration=1.2):
    heads, extras = place_satb(staves, pitches, x)
    label = Text(label_text, font_size=24)
    label.move_to(staves["bass"].point_for(x + 0.7, -6))
    if sound:
        add_pitches_sound(scene, list(pitches), duration=duration)
    scene.play(
        FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
        FadeIn(label),
        run_time=0.8,
    )
    return heads, VGroup(extras, label)


def _phrase(scene, staves, phrase, xs, duration=0.9):
    chords, extras = {}, VGroup()
    for (label_text, pitches), x in zip(phrase, xs):
        heads, extra = _chord(scene, staves, pitches, x, label_text, duration=duration)
        chords[x] = heads
        extras.add(extra)
        extras.add(VGroup(*heads.values()))
    return chords, extras


# realize_phrase — all verified against the rules
AUTH_IV = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
AUTH_II = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("ii", ("D3", "D4", "F4", "A4")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
HALF = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vi", ("A2", "E4", "A4", "C5")),
    ("IV", ("F2", "F4", "A4", "C5")),
    ("V", ("G2", "D4", "G4", "B4")),
)
PLAGAL = (
    ("I", ("C3", "C4", "G4", "E5")),
    ("IV", ("F2", "C4", "A4", "F5")),
    ("I", ("C3", "C4", "G4", "E5")),
)


class Cadences(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Closes and cadences", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 9)

        # {[2]} Checkpoint: the full close, through IV and through ii
        _, iv_extras = _phrase(self, staves, AUTH_IV, xs[0:4])
        caption = Text(
            "the full close: subdominant side, dominant, home", font_size=26
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(caption))
        _, ii_extras = _phrase(self, staves, AUTH_II, xs[5:9])
        self.wait(0.8)
        self.play(FadeOut(caption), FadeOut(iv_extras), FadeOut(ii_extras))

        # {[3]} Checkpoint: the half close — a comma, not a period
        _, half_extras = _phrase(self, staves, HALF, xs[1:8:2])
        half_caption = Text(
            "the half close rests on V: a comma, not a period",
            font_size=26,
            color=HIGHLIGHT,
        )
        half_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(half_caption))
        self.wait(1.5)
        self.play(FadeOut(half_caption), FadeOut(half_extras))

        # {[4]} Checkpoint: the plagal close — the Amen
        _, plagal_extras = _phrase(self, staves, PLAGAL, xs[2:7:2], duration=1.3)
        plagal_caption = Text(
            "the plagal close: IV to I — the Amen", font_size=26, color=BLUE
        )
        plagal_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(plagal_caption))
        self.wait(1.5)

        # {[5]} Checkpoint: closing rule
        self.play(FadeOut(plagal_caption))
        closing = Text("from now on, every phrase ends with a cadence", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(closing))
        self.wait(1.5)


# realize_phrase([1, 4, 5, 6, 4, 5, 1], "C") — verified
DECEPTIVE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("vi", ("A3", "C4", "E4", "A4")),
    ("IV", ("F3", "C4", "F4", "A4")),
    ("V", ("G3", "B3", "D4", "G4")),
    ("I", ("C3", "C4", "E4", "G4")),
)
EXPECTED_I = ("C3", "E4", "G4", "C5")


class DeceptiveCadences(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the prepared cadence
        title = Text("The deceptive cadence", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, DECEPTIVE_X = _grand(self, len(DECEPTIVE))
        chords = {}
        for (label_text, pitches), x in zip(DECEPTIVE[:3], DECEPTIVE_X[:3]):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        expect_caption = Text(
            "the ear already hears home…", font_size=26
        )
        expect_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_pitches_sound(self, list(EXPECTED_I), duration=1.2)
        self.play(FadeIn(expect_caption))
        self.wait(1.4)

        # {[2]} Checkpoint: VI arrives instead
        self.play(FadeOut(expect_caption))
        vi_heads, _ = _chord(
            self, staves, DECEPTIVE[3][1], DECEPTIVE_X[3], "vi", duration=1.4
        )
        for head in vi_heads.values():
            head.set_color(ORANGE)
        deceive_caption = Text(
            "…but VI arrives: deceived — and the phrase is still alive",
            font_size=26,
            color=ORANGE,
        )
        deceive_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(deceive_caption))
        self.wait(1.4)

        # {[3]} Checkpoint: the real close, prepared once more
        self.play(FadeOut(deceive_caption))
        for (label_text, pitches), x in zip(DECEPTIVE[4:], DECEPTIVE_X[4:]):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        real_caption = Text(
            "the close prepared once more — and this time it lands",
            font_size=26,
            color=BLUE,
        )
        real_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(real_caption))
        self.wait(1.2)

        # {[4]} Checkpoint: the whole phrase heard
        self.play(FadeOut(real_caption))
        closing = Text("not a trick — time, bought for the real ending", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in DECEPTIVE], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(6.5)


# realize_phrase([1, 4, (1, "6/4"), 5, 1], "C") — verified (module 05)
CADENTIAL = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("I6/4", ("G3", "E4", "G4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)


class SixFourInCadence(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the phrase
        title = Text("The six-four in the cadence", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, CADENTIAL_X = _grand(self, len(CADENTIAL))
        chords = {}
        for (label_text, pitches), x in zip(CADENTIAL, CADENTIAL_X):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        self.wait(0.5)

        # {[2]} Checkpoint: the tonic on the dominant's bass
        herald = Text(
            "the tonic chord on the dominant's bass — leaning on what must come",
            font_size=24,
            color=HIGHLIGHT,
        )
        herald.next_to(staves["bass"].lines, DOWN, buff=1.2)
        stand_arrow = Arrow(
            chords[CADENTIAL_X[2]]["G3"].get_center(),
            chords[CADENTIAL_X[3]]["G3"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        self.play(
            chords[CADENTIAL_X[2]]["G3"].animate.set_color(HIGHLIGHT),
            chords[CADENTIAL_X[3]]["G3"].animate.set_color(HIGHLIGHT),
            FadeIn(stand_arrow),
            FadeIn(herald),
        )
        self.wait(1.4)

        # {[3]} Checkpoint: it settles into V, then home
        self.play(FadeOut(herald))
        settle_arrows = VGroup(
            Arrow(chords[CADENTIAL_X[2]]["C5"].get_center(), chords[CADENTIAL_X[3]]["B4"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(chords[CADENTIAL_X[2]]["E4"].get_center(), chords[CADENTIAL_X[3]]["D4"].get_center(), buff=0.2, fill_color=BLUE),
        )
        settle = Text("the upper voices settle — and home", font_size=26, color=BLUE)
        settle.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(CADENTIAL[2][1]), list(CADENTIAL[3][1]), list(CADENTIAL[4][1])],
            chord_duration=1.1,
        )
        self.play(FadeIn(settle_arrows, lag_ratio=0.3), FadeIn(settle))
        self.wait(2.4)

        # {[4]} Checkpoint: the herald's work, heard whole
        self.play(FadeOut(settle))
        closing = Text("the six-four is the cadence's herald", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in CADENTIAL], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(4.8)


# realize_phrase — verified in C major and A minor
VII6_MAJOR = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vii°6", ("D3", "D4", "F4", "B4")),
    ("I6", ("E3", "G3", "C4", "G4")),
)
VII6_MINOR = (
    ("i", ("A2", "E4", "A4", "C5")),
    ("vii°6", ("B2", "B3", "D4", "G#4")),
    ("i6", ("C3", "E3", "A3", "A4")),
)


class FreerSeventh(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The freer seventh degree", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 7)

        # {[2]} Checkpoint: in major — vii°6 passes between I and I6
        major_chords = {}
        major_xs, minor_xs = xs[0:3], xs[4:7]
        for (label_text, pitches), x in zip(VII6_MAJOR, major_xs):
            major_chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        bass_arrows = VGroup(
            Arrow(major_chords[major_xs[0]]["C3"].get_center(), major_chords[major_xs[1]]["D3"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(major_chords[major_xs[1]]["D3"].get_center(), major_chords[major_xs[2]]["E3"].get_center(), buff=0.2, fill_color=BLUE),
        )
        caption = Text(
            "the bass walks by step — vii°6 passes, unprepared", font_size=26, color=BLUE
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(bass_arrows, lag_ratio=0.3), FadeIn(caption))
        self.wait(1.4)

        # {[3]} Checkpoint: in minor — the leading tone still rises
        self.play(FadeOut(caption))
        minor_chords = {}
        for (label_text, pitches), x in zip(VII6_MINOR, minor_xs):
            minor_chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        rise_arrow = Arrow(
            minor_chords[minor_xs[1]]["G#4"].get_center(),
            minor_chords[minor_xs[2]]["A4"].get_center(),
            buff=0.2,
            fill_color=ORANGE,
        )
        minor_caption = Text(
            "in minor the same — and G sharp still rises home",
            font_size=26,
            color=ORANGE,
        )
        minor_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            minor_chords[minor_xs[1]]["G#4"].animate.set_color(ORANGE),
            minor_chords[minor_xs[2]]["A4"].animate.set_color(ORANGE),
            FadeIn(rise_arrow),
            FadeIn(minor_caption),
        )
        self.wait(1.4)

        # {[4]} Checkpoint: closing rule
        self.play(FadeOut(minor_caption))
        closing = Text(
            "in root position, keep the old care — in inversion, it is free",
            font_size=26,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in VII6_MAJOR], chord_duration=0.9
        )
        self.play(FadeIn(closing))
        self.wait(3.0)
