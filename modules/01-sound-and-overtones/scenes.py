"""Module 01 lessons (Harmonielehre ch. III and the opening of ch. IV): the
overtone series, consonance and dissonance as near and far overtones, the
two fifths around every tone, and the major scale built from them.

One idea per video; every word on screen comes from content/<lang>/.
No four-part chords here (so no CHORD_EXAMPLES): the music is single
tones and intervals on big staves with note-name noteheads.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/01-sound-and-overtones/scenes.py ToneIsAChord -w -l
"""

import numpy as np
from manimlib import DOWN, UP, Arrow, FadeIn, FadeOut, Rectangle, VGroup

from theoria.audio import add_pitches_sound, add_sequence_sound
from theoria.notation.glyphs import SmuflGlyph
from theoria.notation.lesson import LABEL_SIZE, LessonScene, NoteRow, play_row, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, ORANGE

# the overtones of great C (Harmonielehre p. 20: c, g, c1, e1, g1, (b1), c2 ...)
PARTIALS = ("C2", "C3", "G3", "C4", "E4", "G4", "B-4", "C5")
BASS_PARTIALS = 3  # partials 1-3 sit on the bass staff, 4-8 on the treble
OUT_OF_TUNE = 6  # index of partial 7: flat against our notation


class SeriesStaff(VGroup):
    """The overtone series on a braced two-staff system: two aligned
    note-name NoteRows (bass: partials 1-3, treble: 4-8) and the partial
    numbers above the treble staff (out of the way of the low C's ledger
    lines and the caption band)."""

    def __init__(self, pitches=PARTIALS, staff_space=0.36, spacing_ss=3.5, treble_y=2.0, bass_y=-0.5):
        super().__init__()
        n = len(pitches)
        split = BASS_PARTIALS
        common = dict(staff_space=staff_space, spacing_ss=spacing_ss, duration="whole", named=True)
        self.treble = NoteRow([p if i >= split else None for i, p in enumerate(pitches)], clef="treble", **common)
        self.bass = NoteRow([p if i < split else None for i, p in enumerate(pitches)], clef="bass", **common)
        self.treble.place(0.0, treble_y)
        self.bass.place(0.0, bass_y)
        top = self.treble.staff.get_top()[1]
        bottom = self.bass.staff.get_bottom()[1]
        left = self.treble.staff.get_left()[0]
        line = Rectangle(width=0.03, height=top - bottom, fill_color=INK, fill_opacity=1.0, stroke_width=0)
        line.move_to(np.array([left, (top + bottom) / 2, 0.0]))
        brace = SmuflGlyph("brace", staff_space=staff_space)
        brace.stretch_to_fit_height(top - bottom).set_width(0.26, stretch=True)
        brace.move_to(np.array([left - 0.2, (top + bottom) / 2, 0.0]))
        self.frame = VGroup(self.treble.staff, self.treble.clef, self.bass.staff, self.bass.clef, line, brace)
        self.notes = [(self.bass if i < split else self.treble).notes[i] for i in range(n)]
        number_y = top + 0.45
        self.numbers = VGroup(*(
            words(str(i + 1), 30, MUTED, weight="BOLD").move_to(np.array([self.notes[i][0].get_center()[0], number_y, 0.0]))
            for i in range(n)
        ))
        self.add(self.frame, *self.notes, self.numbers)

    def note(self, i: int) -> VGroup:
        return self.notes[i]


class ToneIsAChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title
        self.title(tag=True)

        # {[2]} Checkpoint: one low C — it sounds like a single tone
        series = SeriesStaff()
        series.note(OUT_OF_TUNE).set_color(MUTED)
        self.play(FadeIn(series.frame), run_time=0.5)
        self.play(FadeIn(series.note(0), shift=DOWN * 0.1), run_time=0.4)
        self.say("one")
        add_pitches_sound(self, [PARTIALS[0]], duration=3.0)
        self.wait(3.0)
        self.settle(0.3)

        # {[3]} Checkpoint: the overtones appear above it, one by one, each heard
        self.say("above")
        for i in range(1, len(PARTIALS)):
            self.play(FadeIn(series.note(i), shift=DOWN * 0.1), FadeIn(series.numbers[i]), run_time=0.3)
            if i != OUT_OF_TUNE:
                add_pitches_sound(self, [PARTIALS[i]], duration=0.9)
            self.wait(0.7)
        self.settle(0.3)

        # {[4]} Checkpoint: the numbers — the fundamental is number 1
        series.note(0).set_color(HIGHLIGHT)
        series.numbers[0].set_color(HIGHLIGHT)
        self.play(FadeIn(series.numbers[0], scale=1.4), run_time=0.4)
        add_pitches_sound(self, [PARTIALS[0]], duration=1.5)
        self.caption("numbers")
        series.note(0).set_color(INK)
        series.numbers[0].set_color(MUTED)

        # {[5]} Checkpoint: number 7 is out of tune with our notes (grey)
        series.note(OUT_OF_TUNE).set_color(ORANGE)
        series.numbers[OUT_OF_TUNE].set_color(ORANGE)
        self.caption("seventh")
        series.note(OUT_OF_TUNE).set_color(MUTED)
        series.numbers[OUT_OF_TUNE].set_color(MUTED)

        # {[6]} Checkpoint: all of them at once — a chord inside one tone
        sounding = [i for i in range(len(PARTIALS)) if i != OUT_OF_TUNE]
        self.say("together")
        for i in sounding:
            series.note(i).set_color(HIGHLIGHT)
        add_pitches_sound(self, [PARTIALS[i] for i in sounding], duration=3.5)
        self.wait(3.5)
        self.settle(0.2)
        self.caption("chord", extra=0.5)

        # {[7]} Checkpoint: remember
        self.remember()


# the intervals over C with their overtone numbers (lowest tone first)
NEAR_FAR = (
    (("C4", "C5"), "1 : 2", "octave-name", "octave"),
    (("C4", "G4"), "2 : 3", "fifth-name", "fifth"),
    (("C4", "E4"), "4 : 5", "third-name", "third"),
    (("C4", "D4"), "8 : 9", "second-name", "second"),
)


class NearAndFar(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title
        self.title(tag=True)
        row = NoteRow([list(p) for p, *_ in NEAR_FAR], staff_space=0.42, spacing_ss=7.0, duration="whole", named=True)
        row.place(0.0, 0.55)
        names = row.labels_under([self.t(k) for _, _, k, _ in NEAR_FAR], size=LABEL_SIZE)
        ratios = VGroup(*(
            words(r, 34, MUTED, weight="BOLD").move_to(np.array([row.note_x(i), row.staff.get_top()[1] + 0.75, 0.0]))
            for i, (_, r, _, _) in enumerate(NEAR_FAR)
        ))
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)

        def show(i, color):
            pitches = NEAR_FAR[i][0]
            self.play(FadeIn(row.notes[i], shift=DOWN * 0.1), FadeIn(names[i]), FadeIn(ratios[i]), run_time=0.4)
            self.say(NEAR_FAR[i][3])
            row.notes[i].set_color(color)
            add_sequence_sound(self, list(pitches), note_duration=0.7)
            self.wait(1.4)
            add_pitches_sound(self, list(pitches), duration=1.8)
            self.wait(1.8)
            self.settle(0.3)

        # {[2]} Checkpoint: the octave, overtones 1 and 2
        show(0, GREEN)

        # {[3]} Checkpoint: the fifth, overtones 2 and 3
        show(1, GREEN)

        # {[4]} Checkpoint: the major third, overtones 4 and 5
        show(2, GREEN)

        # {[5]} Checkpoint: near overtones blend — consonances
        for i in range(3):
            names[i].set_color(GREEN)
        self.say("near")
        add_pitches_sound(self, ["C4", "E4", "G4", "C5"], duration=2.5)
        self.wait(2.5)
        self.settle(0.3)

        # {[6]} Checkpoint: C against D, overtones 8 and 9 — a dissonance
        show(3, ORANGE)
        names[3].set_color(ORANGE)
        self.caption("far", color=INK)

        # {[7]} Checkpoint: no wall — near to far, heard in a row
        self.say("degree")
        for i, (pitches, *_) in enumerate(NEAR_FAR):
            before = row.notes[i][0].get_fill_color()
            row.notes[i].set_color(HIGHLIGHT)
            add_pitches_sound(self, list(pitches), duration=1.1)
            self.wait(1.2)
            row.notes[i].set_color(before)
        self.settle(0.5)

        # {[8]} Checkpoint: remember
        self.remember()


FIFTHS = ("F2", "C3", "G3")


def _arrow(a, b, color):
    return Arrow(a, b, buff=0.35, fill_color=color, thickness=5)


class BetweenTwoFifths(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; C alone
        self.title(tag=True)
        row = NoteRow(list(FIFTHS), clef="bass", staff_space=0.42, spacing_ss=9.0, duration="whole", named=True)
        row.place(0.0, 0.2)
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)
        row.notes[1].set_color(HIGHLIGHT)
        self.play(FadeIn(row.notes[1], shift=DOWN * 0.1), run_time=0.4)
        add_pitches_sound(self, ["C3"], duration=1.5)
        self.caption("c")

        # {[2]} Checkpoint: up — C produces G, its first new overtone
        up = _arrow(row.head(1).get_center(), row.head(2).get_center(), HIGHLIGHT)
        label_y = row.staff.get_top()[1] + 0.45  # above the staff, never on its lines
        up_label = words(self.t("produces"), LABEL_SIZE, HIGHLIGHT).move_to(np.array([up.get_center()[0], label_y, 0.0]))
        self.play(FadeIn(row.notes[2], shift=DOWN * 0.1), FadeIn(up), FadeIn(up_label), run_time=0.5)
        self.say("up")
        add_sequence_sound(self, ["C3", "G3"], note_duration=0.8)
        self.wait(1.6)
        add_pitches_sound(self, ["C3", "G3"], duration=1.8)
        self.wait(1.8)
        self.settle(0.3)

        # {[3]} Checkpoint: down — F produces C
        down = _arrow(row.head(0).get_center(), row.head(1).get_center(), BLUE)
        down_label = words(self.t("produces"), LABEL_SIZE, BLUE).move_to(np.array([down.get_center()[0], label_y, 0.0]))
        row.notes[0].set_color(BLUE)
        self.play(FadeIn(row.notes[0], shift=DOWN * 0.1), FadeIn(down), FadeIn(down_label), run_time=0.5)
        self.say("down")
        add_sequence_sound(self, ["F2", "C3"], note_duration=0.8)
        self.wait(1.6)
        add_pitches_sound(self, ["F2", "C3"], duration=1.8)
        self.wait(1.8)
        self.settle(0.3)

        # {[4]} Checkpoint: C pulled two ways — up to G, down to F
        row.notes[2].set_color(HIGHLIGHT)
        self.say("pull")
        for pitches, i in ((["C3", "G3"], 2), (["F2", "C3"], 0)):
            row.notes[i].set_color(GREEN)
            add_pitches_sound(self, pitches, duration=1.3)
            self.wait(1.4)
            row.notes[i].set_color(HIGHLIGHT if i == 2 else BLUE)
        self.settle(0.3)

        # {[5]} Checkpoint: three tones a fifth apart — the closest family
        self.say("family")
        add_pitches_sound(self, list(FIFTHS), duration=2.5)
        self.wait(2.5)
        self.settle(0.5)

        # {[6]} Checkpoint: remember
        self.remember()


SOURCES = (("F4", "A4", "C5"), ("C4", "E4", "G4"), ("G4", "B4", "D5"))
SOURCE_COLORS = (BLUE, HIGHLIGHT, GREEN)
SCALE = ("C4", "D4", "E4", "F4", "G4", "A4", "B4")
SCALE_SOURCE = {"C": 1, "E": 1, "G": 1, "F": 0, "A": 0, "B": 2, "D": 2}


class ScaleFromOvertones(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title
        self.title(tag=True)
        row = NoteRow([list(c) for c in SOURCES], staff_space=0.42, spacing_ss=9.0, duration="whole", named=True)
        row.place(0.0, 0.6)
        labels = row.labels_under([self.t(k) for k in ("from-f", "from-c", "from-g")])
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)

        # {[2]} Checkpoint: the near overtones of F, C and G, each heard
        for i, key in enumerate(("f", "c", "g")):
            row.notes[i].set_color(SOURCE_COLORS[i])
            labels[i].set_color(SOURCE_COLORS[i])
            self.play(FadeIn(row.notes[i], shift=DOWN * 0.1), FadeIn(labels[i]), run_time=0.4)
            self.say(key)
            add_sequence_sound(self, list(SOURCES[i]), note_duration=0.5)
            self.wait(1.5)
            add_pitches_sound(self, list(SOURCES[i]), duration=1.5)
            self.wait(1.5)
            self.settle(0.2)

        # {[3]} Checkpoint: leave out the repeated letters — seven remain
        repeated = (row.tones(0)[2], row.tones(2)[0])  # F's C and G's G already appear in C's chord
        for tone in repeated:
            tone.set_color(MUTED)
        self.play(*(tone.animate.set_opacity(0.35) for tone in repeated), run_time=0.5)
        self.caption("seven")

        # {[4]} Checkpoint: in order — the C major scale
        scale = NoteRow(list(SCALE), staff_space=0.42, spacing_ss=3.4, duration="whole", named=True)
        scale.place(0.0, 0.6)
        for i, pitch in enumerate(SCALE):
            scale.notes[i].set_color(SOURCE_COLORS[SCALE_SOURCE[pitch[0]]])
        self.play(FadeOut(row), FadeOut(labels), FadeIn(scale.staff), FadeIn(scale.clef), run_time=0.5)
        self.play(FadeIn(VGroup(*scale.notes), lag_ratio=0.15), run_time=1.0)
        self.say("scale")
        play_row(self, scale, list(SCALE), seconds=0.55, keep=True)
        self.wait(0.6)
        self.settle(0.5)

        # {[5]} Checkpoint: remember
        self.remember()
