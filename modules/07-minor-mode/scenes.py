"""Module 07 lessons (Harmonielehre ch. V, "Die Molltonart" pp. 116-136):
why minor rises with F sharp and G sharp, the four turning points
(Wendepunkte), the triads of the minor key, the turning points in four
parts, and the minor seventh chords iiø7 - V7 - i.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.
Turning-point arrows sit ABOVE the staff, never over a notehead or a sharp.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/07-minor-mode/scenes.py TheTurningPoints -w -l
"""

import numpy as np
from manimlib import Arrow, FadeIn, FadeOut, VGroup

from theoria.audio import add_events_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LABEL_SIZE, LessonScene, NoteRow, play_row, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, ORANGE, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_A = ("A2", "A3", "C4", "E4")
IV_A = ("D3", "A3", "D4", "F4")  # F in the soprano: it must fall
V_A = ("E3", "G#3", "B3", "E4")  # G sharp in the tenor: it must rise
V_GAP = ("E3", "E3", "B3", "G#4")  # the soprano sings F - G sharp (never)
# iiø7 - V7 - i
I_SEV = ("A2", "E4", "A4", "C5")
II_HALF_DIM = ("B2", "F4", "A4", "D5")
V7_A = ("E3", "E4", "G#4", "D5")
I_SEV_END = ("A3", "E4", "A4", "C5")

CHORD_EXAMPLES = {
    "minor-phrase": {"key": "a", "chords": [("i", I_A), ("iv", IV_A), ("V", V_A), ("i", I_A)]},
    "augmented-second": {"key": "a", "chords": [("iv", IV_A), ("V", V_GAP)],
                         "expect": {"SCH-AUG2", "SCH-WEND-NATURAL"}},
    "minor-sevenths": {"key": "a", "chords": [("i", I_SEV), ("iiø7", II_HALF_DIM), ("V7", V7_A),
                                              ("i", I_SEV_END)]},
}

# the minor scale, step by step from the old Aeolian row
ROW_PLAIN = ["A4", "B4", "C5", "D5", "E5", "F5", "G5", "A5"]
ROW_G_SHARP = ["A4", "B4", "C5", "D5", "E5", "F5", "G#5", "A5"]
ROW_RISING = ["A4", "B4", "C5", "D5", "E5", "F#5", "G#5", "A5"]
ROW_FALLING = ["A5", "G5", "F5", "E5", "D5", "C5", "B4", "A4"]
# the turning points: the rising and the falling top of the scale
TURNING = ["E5", "F#5", "G#5", "A5", "A5", "G5", "F5", "E5"]
# the seven triads (from iv on an octave lower, to stay on the staff)
TRIADS = [["A4", "C5", "E5"], ["B4", "D5", "F5"], ["C5", "E5", "G5"], ["D4", "F4", "A4"],
          ["E4", "G#4", "B4"], ["F4", "A4", "C5"], ["G#4", "B4", "D5"]]
TRIAD_NUMERALS = ["i", "ii°", "III", "iv", "V", "VI", "vii°"]

ROW_KW = {"staff_space": 0.36, "spacing_ss": 3.9, "duration": "whole"}
CHORD_SECONDS = 1.4


# --- local helpers ----------------------------------------------------------


def step_arrow(row: NoteRow, i: int, j: int, color, y: float) -> Arrow:
    """A short arrow ABOVE the staff from note i to note j, slanting the way
    the melody moves (up for a rising step, down for a falling one) — it
    never covers a notehead or an accidental."""
    rising = row.steps[j] > row.steps[i]
    lift = 0.28
    start = np.array([row.note_x(i) + 0.1, y + (0.0 if rising else lift), 0.0])
    end = np.array([row.note_x(j) - 0.1, y + (lift if rising else 0.0), 0.0])
    return Arrow(start, end, buff=0.0, fill_color=color, thickness=4)


def mark_between(row: NoteRow, i: int, j: int, text: str, color) -> VGroup:
    """A bold label centred over the gap between notes i and j, above the
    staff and any ledger lines."""
    return row.label_between(i, j, text, size=LABEL_SIZE, color=color).set_color(color)


def play_columns(scene, row: NoteRow, columns, seconds: float = 1.1, last: float = 1.6, color=HIGHLIGHT):
    """Sound chord columns of a NoteRow back to back, each lit while it
    sounds; afterwards every part gets its own colour back."""
    columns = list(columns)
    durations = [seconds] * (len(columns) - 1) + [last]
    events, t = [], 0.0
    for c, d in zip(columns, durations):
        events.append((t, tuple(TRIADS[c]), d * 0.95))
        t += d
    add_events_sound(scene, events)
    for c, d in zip(columns, durations):
        saved = [(m, m.get_fill_color(), m.get_stroke_color()) for m in row.notes[c].family_members_with_points()]
        row.notes[c].set_color(color)
        scene.wait(d)
        for m, fill, stroke in saved:
            m.set_fill(fill)
            m.set_stroke(stroke)


# ---------------------------------------------------------------------------


class WhyMinorRises(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the old row from A to A
        self.title(tag=True)
        plain = NoteRow(ROW_PLAIN, **ROW_KW).place(0.0, -0.2)
        g_sharp = NoteRow(ROW_G_SHARP, **ROW_KW).place(0.0, -0.2)
        rising = NoteRow(ROW_RISING, **ROW_KW).place(0.0, -0.2)
        self.play(FadeIn(plain.staff), FadeIn(plain.clef), run_time=0.4)
        self.say("row")
        self.play(FadeIn(VGroup(*plain.notes), lag_ratio=0.1), run_time=0.8)
        play_row(self, plain, ROW_PLAIN, seconds=0.5)
        self.settle()

        # {[2]} Checkpoint: G to A is a whole step — no pull
        for i in (6, 7):
            plain.notes[i].set_color(BLUE)
        whole = mark_between(plain, 6, 7, self.t("whole"), BLUE)
        self.say("no-lead")
        self.play(FadeIn(whole), run_time=0.3)
        play_row(self, plain, ROW_PLAIN, order=[6, 7], seconds=0.9, keep=True)
        self.settle()

        # {[3]} Checkpoint: raise G — a leading tone, a half step below A
        row = plain
        g_sharp.notes[6].set_color(HIGHLIGHT)
        plain.notes[7].set_color(HIGHLIGHT)
        half = mark_between(g_sharp, 6, 7, self.t("half"), HIGHLIGHT)
        self.say("raise-g")
        self.play(FadeOut(plain.notes[6]), FadeIn(g_sharp.notes[6]), FadeOut(whole), FadeIn(half), run_time=0.5)
        row.notes[6] = g_sharp.notes[6]
        play_row(self, row, ROW_G_SHARP, order=[6, 7], seconds=0.9, keep=True)
        self.settle()

        # {[4]} Checkpoint: but F to G sharp is an augmented second
        row.notes[5].set_color(RED)
        row.notes[6].set_color(RED)
        gap = mark_between(row, 5, 6, self.t("gap"), RED)
        gap.shift(np.array([0.0, 0.55, 0.0]))
        self.say("awkward", color=RED)
        self.play(FadeIn(gap), run_time=0.3)
        play_row(self, row, ROW_G_SHARP, order=[5, 6], seconds=1.0, keep=True, color=RED)
        self.settle()

        # {[5]} Checkpoint: so F is raised too — the rising form
        rising.notes[5].set_color(HIGHLIGHT)
        rising.notes[6].set_color(HIGHLIGHT)
        self.say("raise-f")
        self.play(FadeOut(row.notes[5]), FadeOut(row.notes[6]), FadeIn(rising.notes[5]), FadeIn(rising.notes[6]),
                  FadeOut(gap), FadeOut(half), run_time=0.5)
        row.notes[5] = rising.notes[5]
        row.notes[6] = rising.notes[6]
        play_row(self, row, ROW_RISING, seconds=0.5, keep=True)
        self.settle()

        # {[6]} Checkpoint: coming down, plain G and F return
        falling = NoteRow(ROW_FALLING, **ROW_KW).place(0.0, -0.2)
        falling.notes[1].set_color(BLUE)
        falling.notes[2].set_color(BLUE)
        self.play(FadeOut(VGroup(*(n for n in row.notes))), run_time=0.3)
        self.say("falling")
        self.play(FadeIn(VGroup(*falling.notes), lag_ratio=0.1), run_time=0.8)
        play_row(self, falling, ROW_FALLING, seconds=0.5, keep=True)
        self.settle()

        # {[7]} Checkpoint: remember
        self.remember()


class TheTurningPoints(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; going up — E, F sharp, G sharp, A
        self.title(tag=True)
        row = NoteRow(TURNING, staff_space=0.36, spacing_ss=3.9, duration="whole", right_margin_ss=1.0).place(0.0, -0.3)
        pitches = list(TURNING)
        top = row.staff.get_top()[1] + 0.6
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)
        self.say("up")
        self.play(FadeIn(VGroup(*row.notes[:4]), lag_ratio=0.15), run_time=0.6)
        play_row(self, row, pitches, order=[0, 1, 2, 3], seconds=0.7)
        self.settle()

        # {[2]} Checkpoint: the raised tones must rise (turning points 2 and 1)
        for i in (1, 2):
            row.notes[i].set_color(BLUE)
        ups = VGroup(step_arrow(row, 1, 2, BLUE, top), step_arrow(row, 2, 3, BLUE, top))
        numbers = VGroup(*(words(n, 40, BLUE, weight="BOLD").move_to(np.array([row.note_x(i), top + 0.85, 0.0]))
                           for i, n in ((1, "2"), (2, "1"))))
        self.say("rise")
        self.play(FadeIn(ups), FadeIn(numbers), run_time=0.4)
        play_row(self, row, pitches, order=[1, 2, 3], seconds=0.8, keep=True)
        self.settle()

        # {[3]} Checkpoint: coming down — A, G, F, E
        self.say("down")
        self.play(FadeIn(VGroup(*row.notes[4:]), lag_ratio=0.15), run_time=0.6)
        play_row(self, row, pitches, order=[4, 5, 6, 7], seconds=0.7, keep=True)
        self.settle()

        # {[4]} Checkpoint: the plain tones must fall (turning points 3 and 4)
        for i in (5, 6):
            row.notes[i].set_color(ORANGE)
        downs = VGroup(step_arrow(row, 5, 6, ORANGE, top), step_arrow(row, 6, 7, ORANGE, top))
        numbers.add(*(words(n, 40, ORANGE, weight="BOLD").move_to(np.array([row.note_x(i), top + 0.85, 0.0]))
                      for i, n in ((5, "3"), (6, "4"))))
        self.say("fall")
        self.play(FadeIn(downs), FadeIn(numbers[2:]), run_time=0.4)
        play_row(self, row, pitches, order=[5, 6, 7], seconds=0.8, keep=True)
        self.settle()

        # {[5]} Checkpoint: four tones with a fixed path — the turning points
        self.say("name")
        play_row(self, row, pitches, order=[1, 2, 3, 5, 6, 7], seconds=0.6, keep=True)
        self.settle(extra=0.8)

        # {[6]} Checkpoint: remember
        self.remember()


class MinorTriads(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a triad on every degree
        self.title(tag=True)
        row = NoteRow(TRIADS, staff_space=0.38, spacing_ss=4.2, duration="whole").place(0.0, 0.4)
        numerals = row.labels_under(TRIAD_NUMERALS, size=42)
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)
        self.say("build")
        for c in range(7):
            self.play(FadeIn(row.notes[c]), FadeIn(numerals[c]), run_time=0.3)
            play_columns(self, row, [c], last=0.8)
        self.settle()

        # {[2]} Checkpoint: i and iv are minor
        for c in (0, 3):
            numerals[c].set_color(BLUE)
        self.say("minor")
        play_columns(self, row, [0, 3], color=BLUE)
        self.settle()

        # {[3]} Checkpoint: III and VI are major
        for c in (2, 5):
            numerals[c].set_color(GREEN)
        self.say("major")
        play_columns(self, row, [2, 5], color=GREEN)
        self.settle()

        # {[4]} Checkpoint: ii° is diminished
        numerals[1].set_color(ORANGE)
        self.say("dim")
        play_columns(self, row, [1], last=1.8, color=ORANGE)
        self.settle()

        # {[5]} Checkpoint: V and vii° take the raised G sharp
        for c, k in ((4, 1), (6, 0)):
            row.tones(c)[k].set_color(HIGHLIGHT)
            numerals[c].set_color(HIGHLIGHT)
        self.say("raised")
        play_columns(self, row, [4, 6])
        self.settle()

        # {[6]} Checkpoint: V is major — V to i can close
        self.say("close")
        play_columns(self, row, [4, 0], seconds=1.3, last=2.0)
        self.settle()

        # {[7]} Checkpoint: remember
        self.remember()


class TurningPointsInFourParts(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; i - iv - V - i in A minor
        self.title(tag=True)
        staff = ChordStaff([I_A, IV_A, V_A, I_A], key="a")
        numerals = staff.numerals(["i", "iv", "V", "i"])
        self.play(FadeIn(staff), FadeIn(numerals), run_time=0.5)
        self.say("phrase")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: F in iv must fall, to E
        staff.voice(1, "soprano").set_color(ORANGE)
        fall = staff.arrow(1, 2, "soprano", color=ORANGE)
        self.say("f-falls")
        self.play(FadeIn(fall), run_time=0.4)
        play_voice(self, staff, "soprano", order=[1, 2], seconds=1.0)
        self.settle()

        # {[3]} Checkpoint: G sharp in V must rise, to A
        staff.voice(2, "tenor").set_color(BLUE)
        rise = staff.arrow(2, 3, "tenor", color=BLUE)
        self.say("g-rises")
        self.play(FadeIn(rise), run_time=0.4)
        play_voice(self, staff, "tenor", order=[2, 3], seconds=1.0)
        play_chords(self, staff, seconds=1.2, last=2.0)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: wrong — F up to G sharp, an augmented second
        staff = ChordStaff([IV_A, V_GAP], key="a", width=9.5)
        numerals = staff.numerals(["iv", "V"])
        for i in (0, 1):
            staff.voice(i, "soprano").set_color(RED)
        gap = staff.arrow(0, 1, "soprano", color=RED)
        verdict = staff.above(1, self.t("wrong-title"), color=RED)
        self.play(FadeIn(staff), FadeIn(numerals), run_time=0.5)
        self.say("wrong", color=RED)
        self.play(FadeIn(gap), FadeIn(verdict), run_time=0.4)
        play_voice(self, staff, "soprano", seconds=1.0, color=RED)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0, color=RED)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class MinorSevenths(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; i - iiø7 - V7 - i
        self.title(tag=True)
        staff = ChordStaff([I_SEV, II_HALF_DIM, V7_A, I_SEV_END], key="a")
        numerals = staff.numerals(["i", ("iiø", "7"), ("V", "7"), "i"])
        self.play(FadeIn(staff), FadeIn(numerals), run_time=0.5)
        self.say("chain")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: the seventh of ii, A — held from i, falls to G sharp
        staff.voice(0, "alto").set_color(GREEN)
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        first = VGroup(staff.tie(0, "alto", color=GREEN), staff.arrow(1, 2, "alto", color=BLUE))
        self.say("first")
        self.play(FadeIn(first), run_time=0.4)
        play_chords(self, staff, order=[0, 1, 2], seconds=1.3, last=1.8)
        self.settle()

        # {[3]} Checkpoint: the seventh of V, D — held from ii, falls to C
        staff.voice(1, "soprano").set_color(GREEN)
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        second = VGroup(staff.tie(1, "soprano", color=GREEN), staff.arrow(2, 3, "soprano", color=BLUE))
        self.say("second")
        self.play(FadeIn(second), run_time=0.4)
        play_chords(self, staff, order=[1, 2, 3], seconds=1.3, last=1.8)
        self.settle()

        # {[4]} Checkpoint: G sharp, the turning point, rises to A
        staff.voice(2, "alto").set_color(BLUE)
        rise = staff.arrow(2, 3, "alto", color=BLUE)
        self.say("rises")
        self.play(FadeIn(rise), run_time=0.4)
        play_voice(self, staff, "alto", seconds=0.9)
        play_chords(self, staff, seconds=1.2, last=2.0)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()
