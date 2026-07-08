"""Module 07 lessons: the minor key, its triads, connections, and sevenths.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/07-minor-mode/scenes.py TheMinorKey -w -l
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

from theoria.audio import add_chord_sequence_sound, add_pitches_sound, add_sequence_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import NamedNotehead, SmuflGlyph
from theoria.notation.staff import Staff, grand_staff, place_satb
from theoria.theme import BLUE, HIGHLIGHT, ORANGE, RED

ASCENDING = ("A4", "B4", "C5", "D5", "E5", "F#5", "G#5", "A5")
DESCENDING = ("A5", "G5", "F5", "E5", "D5", "C5", "B4", "A4")


def _grand(scene):
    staves = grand_staff()
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(
        Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
    )
    return staves


def _chord(scene, staves, pitches, x, label_text, sound=True, duration=1.2):
    heads, extras = place_satb(staves, pitches, x)
    label = Text(label_text, font_size=26)
    label.move_to(staves["bass"].point_for(x + 0.7, -6))
    if sound:
        add_pitches_sound(scene, list(pitches), duration=duration)
    scene.play(
        FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
        FadeIn(label),
        run_time=0.9,
    )
    return heads, VGroup(extras, label)


def _scale_row(staff: Staff, pitches, x_start=5.0, spacing=3.4):
    """Named noteheads (+ sharps) for a scale row. Returns (heads, group)."""
    heads = []
    group = VGroup()
    for i, pitch in enumerate(pitches):
        x = x_start + i * spacing
        step = diatonic_steps_from(pitch)
        group.add(staff.ledger_lines(x, step))
        head = NamedNotehead(pitch[0], staff_space=staff.staff_space)
        staff.place(head, x, step)
        heads.append(head)
        group.add(head)
        if "#" in pitch:
            sharp = SmuflGlyph("accidentalSharp", staff_space=staff.staff_space)
            staff.place(sharp, x - 1.2, step)
            group.add(sharp)
    return heads, group


class TheMinorKey(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The minor key has two faces", font_size=40).to_edge(UP)
        self.play(Write(title))
        staff = Staff(width_ss=30, staff_space=0.3)
        staff.center()
        staff.shift(UP * 0.6)
        self.play(Write(staff.lines))
        self.play(Write(staff.clef("gClef")))

        # {[2]} Checkpoint: the way up — raised sixth and seventh
        up_heads, up_group = _scale_row(staff, ASCENDING)
        add_sequence_sound(self, list(ASCENDING), note_duration=0.45, qpm=60)
        self.play(FadeIn(up_group, lag_ratio=0.12, scale=0.85), run_time=3.4)
        up_caption = Text(
            "the way up: raised — they lead to the tonic", font_size=26, color=ORANGE
        )
        up_caption.next_to(staff.lines, DOWN, buff=1.6)
        arrows_up = VGroup(
            *(
                Arrow(
                    head.get_center() + DOWN * 0.55,
                    head.get_center() + UP * 0.35,
                    buff=0.0,
                    fill_color=ORANGE,
                )
                for head in (up_heads[5], up_heads[6])
            )
        )
        self.play(
            up_heads[5].animate.set_color(ORANGE),
            up_heads[6].animate.set_color(ORANGE),
            FadeIn(arrows_up),
            FadeIn(up_caption),
        )
        self.wait(1.2)
        self.play(FadeOut(up_group), FadeOut(arrows_up), FadeOut(up_caption))

        # {[3]} Checkpoint: the way down — natural forms
        down_heads, down_group = _scale_row(staff, DESCENDING)
        add_sequence_sound(self, list(DESCENDING), note_duration=0.45, qpm=60)
        self.play(FadeIn(down_group, lag_ratio=0.12, scale=0.85), run_time=3.4)
        down_caption = Text(
            "the way down: natural — they lead away", font_size=26, color=BLUE
        )
        down_caption.next_to(staff.lines, DOWN, buff=1.6)
        arrows_down = VGroup(
            *(
                Arrow(
                    head.get_center() + UP * 0.55,
                    head.get_center() + DOWN * 0.35,
                    buff=0.0,
                    fill_color=BLUE,
                )
                for head in (down_heads[1], down_heads[2])
            )
        )
        self.play(
            down_heads[1].animate.set_color(BLUE),
            down_heads[2].animate.set_color(BLUE),
            FadeIn(arrows_down),
            FadeIn(down_caption),
        )
        self.wait(1.2)

        # {[4]} Checkpoint: the forbidden step — the augmented second
        self.play(FadeOut(down_caption))
        aug_heads, aug_group = _scale_row(staff, ("F5", "G#5"), x_start=12.0, spacing=4.0)
        for head in aug_heads:
            head.set_color(RED)
        self.play(FadeOut(down_group), FadeOut(arrows_down))
        aug_caption = Text(
            "never this: F to G sharp — the augmented second", font_size=26, color=RED
        )
        aug_caption.next_to(staff.lines, DOWN, buff=1.6)
        add_sequence_sound(self, ["F5", "G#5"], note_duration=0.8, qpm=60)
        self.play(FadeIn(aug_group, scale=0.85), FadeIn(aug_caption))
        self.wait(1.5)

        # {[5]} Checkpoint: closing rule
        self.play(FadeOut(aug_caption))
        closing = Text("four turning points, one face at a time", font_size=28)
        closing.next_to(staff.lines, DOWN, buff=1.6)
        self.play(FadeIn(closing))
        self.wait(1.5)


MINOR_TRIADS = (
    ("i", ("A3", "C4", "E4"), "minor"),
    ("ii°", ("B3", "D4", "F4"), "dim."),
    ("III", ("C4", "E4", "G4"), "major"),
    ("iv", ("D4", "F4", "A4"), "minor"),
    ("V", ("E4", "G#4", "B4"), "major"),
    ("VI", ("F4", "A4", "C5"), "major"),
    ("vii°", ("G#4", "B4", "D5"), "dim."),
)


class MinorTriads(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The triads of the minor key", font_size=40).to_edge(UP)
        self.play(Write(title))
        staff = Staff(width_ss=30, staff_space=0.3)
        staff.center()
        staff.shift(UP * 0.6)
        self.play(Write(staff.lines))
        self.play(Write(staff.clef("gClef")))

        # {[2]} Checkpoint: the seven triads, sounded one by one
        for i, (label_text, pitches, quality) in enumerate(MINOR_TRIADS):
            x = 5.0 + i * 3.6
            group = VGroup()
            for pitch in pitches:
                step = diatonic_steps_from(pitch)
                group.add(staff.ledger_lines(x, step))
                head = NamedNotehead(pitch[0], staff_space=staff.staff_space)
                staff.place(head, x, step)
                if "#" in pitch:
                    head.set_color(ORANGE)
                    sharp = SmuflGlyph(
                        "accidentalSharp", staff_space=staff.staff_space, color=ORANGE
                    )
                    staff.place(sharp, x - 1.2, step)
                    group.add(sharp)
                group.add(head)
            label = Text(label_text, font_size=24)
            label.move_to(staff.point_for(x + 0.6, -7))
            quality_label = Text(quality, font_size=18)
            quality_label.move_to(staff.point_for(x + 0.6, -9.5))
            group.add(label, quality_label)
            add_pitches_sound(self, list(pitches), duration=0.9, qpm=90)
            self.play(FadeIn(group, lag_ratio=0.2, scale=0.85), run_time=0.6)
        self.wait(0.8)

        # {[3]} Checkpoint: the raised leading tone in V and VII
        caption = Text(
            "V and VII carry the raised leading tone — minor's engine",
            font_size=26,
            color=ORANGE,
        )
        caption.next_to(staff.lines, DOWN, buff=2.2)
        self.play(FadeIn(caption))
        add_chord_sequence_sound(
            self, [["E4", "G#4", "B4"], ["A3", "C4", "E4"]], chord_duration=1.2
        )
        self.wait(2.6)

        # {[4]} Checkpoint: closing
        self.play(FadeOut(caption))
        closing = Text("same laws — the turning points steer the voices", font_size=26)
        closing.next_to(staff.lines, DOWN, buff=2.2)
        self.play(FadeIn(closing))
        self.wait(1.5)


# realize_phrase([1, 4, 5, 1], "a") — verified against the rules
MINOR_PHRASE = (
    ("i", ("A2", "E4", "A4", "C5")),
    ("iv", ("D3", "D4", "A4", "F5")),
    ("V", ("E3", "B3", "G#4", "E5")),
    ("i", ("A3", "C4", "A4", "E5")),
)
PHRASE_X = (6.0, 14.0, 22.0, 30.0)


class MinorConnections(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the phrase
        title = Text("Connections in minor", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)
        chords = {}
        for (label_text, pitches), x in zip(MINOR_PHRASE, PHRASE_X):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        self.wait(0.5)

        # {[2]} Checkpoint: the natural sixth falls
        fall_caption = Text(
            "the natural sixth, F — it falls to E", font_size=26, color=BLUE
        )
        fall_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        fall_arrow = Arrow(
            chords[14.0]["F5"].get_center(),
            chords[22.0]["E5"].get_center(),
            buff=0.2,
            fill_color=BLUE,
        )
        self.play(
            chords[14.0]["F5"].animate.set_color(BLUE),
            chords[22.0]["E5"].animate.set_color(BLUE),
            FadeIn(fall_arrow),
            FadeIn(fall_caption),
        )
        self.wait(1.2)

        # {[3]} Checkpoint: the raised seventh rises
        self.play(FadeOut(fall_caption))
        rise_caption = Text(
            "the raised seventh, G sharp — it rises to A", font_size=26, color=ORANGE
        )
        rise_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        rise_arrow = Arrow(
            chords[22.0]["G#4"].get_center(),
            chords[30.0]["A4"].get_center(),
            buff=0.2,
            fill_color=ORANGE,
        )
        self.play(
            chords[22.0]["G#4"].animate.set_color(ORANGE),
            chords[30.0]["A4"].animate.set_color(ORANGE),
            FadeIn(rise_arrow),
            FadeIn(rise_caption),
        )
        self.wait(1.2)

        # {[4]} Checkpoint: the phrase heard whole
        self.play(FadeOut(rise_caption))
        closing = Text("two turning points, two prescribed paths", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in MINOR_PHRASE], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(3.8)


# realize_phrase([1, (2, "7"), (5, "7"), 1], "a") — verified against the rules
MINOR_SEVENTHS = (
    ("i", ("A2", "E4", "A4", "C5")),
    ("iiø7", ("B2", "F4", "A4", "D5")),
    ("V7", ("E3", "E4", "G#4", "D5")),
    ("i", ("A3", "E4", "A4", "C5")),
)


class MinorSevenths(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and the workhorse chain
        title = Text("Seventh chords in minor", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand(self)
        chords = {}
        for (label_text, pitches), x in zip(MINOR_SEVENTHS, PHRASE_X):
            chords[x], _ = _chord(self, staves, pitches, x, label_text, duration=1.0)
        self.wait(0.5)

        # {[2]} Checkpoint: the sevenths fall, each prepared by the last
        falls = VGroup(
            Arrow(chords[14.0]["A4"].get_center(), chords[22.0]["G#4"].get_center(), buff=0.2, fill_color=BLUE),
            Arrow(chords[22.0]["D5"].get_center(), chords[30.0]["C5"].get_center(), buff=0.2, fill_color=BLUE),
        )
        hold = Arrow(
            chords[14.0]["D5"].get_center(),
            chords[22.0]["D5"].get_center(),
            buff=0.2,
            fill_color=HIGHLIGHT,
        )
        duty_caption = Text(
            "each seventh falls — onto the leading tone, onto the third",
            font_size=26,
        )
        duty_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(hold), FadeIn(falls, lag_ratio=0.3), FadeIn(duty_caption))
        self.wait(1.5)

        # {[3]} Checkpoint: the leading tone rises home
        self.play(FadeOut(duty_caption))
        rise_caption = Text("and G sharp rises home", font_size=26, color=ORANGE)
        rise_caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        rise_arrow = Arrow(
            chords[22.0]["G#4"].get_center(),
            chords[30.0]["A4"].get_center(),
            buff=0.2,
            fill_color=ORANGE,
        )
        self.play(
            chords[22.0]["G#4"].animate.set_color(ORANGE),
            chords[30.0]["A4"].animate.set_color(ORANGE),
            FadeIn(rise_arrow),
            FadeIn(rise_caption),
        )
        self.wait(1.2)

        # {[4]} Checkpoint: the chain heard whole
        self.play(FadeOut(rise_caption))
        closing = Text("duties and turning points together: minor harmony", font_size=26)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(
            self, [list(p) for _, p in MINOR_SEVENTHS], chord_duration=1.0
        )
        self.play(FadeIn(closing))
        self.wait(3.8)
