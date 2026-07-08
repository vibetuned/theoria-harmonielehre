"""Module 05 lessons: the sixth chord and the six-four chord.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/05-inversions/scenes.py TheSixthChord -w -l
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
from theoria.theme import BLUE, HIGHLIGHT, RED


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


class TheSixthChord(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The sixth chord", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)

        # {[2]} Checkpoint: root position, then the third in the bass
        root_heads, _ = _chord(self, staves, ("C3", "E4", "G4", "C5"), 6.0, "I")
        self.wait(0.5)
        six_heads, _ = _chord(self, staves, ("E3", "C4", "G4", "C5"), 13.0, "I6")
        caption = Text(
            "same tones — the third in the bass: mark it 6", font_size=26
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            root_heads["C3"].animate.set_color(HIGHLIGHT),
            six_heads["E3"].animate.set_color(HIGHLIGHT),
            FadeIn(caption),
        )
        self.wait(1.2)

        # {[3]} Checkpoint: side by side, same harmony
        add_chord_sequence_sound(
            self,
            [["C3", "E4", "G4", "C5"], ["E3", "C4", "G4", "C5"]],
            chord_duration=1.2,
        )
        self.wait(2.6)
        self.play(FadeOut(caption))

        # {[4]} Checkpoint: the bass walks — I, V6, I
        walk = (
            (("C3", "E4", "G4", "C5"), "I", 21.0),
            (("B2", "D4", "G4", "G5"), "V6", 27.0),
            (("C3", "C4", "E4", "G5"), "I", 33.0),
        )
        walk_heads = []
        for pitches, label_text, x in walk:
            heads, _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
            walk_heads.append(heads)
        bass_arrows = VGroup(
            *(
                Arrow(
                    walk_heads[i][walk[i][0][0]].get_center(),
                    walk_heads[i + 1][walk[i + 1][0][0]].get_center(),
                    buff=0.2,
                    fill_color=BLUE,
                )
                for i in range(2)
            )
        )
        walk_caption = Text(
            "the bass slips to the leading tone and back", font_size=26, color=BLUE
        )
        walk_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(bass_arrows, lag_ratio=0.3), FadeIn(walk_caption))
        add_chord_sequence_sound(
            self, [list(p) for p, _, _ in walk], chord_duration=1.0
        )
        self.wait(3.2)

        # {[5]} Checkpoint: closing rule
        self.play(FadeOut(walk_caption))
        closing = Text("never double the bass of a sixth chord", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(closing))
        self.wait(1.5)


# realize_phrase([1, 4, (1, 2), 5, 1], "C") — verified against the rules
CADENCE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("I6/4", ("G3", "E4", "G4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
CADENCE_X = (6.0, 13.0, 20.0, 27.0, 33.0)


class SixFourCadence(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The six-four chord", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)

        # {[2]} Checkpoint: the fifth in the bass, doubled
        alone, alone_extras = _chord(self, staves, ("G3", "E4", "G4", "C5"), 20.0, "I6/4")
        caption = Text(
            "the fifth in the bass — unstable, so its bass is doubled",
            font_size=26,
            color=HIGHLIGHT,
        )
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            alone["G3"].animate.set_color(HIGHLIGHT),
            alone["G4"].animate.set_color(HIGHLIGHT),
            FadeIn(caption),
        )
        self.wait(1.5)
        self.play(
            FadeOut(VGroup(*alone.values())), FadeOut(alone_extras), FadeOut(caption)
        )

        # {[3]} Checkpoint: the cadence, chord by chord
        chords = {}
        for (label_text, pitches), x in zip(CADENCE, CADENCE_X):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        self.wait(0.5)

        # {[4]} Checkpoint: the bass steps in and stands still
        bass_caption = Text(
            "the bass steps to G — and stays for V", font_size=26, color=HIGHLIGHT
        )
        bass_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        step_arrow = Arrow(
            chords[13.0]["F3"].get_center(),
            chords[20.0]["G3"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        stay_arrow = Arrow(
            chords[20.0]["G3"].get_center(),
            chords[27.0]["G3"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        self.play(
            chords[20.0]["G3"].animate.set_color(HIGHLIGHT),
            chords[27.0]["G3"].animate.set_color(HIGHLIGHT),
            FadeIn(step_arrow),
            FadeIn(stay_arrow),
            FadeIn(bass_caption),
        )
        self.wait(1.2)

        # {[5]} Checkpoint: the upper voices settle into V
        self.play(FadeOut(bass_caption))
        settle_caption = Text(
            "over the standing bass: C falls to B, E falls to D", font_size=26, color=BLUE
        )
        settle_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        settle_arrows = VGroup(
            Arrow(
                chords[20.0]["C5"].get_center(),
                chords[27.0]["B4"].get_center(),
                buff=0.2,
                fill_color=BLUE,
            ),
            Arrow(
                chords[20.0]["E4"].get_center(),
                chords[27.0]["D4"].get_center(),
                buff=0.2,
                fill_color=BLUE,
            ),
        )
        add_chord_sequence_sound(
            self,
            [list(CADENCE[2][1]), list(CADENCE[3][1])],
            chord_duration=1.2,
        )
        self.play(
            chords[27.0]["B4"].animate.set_color(BLUE),
            chords[27.0]["D4"].animate.set_color(BLUE),
            FadeIn(settle_arrows, lag_ratio=0.3),
            FadeIn(settle_caption),
        )
        self.wait(1.5)

        # {[6]} Checkpoint: the whole close
        self.play(FadeOut(settle_caption))
        closing = Text("the six-four announces the cadence", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in CADENCE], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(4.5)


# realize_phrase([1, (5, 1), (1, 1)], "C") — one chain covers cases 2 and 3
CHAIN = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("V6", ("B2", "D4", "G4", "D5")),
    ("I6", ("E3", "C4", "G4", "G5")),
)
BAD_IV6 = ("A2", "C4", "F4", "A4")  # doubled bass, outer voices land in octaves


class ConnectingSixthChords(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Connecting sixth chords", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)

        # {[2]} Checkpoint: the laws are the old ones, plus one duty
        checklist = VGroup(
            Text("band stays — shortest way — no open parallels", font_size=24),
            Text("new: choose the doubling — never the bass tone", font_size=24, color=HIGHLIGHT),
        ).arrange(DOWN, buff=0.25)
        checklist.next_to(staves["bass"].lines, DOWN, buff=1.1)
        self.play(FadeIn(checklist))
        self.wait(1.2)
        self.play(FadeOut(checklist))

        # {[3]} Checkpoint: case 1 — the same chord changes position
        case1_caption = Text(
            "same chord, new position: bass leaps, tenor restores the double",
            font_size=24,
        )
        case1_caption.next_to(staves["bass"].lines, DOWN, buff=1.1)
        c1_a, c1_a_extras = _chord(self, staves, ("C3", "E4", "G4", "C5"), 5.0, "I", duration=1.0)
        c1_b, c1_b_extras = _chord(self, staves, ("E3", "C4", "G4", "C5"), 11.0, "I6", duration=1.0)
        case1_arrows = VGroup(
            Arrow(c1_a["C3"].get_center(), c1_b["E3"].get_center(), buff=0.2, fill_color=HIGHLIGHT),
            Arrow(c1_a["E4"].get_center(), c1_b["C4"].get_center(), buff=0.2, fill_color=BLUE),
        )
        self.play(FadeIn(case1_arrows, lag_ratio=0.3), FadeIn(case1_caption))
        add_chord_sequence_sound(
            self, [["C3", "E4", "G4", "C5"], ["E3", "C4", "G4", "C5"]], chord_duration=1.1
        )
        self.wait(2.4)
        self.play(FadeOut(case1_caption))

        # {[4]} Checkpoint: case 2 — triad to a sixth chord of another degree
        case2_caption = Text(
            "another degree: hold the band, step the rest", font_size=24, color=BLUE
        )
        case2_caption.next_to(staves["bass"].lines, DOWN, buff=1.1)
        chain_heads = []
        chain_extras = VGroup()
        for (label_text, pitches), x in zip(CHAIN, (19.0, 25.0, 31.0)):
            heads, extras = _chord(self, staves, pitches, x, label_text, sound=False)
            chain_heads.append(heads)
            chain_extras.add(extras)
        add_chord_sequence_sound(
            self, [list(CHAIN[0][1]), list(CHAIN[1][1])], chord_duration=1.1
        )
        case2_marks = VGroup(
            Arrow(chain_heads[0]["G4"].get_center(), chain_heads[1]["G4"].get_center(), buff=0.2, fill_color=HIGHLIGHT),
            Arrow(chain_heads[0]["E4"].get_center(), chain_heads[1]["D4"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(chain_heads[0]["C5"].get_center(), chain_heads[1]["D5"].get_center(), buff=0.2, fill_color=BLUE),
        )
        self.play(FadeIn(case2_marks, lag_ratio=0.2), FadeIn(case2_caption))
        self.wait(2.0)
        self.play(FadeOut(case2_caption))

        # {[5]} Checkpoint: case 3 — sixth chord to sixth chord
        case3_caption = Text(
            "sixth to sixth: same laws — the bass walks its own melody",
            font_size=24,
        )
        case3_caption.next_to(staves["bass"].lines, DOWN, buff=1.1)
        case3_marks = VGroup(
            Arrow(chain_heads[1]["G4"].get_center(), chain_heads[2]["G4"].get_center(), buff=0.2, fill_color=HIGHLIGHT),
            Arrow(chain_heads[1]["D4"].get_center(), chain_heads[2]["C4"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(chain_heads[1]["B2"].get_center(), chain_heads[2]["E3"].get_center(), buff=0.2, fill_color=BLUE),
        )
        add_chord_sequence_sound(
            self, [list(CHAIN[1][1]), list(CHAIN[2][1])], chord_duration=1.1
        )
        self.play(FadeIn(case3_marks, lag_ratio=0.2), FadeIn(case3_caption))
        self.wait(2.0)

        # {[6]} Checkpoint: the trap — a doubled bass invites octaves
        fade_targets = [
            case1_arrows,
            case2_marks,
            case3_marks,
            case3_caption,
            c1_a_extras,
            c1_b_extras,
            chain_extras,
        ]
        for heads in (c1_a, c1_b, *chain_heads):
            fade_targets.extend(heads.values())
        self.play(*(FadeOut(m) for m in fade_targets))
        trap_i, _ = _chord(self, staves, ("C3", "E4", "G4", "C5"), 12.0, "I", sound=False)
        trap_heads, trap_ledgers = place_satb(staves, BAD_IV6, 20.0)
        trap_label = Text("not this", font_size=24, color=RED)
        trap_label.move_to(staves["bass"].point_for(20.6, -6))
        for head in trap_heads.values():
            head.set_color(RED)
        trap_arrows = VGroup(
            Arrow(trap_i["C3"].get_center(), trap_heads["A2"].get_center(), buff=0.2, fill_color=RED),
            Arrow(trap_i["C5"].get_center(), trap_heads["A4"].get_center(), buff=0.2, fill_color=RED),
        )
        trap_caption = Text(
            "the bass tone doubled — and the outer voices land in octaves",
            font_size=24,
            color=RED,
        )
        trap_caption.next_to(staves["bass"].lines, DOWN, buff=1.1)
        add_chord_sequence_sound(
            self, [["C3", "E4", "G4", "C5"], list(BAD_IV6)], chord_duration=1.1
        )
        self.play(
            FadeIn(VGroup(trap_ledgers, *trap_heads.values()), lag_ratio=0.15),
            FadeIn(trap_arrows, lag_ratio=0.3),
            FadeIn(trap_label),
            FadeIn(trap_caption),
        )
        self.wait(2.0)

        # {[7]} Checkpoint: closing rule
        self.play(FadeOut(trap_caption))
        closing = Text(
            "same laws, freer bass — give the double to the root or fifth",
            font_size=26,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.1)
        self.play(FadeIn(closing))
        self.wait(1.5)
