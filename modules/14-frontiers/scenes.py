"""Module 14 lessons: the augmented triad, the augmented sixths, vagrant
connections.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/14-frontiers/scenes.py TheAugmentedTriad -w -l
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
from theoria.theme import BLUE, HIGHLIGHT, MUTED, ORANGE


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


# realize_phrase([1, "III+", 6, 4, 5, 1], "a") — verified
AUG_TRIAD = (
    ("i", ("A2", "E4", "A4", "C5")),
    ("III+", ("C3", "E4", "G#4", "C5")),
    ("VI", ("F3", "F4", "A4", "C5")),
    ("iv", ("D3", "F4", "A4", "D5")),
    ("V", ("E3", "E4", "G#4", "B4")),
    ("i", ("A3", "E4", "A4", "C5")),
)


class TheAugmentedTriad(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The augmented triad", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, len(AUG_TRIAD))

        # {[2]} Checkpoint: two major thirds — the second symmetric chord
        chords = {}
        for (label_text, pitches), x in zip(AUG_TRIAD[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=1.4)
        symmetry = Text(
            "two major thirds — a third one would close the octave exactly",
            font_size=24,
            color=ORANGE,
        )
        symmetry.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[1]]["G#4"].animate.set_color(ORANGE),
            FadeIn(symmetry),
        )
        self.wait(1.4)

        # {[3]} Checkpoint: the raised tone is a turning point — it rises
        self.play(FadeOut(symmetry))
        for (label_text, pitches), x in zip(AUG_TRIAD[2:], xs[2:]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        rise_arrow = Arrow(
            chords[xs[1]]["G#4"].get_center(),
            chords[xs[2]]["A4"].get_center(),
            buff=0.2,
            fill_color=ORANGE,
        )
        rise_caption = Text(
            "you know its law: the raised tone rises — into VI",
            font_size=24,
            color=ORANGE,
        )
        rise_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["A4"].animate.set_color(ORANGE),
            FadeIn(rise_arrow),
            FadeIn(rise_caption),
        )
        self.wait(1.4)

        # {[4]} Checkpoint: the whole phrase heard
        self.play(FadeOut(rise_caption))
        closing = Text(
            "equal thirds again — this chord, too, will wander", font_size=25
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in AUG_TRIAD], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(5.5)


# realize_phrase — verified
ITALIAN = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("aug6", ("A-2", "C4", "F#4", "C5")),
    ("V", ("G2", "B3", "G4", "D5")),
    ("I", ("C3", "C4", "G4", "E5")),
)
GERMAN = (
    ("♭VI", ("A-2", "E-4", "A-4", "C5")),
    ("aug6/5", ("A-2", "E-4", "F#4", "C5")),
    ("I6/4", ("G2", "E4", "G4", "C5")),
    ("V", ("G2", "D4", "G4", "B4")),
    ("I", ("C3", "C4", "G4", "E5")),
)


class TheAugmentedSixth(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The augmented sixth chords", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 9)

        # {[2]} Checkpoint: the interval that opens outward
        chords = {}
        for (label_text, pitches), x in zip(ITALIAN[:2], xs[:2]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=1.4)
        stretch = Text(
            "A flat below, F sharp above: the augmented sixth wants to open outward",
            font_size=22,
            color=ORANGE,
        )
        stretch.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[1]]["A-2"].animate.set_color(ORANGE),
            chords[xs[1]]["F#4"].animate.set_color(ORANGE),
            FadeIn(stretch),
        )
        self.wait(1.4)

        # {[3]} Checkpoint: outward into the octave, onto the dominant
        self.play(FadeOut(stretch))
        for (label_text, pitches), x in zip(ITALIAN[2:], xs[2:4]):
            chords[x] = _chord(self, staves, pitches, x, label_text)
        out_arrows = VGroup(
            Arrow(chords[xs[1]]["A-2"].get_center(), chords[xs[2]]["G2"].get_center(), buff=0.2, fill_color=ORANGE),
            Arrow(chords[xs[1]]["F#4"].get_center(), chords[xs[2]]["G4"].get_center(), buff=0.2, fill_color=ORANGE),
        )
        octave_caption = Text(
            "both fall and rise by semitone — outward into the octave on G",
            font_size=23,
            color=ORANGE,
        )
        octave_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[xs[2]]["G2"].animate.set_color(ORANGE),
            chords[xs[2]]["G4"].animate.set_color(ORANGE),
            FadeIn(out_arrows, lag_ratio=0.3),
            FadeIn(octave_caption),
        )
        self.wait(1.4)

        # {[4]} Checkpoint: the German passes through the six-four
        self.play(FadeOut(octave_caption))
        for (label_text, pitches), x in zip(GERMAN, xs[4:9]):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        german_caption = Text(
            "the 6/5 keeps a perfect fifth — so it passes through the six-four",
            font_size=23,
            color=BLUE,
        )
        german_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(german_caption))
        self.wait(1.4)

        # {[5]} Checkpoint: the family heard
        self.play(FadeOut(german_caption))
        closing = Text(
            "one engine, three forms — the frontier's most purposeful dissonance",
            font_size=23,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in GERMAN], chord_duration=1.0)
        self.play(FadeIn(closing))
        self.wait(5.0)


# realize_phrase([1, ("b", 6), "aug6/5", (1, "6/4"), 5, 1], "C") — verified
VAGRANT_PHRASE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("♭VI", ("A-2", "E-4", "A-4", "C5")),
    ("aug6/5", ("A-2", "E-4", "F#4", "C5")),
    ("I6/4", ("G2", "E4", "G4", "C5")),
    ("V", ("G2", "D4", "G4", "B4")),
    ("I", ("C3", "C4", "G4", "E5")),
)


class VagrantConnections(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the family of wanderers
        title = Text("Vagrant chords", font_size=40).to_edge(UP)
        self.play(Write(title))
        family = VGroup(
            *(
                Text(name, font_size=30, color=ORANGE)
                for name in ("vii°7", "III+", "♭II6", "aug6")
            )
        ).arrange(buff=1.1)
        family.shift(UP * 1.6)
        family_caption = Text(
            "the wanderers: at home in no key — open to all",
            font_size=25,
        )
        family_caption.next_to(family, DOWN, buff=0.6)
        add_chord_sequence_sound(
            self,
            [["B2", "D4", "F4", "A-4"], ["C3", "E4", "G#4", "C5"],
             ["F2", "F4", "A-4", "D-5"], ["A-2", "C4", "F#4", "C5"]],
            chord_duration=1.1,
        )
        self.play(FadeIn(family, lag_ratio=0.25), run_time=3.5)
        self.play(FadeIn(family_caption))
        self.wait(1.5)
        self.play(FadeOut(family), FadeOut(family_caption))

        # {[2]} Checkpoint: one phrase through the border country
        staves, xs = _grand(self, len(VAGRANT_PHRASE))
        chords = {}
        for (label_text, pitches), x in zip(VAGRANT_PHRASE, xs):
            chords[x] = _chord(self, staves, pitches, x, label_text, duration=0.9)
        border = Text(
            "borrowed dark, stretched wide, settled home — one phrase",
            font_size=24,
            color=BLUE,
        )
        border.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(border))
        self.wait(1.4)

        # {[3]} Checkpoint: the frontier is a border country
        self.play(FadeOut(border))
        closing = Text(
            "not a wall — a border country; the long journeys travel through it",
            font_size=24,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in VAGRANT_PHRASE], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(6.0)
