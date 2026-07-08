"""Module 03 lessons: four-part setting, the harmonic band, the shortest way.

Render (any of the three):
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/03-connecting-chords/scenes.py FourPartSetting -w -l
"""

from manimlib import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    FadeIn,
    FadeOut,
    Scene,
    Text,
    VGroup,
    Write,
)

from theoria.audio import add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead
from theoria.notation.staff import Staff, grand_staff, place_satb
from theoria.theme import BLUE, HIGHLIGHT, INK, MUTED, RED


def _grand_staff(scene) -> dict[str, Staff]:
    """Shared grand staff, written to the scene."""
    staves = grand_staff()
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef")))
    return staves


_place_satb = place_satb


class FourPartSetting(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("Setting a chord in four parts", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand_staff(self)

        # {[2]} Checkpoint: C major in SATB, root doubled
        octave_pos = ("C3", "E4", "G4", "C5")
        heads, ledgers = _place_satb(staves, octave_pos, 8.0)
        voice_names = {"C5": "S", "G4": "A", "E4": "T", "C3": "B"}
        labels = VGroup()
        for pitch, name in voice_names.items():
            label = Text(name, font_size=22, color=MUTED)
            label.next_to(heads[pitch], LEFT, buff=0.25)
            labels.add(label)
        add_pitches_sound(self, list(octave_pos), duration=2.0)
        self.play(
            FadeIn(VGroup(ledgers, *heads.values()), lag_ratio=0.15, scale=0.8),
            FadeIn(labels),
            run_time=1.2,
        )
        doubling = Text("the root is doubled", font_size=26, color=HIGHLIGHT)
        doubling.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(
            heads["C3"].animate.set_color(HIGHLIGHT),
            heads["C5"].animate.set_color(HIGHLIGHT),
            FadeIn(doubling),
        )
        self.wait(1.0)

        # {[3]} Checkpoint: octave, fifth and third position (8, 5, 3)
        self.play(FadeOut(doubling))
        positions = (
            ("fifth position (5)", ("C3", "C4", "E4", "G4"), "G4", 19.5),
            ("third position (3)", ("C3", "G3", "C5", "E5"), "E5", 30.0),
        )
        position_label = Text("octave position (8)", font_size=20)
        position_label.move_to(staves["bass"].point_for(9.0, -8))
        self.play(FadeIn(position_label), heads["C5"].animate.set_color(BLUE))
        for caption, pitches, soprano, x in positions:
            chord_heads, chord_ledgers = _place_satb(staves, pitches, x)
            chord_heads[soprano].set_color(BLUE)
            label = Text(caption, font_size=20)
            label.move_to(staves["bass"].point_for(x + 1.0, -8))
            add_pitches_sound(self, list(pitches), duration=1.5)
            self.play(
                FadeIn(VGroup(chord_ledgers, *chord_heads.values()), lag_ratio=0.15),
                FadeIn(label),
                run_time=1.0,
            )
            self.wait(0.4)

        # {[4]} Checkpoint: closing rule
        closing = Text(
            "root in the bass, root doubled — the soprano chooses the face",
            font_size=26,
        )
        closing.next_to(staves["bass"].lines, DOWN, buff=1.6)
        self.play(FadeIn(closing))
        self.wait(1.5)


class HarmonicBand(Scene):
    def construct(self):
        # {[1]} Checkpoint: title
        title = Text("The harmonic band", font_size=40).to_edge(UP)
        self.play(Write(title))

        # {[2]} Checkpoint: staff with the I and IV triads
        staff = Staff(width_ss=30, staff_space=0.32)
        staff.center()
        staff.shift(UP * 0.6)
        self.play(Write(staff.lines))
        clef = staff.clef("gClef")
        self.play(Write(clef))

        chord_specs = ((8.0, ("C4", "E4", "G4"), "I"), (20.0, ("C4", "F4", "A4"), "IV"))
        chords = {}
        for x, pitches, label_text in chord_specs:
            heads = {}
            ledgers = VGroup()
            for pitch in pitches:
                step = diatonic_steps_from(pitch)
                ledgers.add(staff.ledger_lines(x, step))
                head = Notehead("half", staff_space=staff.staff_space)
                staff.place(head, x, step)
                heads[pitch] = head
            label = Text(label_text, font_size=28)
            label.move_to(staff.point_for(x + 0.6, -6))
            chords[label_text] = heads
            add_pitches_sound(self, list(pitches), duration=1.5)
            self.play(
                FadeIn(VGroup(ledgers, *heads.values()), lag_ratio=0.2, scale=0.8),
                FadeIn(label),
                run_time=0.9,
            )
        self.wait(0.5)

        # {[3]} Checkpoint: highlight the shared tone C — the harmonic band
        band_label = Text("the shared tone stays", font_size=28, color=HIGHLIGHT)
        band_label.next_to(staff.lines, DOWN, buff=1.7)
        add_pitches_sound(self, ["C4"], duration=2.0)
        self.play(
            chords["I"]["C4"].animate.set_color(HIGHLIGHT),
            chords["IV"]["C4"].animate.set_color(HIGHLIGHT),
            FadeIn(band_label),
        )
        band_line = Arrow(
            chords["I"]["C4"].get_center(),
            chords["IV"]["C4"].get_center(),
            buff=0.25,
            fill_color=HIGHLIGHT,
        )
        self.play(FadeIn(band_line))
        self.wait(0.5)

        # {[4]} Checkpoint: the other voices take the shortest way
        step_label = Text("the others step: E to F, G to A", font_size=28, color=BLUE)
        step_label.next_to(band_label, DOWN, buff=0.3)
        arrows = VGroup(
            *(
                Arrow(
                    chords["I"][src].get_center(),
                    chords["IV"][dst].get_center(),
                    buff=0.25,
                    fill_color=BLUE,
                )
                for src, dst in (("E4", "F4"), ("G4", "A4"))
            )
        )
        add_pitches_sound(self, ["E4", "F4"], duration=0.8, qpm=90)
        add_pitches_sound(self, ["G4", "A4"], duration=0.8, qpm=90)
        self.play(
            chords["I"]["E4"].animate.set_color(BLUE),
            chords["IV"]["F4"].animate.set_color(BLUE),
            chords["I"]["G4"].animate.set_color(BLUE),
            chords["IV"]["A4"].animate.set_color(BLUE),
            FadeIn(arrows, lag_ratio=0.3),
            FadeIn(step_label),
        )
        self.wait(1.0)

        # {[5]} Checkpoint: the band map — who connects with I?
        self.play(FadeOut(band_label), FadeOut(step_label))
        entries = VGroup()
        for degree, shares in (
            ("ii", False),
            ("iii", True),
            ("IV", True),
            ("V", True),
            ("vi", True),
            ("vii°", False),
        ):
            color = BLUE if shares else MUTED
            mark = "✓" if shares else "—"
            entry = VGroup(
                Text(degree, font_size=30, color=color),
                Text(mark, font_size=26, color=color),
            ).arrange(DOWN, buff=0.2)
            entries.add(entry)
        entries.arrange(RIGHT, buff=0.8)
        entries.next_to(staff.lines, DOWN, buff=1.5)
        map_caption = Text(
            "I shares a tone with all degrees except its neighbours",
            font_size=24,
        )
        map_caption.next_to(entries, DOWN, buff=0.45)
        self.play(FadeIn(entries, lag_ratio=0.15), run_time=1.5)
        self.play(FadeIn(map_caption))
        self.wait(1.5)


class ShortestWay(Scene):
    def construct(self):
        # {[1]} Checkpoint: title and I in four parts
        title = Text("The shortest way", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves = _grand_staff(self)

        i_chord = ("C3", "E4", "G4", "C5")
        i_heads, i_ledgers = _place_satb(staves, i_chord, 7.0)
        i_label = Text("I", font_size=28)
        i_label.move_to(staves["bass"].point_for(7.6, -6))
        add_pitches_sound(self, list(i_chord), duration=2.0)
        self.play(
            FadeIn(VGroup(i_ledgers, *i_heads.values()), lag_ratio=0.15, scale=0.8),
            FadeIn(i_label),
            run_time=1.2,
        )

        # {[2]} Checkpoint: the procedure, step by step, arriving on IV
        checklist = VGroup(
            Text("1. the bass takes the new root", font_size=24),
            Text("2. find the band — it stays", font_size=24, color=HIGHLIGHT),
            Text("3. every other voice: nearest tone", font_size=24, color=BLUE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        checklist.next_to(staves["bass"].lines, DOWN, buff=1.1)
        checklist.shift(LEFT * 2.5)

        iv_chord = ("F3", "F4", "A4", "C5")
        iv_heads, iv_ledgers = _place_satb(staves, iv_chord, 16.0)
        iv_label = Text("IV", font_size=28)
        iv_label.move_to(staves["bass"].point_for(16.6, -6))

        self.play(FadeIn(checklist[0]))
        bass_arrow = Arrow(
            i_heads["C3"].get_center(),
            iv_heads["F3"].get_center(),
            buff=0.25,
            fill_color=INK,
        )
        add_pitches_sound(self, ["F3"], duration=1.0)
        self.play(
            FadeIn(VGroup(iv_ledgers, iv_heads["F3"]), scale=0.8),
            FadeIn(bass_arrow),
            FadeIn(iv_label),
        )
        self.play(FadeIn(checklist[1]))
        band_arrow = Arrow(
            i_heads["C5"].get_center(),
            iv_heads["C5"].get_center(),
            buff=0.25,
            fill_color=HIGHLIGHT,
        )
        add_pitches_sound(self, ["C5"], duration=1.0)
        self.play(
            i_heads["C5"].animate.set_color(HIGHLIGHT),
            FadeIn(iv_heads["C5"]),
            iv_heads["C5"].animate.set_color(HIGHLIGHT),
            FadeIn(band_arrow),
        )
        self.play(FadeIn(checklist[2]))
        step_arrows = VGroup(
            *(
                Arrow(
                    i_heads[src].get_center(),
                    iv_heads[dst].get_center(),
                    buff=0.25,
                    fill_color=BLUE,
                )
                for src, dst in (("E4", "F4"), ("G4", "A4"))
            )
        )
        add_pitches_sound(self, ["F4", "A4"], duration=1.0)
        self.play(
            FadeIn(VGroup(iv_heads["F4"], iv_heads["A4"]), scale=0.8),
            iv_heads["F4"].animate.set_color(BLUE),
            iv_heads["A4"].animate.set_color(BLUE),
            FadeIn(step_arrows, lag_ratio=0.3),
        )

        # {[3]} Checkpoint: hear the connection
        add_pitches_sound(self, list(i_chord), duration=1.0)
        self.wait(1.0)
        add_pitches_sound(self, list(iv_chord), duration=1.5)
        self.wait(1.3)

        # {[4]} Checkpoint: the wrong way — parallel motion
        self.play(FadeOut(checklist))
        wrong_chord = ("F3", "A4", "C5", "F5")
        wrong_heads, wrong_ledgers = _place_satb(staves, wrong_chord, 27.0)
        wrong_label = Text("not this", font_size=24, color=RED)
        wrong_label.move_to(staves["bass"].point_for(27.4, -6))
        wrong_arrows = VGroup(
            *(
                Arrow(
                    i_heads[src].get_center(),
                    wrong_heads[dst].get_center(),
                    buff=0.25,
                    fill_color=RED,
                )
                for src, dst in (
                    ("C3", "F3"),
                    ("E4", "A4"),
                    ("G4", "C5"),
                    ("C5", "F5"),
                )
            )
        )
        for head in wrong_heads.values():
            head.set_color(RED)
        add_pitches_sound(self, list(wrong_chord), duration=1.5)
        self.play(
            FadeIn(VGroup(wrong_ledgers, *wrong_heads.values()), lag_ratio=0.15),
            FadeIn(wrong_arrows, lag_ratio=0.2),
            FadeIn(wrong_label),
        )
        warning = Text(
            "every voice climbs in parallel — open fifths and octaves, forbidden",
            font_size=24,
            color=RED,
        )
        warning.next_to(staves["bass"].lines, DOWN, buff=1.3)
        self.play(FadeIn(warning))
        self.wait(1.2)

        # {[5]} Checkpoint: closing rule
        self.play(FadeOut(warning))
        closing = Text("hold the band — take the shortest way", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.3)
        add_pitches_sound(self, list(i_chord), duration=1.0)
        self.play(FadeIn(closing))
        self.wait(1.0)
        add_pitches_sound(self, list(iv_chord), duration=2.0)
        self.wait(1.8)
