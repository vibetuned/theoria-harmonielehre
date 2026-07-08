"""Module 06 lessons: the seventh chord, its inversions, and chains.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/06-seventh-chords/scenes.py TheSeventhChord -w -l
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


def _grand(scene):
    staves = grand_staff()
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(
        Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
    )
    return staves


def _chord(scene, staves, pitches, x, label_text, sound=True, duration=1.2):
    """Place, label and (optionally) sound one SATB chord.
    Returns (heads, extras) — fade `extras` too when clearing the chord."""
    heads, ledgers = place_satb(staves, pitches, x)
    label = Text(label_text, font_size=26)
    label.move_to(staves["bass"].point_for(x + 0.7, -6))
    if sound:
        add_pitches_sound(scene, list(pitches), duration=duration)
    scene.play(
        FadeIn(VGroup(ledgers, *heads.values()), lag_ratio=0.15, scale=0.8),
        FadeIn(label),
        run_time=0.9,
    )
    return heads, VGroup(ledgers, label)


# realize_phrase([1, 4, (5, "7"), 1], "C") — verified against the rules
V7_PHRASE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V7", ("G3", "F4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
V7_X = (6.0, 14.0, 22.0, 30.0)


class TheSeventhChord(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and one more third on the triad
        title = Text("The seventh chord", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)

        triad_heads, triad_extras = _chord(
            self, staves, ("G2", "D4", "G4", "B4"), 14.0, "V"
        )
        self.wait(0.6)
        seven_heads, seven_extras = _chord(
            self, staves, ("G3", "F4", "G4", "B4"), 22.0, "V7", sound=False
        )
        caption = Text(
            "one more third: four tones — the seventh is a dissonance",
            font_size=26,
            color=ORANGE,
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)

        # {[2]} Checkpoint: hear the triad at rest, the seventh leaning
        add_chord_sequence_sound(
            self,
            [["G2", "D4", "G4", "B4"], ["G3", "F4", "G4", "B4"]],
            chord_duration=1.6,
        )
        self.play(seven_heads["F4"].animate.set_color(ORANGE), FadeIn(caption))
        self.wait(2.6)
        self.play(
            FadeOut(VGroup(*triad_heads.values())),
            FadeOut(triad_extras),
            FadeOut(VGroup(*seven_heads.values())),
            FadeOut(seven_extras),
            FadeOut(caption),
        )

        # {[3]} Checkpoint: the three duties in a phrase
        chords = {}
        for (label_text, pitches), x in zip(V7_PHRASE, V7_X):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        prep_arrow = Arrow(
            chords[14.0]["F4"].get_center(),
            chords[22.0]["F4"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        fall_arrow = Arrow(
            chords[22.0]["F4"].get_center(),
            chords[30.0]["E4"].get_center(),
            buff=0.2,
            fill_color=BLUE,
        )
        duties = Text(
            "prepared in IV — falls to E — never doubled", font_size=26
        )
        duties.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[14.0]["F4"].animate.set_color(HIGHLIGHT),
            chords[22.0]["F4"].animate.set_color(HIGHLIGHT),
            FadeIn(prep_arrow),
        )
        self.play(
            chords[30.0]["E4"].animate.set_color(BLUE),
            FadeIn(fall_arrow),
            FadeIn(duties),
        )
        self.wait(1.2)

        # {[4]} Checkpoint: V7 to I, whole phrase heard
        self.play(FadeOut(duties))
        closing = Text(
            "V7 to I: the most important progression in tonal music",
            font_size=26,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in V7_PHRASE], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(3.8)


# display voicings for the four positions of V7 (G B D F)
POSITIONS = (
    ("7", ("G2", "D4", "F4", "B4")),
    ("6/5", ("B2", "D4", "F4", "G4")),
    ("4/3", ("D3", "F4", "G4", "B4")),
    ("2", ("F3", "G3", "B3", "D4")),
)
# realize_phrase([1, 4, (5, "2"), (1, "6")], "C") — tail of the verified plan
V2_DEMO = (
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V2", ("F3", "D4", "G4", "B4")),
    ("I6", ("E3", "C4", "G4", "C5")),
)


class SeventhInversions(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the four positions
        title = Text("Inversions of the seventh chord", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)

        position_heads = []
        position_extras = []
        for (figure, pitches), x in zip(POSITIONS, (5.0, 13.0, 21.0, 29.0)):
            heads, extras = _chord(
                self, staves, pitches, x, f"V{figure}", duration=1.0
            )
            position_heads.append(heads)
            position_extras.append(extras)
        caption = Text(
            "the figures count the intervals above the bass", font_size=26
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(caption))
        self.wait(1.2)

        # {[2]} Checkpoint: the seventh keeps its duties in every position
        for heads, (figure, pitches) in zip(position_heads, POSITIONS):
            seventh = [p for p in pitches if p.startswith("F")][0]
            self.play(
                heads[seventh].animate.set_color(ORANGE), run_time=0.35
            )
        self.wait(0.8)
        self.play(
            FadeOut(caption),
            *(FadeOut(VGroup(*h.values())) for h in position_heads),
            *(FadeOut(e) for e in position_extras),
        )

        # {[3]} Checkpoint: the 2-chord — the bass itself must fall: V2 to I6
        chords = {}
        for (label_text, pitches), x in zip(V2_DEMO, (8.0, 16.0, 24.0)):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        held_arrow = Arrow(
            chords[8.0]["F3"].get_center(),
            chords[16.0]["F3"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        fall_arrow = Arrow(
            chords[16.0]["F3"].get_center(),
            chords[24.0]["E3"].get_center(),
            buff=0.2,
            fill_color=BLUE,
        )
        caption2 = Text(
            "the bass is the dissonance: it falls — and I6 follows",
            font_size=26,
            color=BLUE,
        )
        caption2.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[8.0]["F3"].animate.set_color(HIGHLIGHT),
            chords[16.0]["F3"].animate.set_color(HIGHLIGHT),
            FadeIn(held_arrow),
        )
        self.play(
            chords[24.0]["E3"].animate.set_color(BLUE),
            FadeIn(fall_arrow),
            FadeIn(caption2),
        )
        self.wait(1.2)

        # {[4]} Checkpoint: closing rule, demo heard whole
        self.play(FadeOut(caption2))
        closing = Text("prepared, fallen, never doubled — in every position", font_size=26)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in V2_DEMO], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(2.8)


# realize_phrase([1, (6, "7"), (2, "7"), (5, "7"), 1], "C") — verified; II7
# comes out incomplete (doubled root, no fifth): the chain's practical secret
CHAIN = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("vi7", ("A2", "E4", "G4", "C5")),
    ("ii7", ("D3", "D4", "F4", "C5")),
    ("V7", ("G3", "D4", "F4", "B4")),
    ("I", ("C3", "C4", "E4", "G4")),
)
CHAIN_X = (5.0, 12.0, 19.0, 26.0, 32.5)


class ConnectingSevenths(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the chain, chord by chord
        title = Text("Chains of seventh chords", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)

        chords = {}
        for (label_text, pitches), x in zip(CHAIN, CHAIN_X):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        self.wait(0.5)

        # {[2]} Checkpoint: each falling seventh prepares the next
        falls = VGroup(
            Arrow(chords[12.0]["G4"].get_center(), chords[19.0]["F4"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(chords[19.0]["C5"].get_center(), chords[26.0]["B4"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(chords[26.0]["F4"].get_center(), chords[32.5]["E4"].get_center(), buff=0.2, fill_color=BLUE),
        )
        holds = VGroup(
            Arrow(chords[12.0]["C5"].get_center(), chords[19.0]["C5"].get_center(), buff=0.2, fill_color=HIGHLIGHT),
            Arrow(chords[19.0]["F4"].get_center(), chords[26.0]["F4"].get_center(), buff=0.2, fill_color=HIGHLIGHT),
        )
        caption = Text(
            "the seventh falls — and the held tones prepare the next",
            font_size=26,
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(holds, lag_ratio=0.2), FadeIn(falls, lag_ratio=0.2), FadeIn(caption))
        self.wait(1.5)

        # {[3]} Checkpoint: the practical secret — one chord goes incomplete
        self.play(FadeOut(caption))
        secret = Text(
            "ii7 gives up its fifth and doubles the root — the chain runs on",
            font_size=26,
            color=ORANGE,
        )
        secret.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            chords[19.0]["D3"].animate.set_color(ORANGE),
            chords[19.0]["D4"].animate.set_color(ORANGE),
            FadeIn(secret),
        )
        self.wait(1.5)

        # {[4]} Checkpoint: the chain heard whole
        self.play(FadeOut(secret))
        closing = Text("prepared by the chain, resolved by the fall", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in CHAIN], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(4.8)
