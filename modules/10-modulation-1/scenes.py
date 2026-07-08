"""Module 10 lessons: the circle of fifths and the first modulations.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/10-modulation-1/scenes.py TheCircleOfFifths -w -l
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

from theoria.audio import add_chord_sequence_sound, add_pitches_sound, add_sequence_sound
from theoria.notation.glyphs import SmuflGlyph
from theoria.notation.staff import Staff, grand_staff_for, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, ORANGE

MAJORS = ("C", "G", "D", "A", "E", "B", "F#/Gb", "Db", "Ab", "Eb", "Bb", "F")
MINORS = ("a", "e", "b", "f#", "c#", "g#", "eb", "bb", "f", "c", "g", "d")
CIRCLE_CENTER = np.array([2.3, -0.35, 0.0])

# key-signature zigzags on the treble staff (diatonic steps above E4)
SHARP_STEPS = (8, 5, 9, 6, 3, 7, 4)  # F# C# G# D# A# E# B#
FLAT_STEPS = (4, 7, 3, 6, 2, 5, 1)  # Bb Eb Ab Db Gb Cb Fb
SHARPS_WALK = (  # ring index, tonic sound, caption
    (1, "G3", "G major: 1 sharp — F sharp"),
    (2, "D4", "D major: 2 sharps"),
    (3, "A3", "A major: 3 sharps"),
    (4, "E4", "E major: 4 sharps"),
    (5, "B3", "B major: 5 sharps"),
    (6, "F#4", "F sharp major: 6 sharps"),
)
FLATS_WALK = (
    (11, "F3", "F major: 1 flat — B flat"),
    (10, "B-3", "B flat major: 2 flats"),
    (9, "E-4", "E flat major: 3 flats"),
    (8, "A-3", "A flat major: 4 flats"),
    (7, "D-4", "D flat major: 5 flats"),
    (6, "G-3", "G flat major: 6 flats"),
)


def _ring(names, radius, font_size, center=CIRCLE_CENTER):
    ring = VGroup()
    for i, name in enumerate(names):
        angle = PI / 2 - i * TAU / 12
        position = center + radius * np.array([np.cos(angle), np.sin(angle), 0.0])
        label = Text(name, font_size=font_size)
        label.move_to(position)
        ring.add(label)
    return ring


class TheCircleOfFifths(Scene):
    def construct(self):
        # {[1]} Checkpoint: title, the signature staff, and C at the top
        title = Text("The circle of fifths", font_size=40).to_edge(UP)
        self.play(Write(title))
        staff = Staff(width_ss=15.0, staff_space=0.26)
        staff.center()
        staff.shift(np.array([-4.6, 1.3, 0.0]))
        self.play(Write(staff.lines))
        self.play(Write(staff.clef("gClef")))
        majors = _ring(MAJORS, 2.65, 30)
        caption = Text("C major: no sharps, no flats", font_size=24)
        caption.next_to(staff.lines, DOWN, buff=1.0)
        add_pitches_sound(self, ["C4"], duration=1.0)
        self.play(FadeIn(majors[0]), FadeIn(caption))
        self.wait(0.8)

        # {[2]} Checkpoint: clockwise — the sharps accumulate, 1 to 6
        signature = VGroup()
        for count, (index, tonic, text) in enumerate(SHARPS_WALK, start=1):
            sharp = SmuflGlyph("accidentalSharp", staff_space=staff.staff_space)
            staff.place(sharp, 3.5 + count * 1.4, SHARP_STEPS[count - 1])
            signature.add(sharp)
            new_caption = Text(text, font_size=24, color=BLUE)
            new_caption.next_to(staff.lines, DOWN, buff=1.0)
            add_pitches_sound(self, [tonic], duration=0.7, qpm=90)
            majors[index].set_color(BLUE)
            self.play(
                FadeIn(majors[index]),
                FadeIn(sharp, scale=0.8),
                FadeOut(caption),
                FadeIn(new_caption),
                run_time=0.55,
            )
            caption = new_caption
        seven_sharps = Text(
            "one more step, C sharp: 7 sharps — the same tones as D flat",
            font_size=22,
            color=BLUE,
        )
        seven_sharps.to_edge(DOWN, buff=0.35)
        self.play(FadeOut(caption), FadeIn(seven_sharps))
        self.wait(1.3)
        self.play(FadeOut(seven_sharps), FadeOut(signature))
        caption = None

        # {[3]} Checkpoint: counter-clockwise — the flats accumulate, 1 to 6
        signature = VGroup()
        for count, (index, tonic, text) in enumerate(FLATS_WALK, start=1):
            flat = SmuflGlyph("accidentalFlat", staff_space=staff.staff_space)
            staff.place(flat, 3.5 + count * 1.4, FLAT_STEPS[count - 1])
            signature.add(flat)
            new_caption = Text(text, font_size=24, color=ORANGE)
            new_caption.next_to(staff.lines, DOWN, buff=1.0)
            add_pitches_sound(self, [tonic], duration=0.7, qpm=90)
            animations = [
                FadeIn(flat, scale=0.8),
                FadeIn(new_caption),
            ]
            if index == 6:  # F#/Gb is already on the ring from the sharps walk
                animations.append(majors[index].animate.set_color(ORANGE))
            else:
                majors[index].set_color(ORANGE)
                animations.append(FadeIn(majors[index]))
            if caption:
                animations.append(FadeOut(caption))
            self.play(*animations, run_time=0.55)
            caption = new_caption
        seven_flats = Text(
            "and C flat: 7 flats — the same tones as B major",
            font_size=22,
            color=ORANGE,
        )
        seven_flats.to_edge(DOWN, buff=0.35)
        self.play(FadeOut(caption), FadeIn(seven_flats))
        self.wait(1.3)

        # {[4]} Checkpoint: the seam — F sharp and G flat are the same key
        self.play(FadeOut(seven_flats), FadeOut(signature))
        seam_caption = Text(
            "the circle closes here: F sharp IS G flat — two names, one sound",
            font_size=23,
            color=HIGHLIGHT,
        )
        seam_caption.to_edge(DOWN, buff=0.35)
        add_pitches_sound(self, ["F#3", "F#4"], duration=1.5)
        self.play(
            majors[6].animate.set_color(HIGHLIGHT).scale(1.25),
            FadeIn(seam_caption),
        )
        self.wait(1.5)
        self.play(
            FadeOut(seam_caption),
            majors[6].animate.set_color(INK).scale(0.8),
            *(majors[i].animate.set_color(INK) for i in range(1, 12) if i != 6),
        )

        # {[5]} Checkpoint: the relative minors live inside
        minors = _ring(MINORS, 1.8, 22)
        minors.set_color(MUTED)
        self.play(FadeIn(minors, lag_ratio=0.08), run_time=2.0)
        relative_caption = Text(
            "inside each major: its relative minor — same signature",
            font_size=23,
        )
        relative_caption.next_to(staff.lines, DOWN, buff=1.0)
        self.play(FadeIn(relative_caption))
        self.wait(1.2)

        # {[6]} Checkpoint: the first journeys — one step each way
        self.play(FadeOut(relative_caption))
        c_major, g_major, f_major, a_minor = majors[0], majors[1], majors[11], minors[0]
        arrows = VGroup(
            Arrow(c_major.get_center(), g_major.get_center(), buff=0.35, fill_color=BLUE),
            Arrow(c_major.get_center(), f_major.get_center(), buff=0.35, fill_color=ORANGE),
            Arrow(c_major.get_center(), a_minor.get_center(), buff=0.3, fill_color=HIGHLIGHT),
        )
        journeys = Text(
            "our first journeys:\nup to G, down to F, inward to a",
            font_size=23,
        )
        journeys.next_to(staff.lines, DOWN, buff=1.0)
        self.play(
            c_major.animate.set_color(INK).scale(1.3),
            g_major.animate.set_color(BLUE),
            f_major.animate.set_color(ORANGE),
            a_minor.animate.set_color(HIGHLIGHT),
            FadeIn(arrows, lag_ratio=0.3),
            FadeIn(journeys),
        )
        self.wait(2.0)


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


# realize_modulation([("C", [1, 6]), ("G", [5, 1, 4, (1,"6/4"), 5, 1])]) — verified
TO_G = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vi = ii", ("A2", "E4", "A4", "C5")),
    ("G: V", ("D3", "F#4", "A4", "D5")),
    ("I", ("G3", "G4", "B4", "D5")),
    ("IV", ("C3", "G4", "C5", "E5")),
    ("I6/4", ("D3", "G4", "B4", "D5")),
    ("V", ("D3", "F#4", "A4", "D5")),
    ("I", ("G3", "G4", "B4", "D5")),
)


class ThreePhases(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The road to a new key: C to G", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(TO_G))

        # {[2]} Checkpoint: neutral ground — one chord, two names
        chords = {}
        for (label_text, pitches), x in zip(TO_G[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        neutral_caption = Text(
            "neutral ground: vi of C is already ii of G — the door",
            font_size=25,
            color=HIGHLIGHT,
        )
        neutral_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(neutral_caption))
        self.wait(1.3)

        # {[3]} Checkpoint: the means — the first foreign tone
        self.play(FadeOut(neutral_caption))
        chords[xs[2]] = _chord(self, staves, TO_G[2][1], xs[2], TO_G[2][0], duration=1.4)
        means_caption = Text(
            "the means: F sharp — and we are elsewhere", font_size=25, color=ORANGE
        )
        means_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["F#4"].animate.set_color(ORANGE),
            FadeIn(means_caption),
        )
        self.wait(1.3)

        # {[4]} Checkpoint: the cadence settles the new key
        self.play(FadeOut(means_caption))
        for (label_text, pitches), x in zip(TO_G[3:], xs[3:]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        cadence_caption = Text(
            "the cadence: G is not visited — it is settled", font_size=25, color=BLUE
        )
        cadence_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(cadence_caption))
        self.wait(1.2)

        # {[5]} Checkpoint: the whole journey heard
        self.play(FadeOut(cadence_caption))
        closing = Text("neutral ground — the foreign tone — the close", font_size=27)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in TO_G], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(7.5)


# realize_modulation([("C", [1, 6]), ("F", [(7,"6"), 1, 4, 5, 1])]) — verified
TO_F = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vi = iii", ("A2", "E4", "A4", "C5")),
    ("F: vii°6", ("G2", "E4", "B-4", "G5")),
    ("I", ("F3", "A3", "F4", "C5")),
    ("IV", ("B-2", "B-3", "F4", "D5")),
    ("V", ("C3", "G3", "E4", "C5")),
    ("I", ("F3", "A3", "F4", "C5")),
)


class FlatSide(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Downward: C to F", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(TO_F))

        # {[2]} Checkpoint: neutral ground
        chords = {}
        for (label_text, pitches), x in zip(TO_F[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text)

        # {[3]} Checkpoint: the dominant of F would announce nothing — B flat does
        chords[xs[2]] = _chord(self, staves, TO_F[2][1], xs[2], TO_F[2][0], duration=1.4)
        means_caption = Text(
            "the dominant of F is native to C — B flat is the announcement",
            font_size=24,
            color=ORANGE,
        )
        means_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["B-4"].animate.set_color(ORANGE),
            FadeIn(means_caption),
        )
        self.wait(1.4)

        # {[4]} Checkpoint: the cadence settles F
        self.play(FadeOut(means_caption))
        for (label_text, pitches), x in zip(TO_F[3:], xs[3:]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        closing = Text("one flat, three phases — and F is home", font_size=26)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in TO_F], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(6.5)


# realize_modulation([("C", [1, 6]), ("a", [5, 1, 4, 5, 1])]) — verified
TO_A = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vi = i", ("A2", "E4", "A4", "C5")),
    ("a: V", ("E2", "E4", "G#4", "B4")),
    ("i", ("A2", "E4", "A4", "C5")),
    ("iv", ("D3", "D4", "A4", "F5")),
    ("V", ("E3", "B3", "G#4", "E5")),
    ("i", ("A3", "C4", "A4", "E5")),
)


class RelativeKeys(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The relative: C to A minor", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(TO_A))

        # {[2]} Checkpoint: the same chord, at home in both keys
        chords = {}
        for (label_text, pitches), x in zip(TO_A[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        door_caption = Text(
            "vi of C is i of A minor: the same chord, at home in both keys",
            font_size=24,
            color=HIGHLIGHT,
        )
        door_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(door_caption))
        self.wait(1.3)

        # {[3]} Checkpoint: one foreign tone — the new leading tone
        self.play(FadeOut(door_caption))
        chords[xs[2]] = _chord(self, staves, TO_A[2][1], xs[2], TO_A[2][0], duration=1.4)
        means_caption = Text(
            "one foreign tone: G sharp, the new leading tone", font_size=25, color=ORANGE
        )
        means_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["G#4"].animate.set_color(ORANGE),
            FadeIn(means_caption),
        )
        self.wait(1.3)

        # {[4]} Checkpoint: the cadence makes it true
        self.play(FadeOut(means_caption))
        for (label_text, pitches), x in zip(TO_A[3:], xs[3:]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        closing = Text(
            "the same seven tones — now speaking minor", font_size=26
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in TO_A], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(6.5)
