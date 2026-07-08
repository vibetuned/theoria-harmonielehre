"""Module 04, lesson: the seventh degree and dissonance treatment.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/04-seventh-degree/scenes.py SeventhDegree -w -l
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
from theoria.notation.staff import grand_staff, place_satb
from theoria.theme import BLUE, HIGHLIGHT, ORANGE

# realize_phrase([1, 4, 7, 3, 1], "C") — voicings verified against the rules
PHRASE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "A3", "F4", "C5")),
    ("vii°", ("B2", "D4", "F4", "D5")),
    ("iii", ("E3", "B3", "E4", "G5")),
    ("I", ("C3", "C4", "E4", "G5")),
)
CHORD_X = (6.0, 13.0, 20.0, 27.0, 33.0)


class SeventhDegree(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The seventh degree", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = grand_staff()
        self.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
        self.play(
            Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
        )

        # {[2]} Checkpoint: the diminished fifth, heard against the perfect fifth
        caption = Text(
            "B to F: a diminished fifth — a dissonance", font_size=26, color=ORANGE
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        vii_alone, vii_ledgers = place_satb(staves, ("B2", "D4", "F4", "D5"), 20.0)
        add_pitches_sound(self, ["C3", "G3"], duration=1.5)  # the pure fifth first
        self.wait(1.5)
        add_pitches_sound(self, ["B2", "F4"], duration=2.0)  # then the diminished
        self.play(
            FadeIn(VGroup(vii_ledgers, *vii_alone.values()), lag_ratio=0.2, scale=0.8),
            FadeIn(caption),
            run_time=1.2,
        )
        self.play(
            vii_alone["B2"].animate.set_color(ORANGE),
            vii_alone["F4"].animate.set_color(ORANGE),
        )
        self.wait(1.2)
        self.play(
            FadeOut(VGroup(vii_ledgers, *vii_alone.values())), FadeOut(caption)
        )

        # {[3]} Checkpoint: a phrase that pays the dissonance its dues
        chords = {}
        for (label_text, pitches), x in zip(PHRASE, CHORD_X):
            heads, ledgers = place_satb(staves, pitches, x)
            label = Text(label_text, font_size=26)
            label.move_to(staves["bass"].point_for(x + 0.7, -6))
            chords[x] = heads
            add_pitches_sound(self, list(pitches), duration=1.0)
            self.play(
                FadeIn(VGroup(ledgers, *heads.values()), lag_ratio=0.15, scale=0.8),
                FadeIn(label),
                run_time=0.8,
            )
        self.wait(0.6)

        # {[4]} Checkpoint: preparation — the F was already there
        prep_caption = Text(
            "prepared: F stands in the same voice in IV", font_size=26, color=HIGHLIGHT
        )
        prep_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        prep_arrow = Arrow(
            chords[13.0]["F4"].get_center(),
            chords[20.0]["F4"].get_center(),
            buff=0.25,
            fill_color=HIGHLIGHT,
        )
        add_pitches_sound(self, ["F4"], duration=1.5)
        self.play(
            chords[13.0]["F4"].animate.set_color(HIGHLIGHT),
            chords[20.0]["F4"].animate.set_color(HIGHLIGHT),
            FadeIn(prep_arrow),
            FadeIn(prep_caption),
        )
        self.wait(1.2)

        # {[5]} Checkpoint: resolution — F falls to E, the root leaps a fourth
        self.play(FadeOut(prep_caption))
        res_caption = Text(
            "resolved: F falls to E — vii° goes to iii", font_size=26, color=BLUE
        )
        res_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        fall_arrow = Arrow(
            chords[20.0]["F4"].get_center(),
            chords[27.0]["E4"].get_center(),
            buff=0.25,
            fill_color=BLUE,
        )
        root_arrow = Arrow(
            chords[20.0]["B2"].get_center(),
            chords[27.0]["E3"].get_center(),
            buff=0.25,
            fill_color=BLUE,
        )
        add_chord_sequence_sound(
            self, [["B2", "D4", "F4", "D5"], ["E3", "B3", "E4", "G5"]], chord_duration=1.2
        )
        self.play(
            chords[27.0]["E4"].animate.set_color(BLUE),
            FadeIn(fall_arrow),
            FadeIn(root_arrow),
            FadeIn(res_caption),
        )
        self.wait(1.5)

        # {[6]} Checkpoint: closing rule, phrase heard whole
        self.play(FadeOut(res_caption))
        closing = Text("prepare it, let it fall, never double it", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(pitches) for _, pitches in PHRASE], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(4.5)
