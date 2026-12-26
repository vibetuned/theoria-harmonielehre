"""Module 14 lessons (Harmonielehre ch. XIV, "An den Grenzen der Tonart"):
the augmented triad, the augmented sixth chords — Italian (It+6), German
(Ger+6/5), French (Fr+4/3) — Schoenberg's derivation of the augmented
6/5 from ii, and the vagrant chords.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.
The checker names the augmented sixths aug6 / aug6/5 / aug4/3; the screen
shows the modern It+6 / Ger+6/5 / Fr+4/3.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/14-frontiers/scenes.py TheGermanSixth -w -l
"""

import numpy as np
from manimlib import DOWN, FadeIn, FadeOut, Line, VGroup

from theoria.audio import add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords
from theoria.notation.lesson import Keyboard, LessonScene, NoteRow, bracket, half_step_count, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano), C major unless noted ---
I_C = ("C3", "E4", "G4", "C5")
# the raised fifth of V rises (p. 293)
V_C = ("G2", "B3", "D4", "G4")
V_AUG = ("G2", "B3", "D#4", "G4")
I_LOW = ("C3", "C4", "E4", "G4")
# A minor: III+ -> VI
I_A = ("A2", "E4", "A4", "C5")
III_AUG = ("C3", "E4", "G#4", "C5")
VI_A = ("F3", "F4", "A4", "C5")
# the Italian sixth: A flat, C (doubled), F sharp
IT6 = ("A-2", "C4", "F#4", "C5")
V_OPEN = ("G2", "B3", "G4", "D5")
I_OPEN = ("C3", "C4", "G4", "E5")
# the German sixth: straight to V (fifths) or through the six-four
GER6 = ("A-2", "E-4", "F#4", "C5")
V_FIFTHS = ("G2", "D4", "G4", "B4")
I64 = ("G2", "E4", "G4", "C5")
V_C2 = ("G2", "D4", "G4", "B4")
# the French sixth: D stays
FR6 = ("A-2", "D4", "F#4", "C5")
# the vagrant chords, one by one
DIM7 = ("B2", "F4", "A-4", "D5")
N6 = ("F2", "F4", "A-4", "D-5")
# the German sixth read as A flat 7, resolving to D flat
A_FLAT_7 = ("A-2", "E-4", "G-4", "C5")
D_FLAT = ("D-3", "D-4", "F4", "D-5")

CHORD_EXAMPLES = {
    "raised-fifth": {"key": "C", "chords": [("V", V_C), ("V+", V_AUG), ("I", I_LOW)]},
    "augmented-iii": {"key": "a", "chords": [("i", I_A), ("III+", III_AUG), ("VI", VI_A)]},
    "italian": {"key": "C", "chords": [("I", I_C), ("aug6", IT6), ("V", V_OPEN), ("I", I_OPEN)]},
    "german-fifths": {"key": "C", "chords": [("aug6/5", GER6), ("V", V_FIFTHS)],
                      "expect": {"SCH-PAR-5", "SCH-AUG6-NEXT"}},
    "german": {"key": "C", "chords": [("I", I_C), ("aug6/5", GER6), ("I6/4", I64), ("V", V_C2), ("I", I_C)]},
    "french": {"key": "C", "chords": [("I", I_C), ("aug4/3", FR6), ("V", V_C2), ("I", I_C)]},
    "vagrants": {"key": "C", "connect": False, "chords": [
        ("vii°7", DIM7), ("V+", V_AUG), ("♭II6", N6), ("aug6/5", GER6)]},
    "german-in-c": {"key": "C", "chords": [("aug6/5", GER6), ("I6/4", I64), ("V", V_C2)]},
    # A flat 7 -> D flat, checked in A flat (where it is V7/IV -> IV): read off the
    # German sixth, the seventh needs no preparation (p. 300), a licence the
    # checker grants secondary-dominant sevenths but not a plain V7.
    "read-as-dominant-seventh": {"key": "A-", "chords": [("V7/IV", A_FLAT_7), ("IV", D_FLAT)]},
}

CHORD_SECONDS = 1.3


def key_numerals(staff: ChordStaff, pairs, color=INK, key_color=BLUE) -> VGroup:
    """One row of numerals, a key label ('C:') left of each group's first
    numeral: pairs = [(key label, first chord index, [numeral or (numeral, figures)...])]."""
    group = VGroup()
    for key_label, start, labels in pairs:
        mobs = []
        for k, label in enumerate(labels):
            text, figs = (label, None) if isinstance(label, str) else label
            mobs.append(staff.numeral(start + k, text, size=40, color=color, figures=figs))
        key = words(key_label, 36, key_color, weight="BOLD")
        key.move_to(np.array([mobs[0].get_left()[0] - 0.2 - key.get_width() / 2, mobs[0].get_center()[1], 0.0]))
        group.add(VGroup(key, *mobs))
    return group


def barline(staff: ChordStaff, after: int, color=MUTED, width: float = 3) -> Line:
    x = (staff.x(after) + staff.x(after + 1)) / 2
    top = staff.staves["treble"].lines.get_top()[1]
    bottom = staff.staves["bass"].lines.get_bottom()[1]
    return Line(np.array([x, top, 0.0]), np.array([x, bottom, 0.0])).set_stroke(color, width=width)


# ---------------------------------------------------------------------------


class TheAugmentedTriad(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; stack major thirds C, E, G sharp
        self.title(tag=True)
        tones = ["C4", "E4", "G#4", "C5"]
        row = NoteRow(tones, duration="whole", staff_space=0.42, spacing_ss=6.0)
        row.place(0.0, 2.0)
        keys = Keyboard("C4", "C5", white_width=0.9, height=1.6)
        keys.move_to(np.array([0.0, -1.35, 0.0]))
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(keys), run_time=0.5)
        self.say("stack")
        for i in range(3):
            row.notes[i].set_color(HIGHLIGHT)
            keys.press(tones[i])
            self.play(FadeIn(row.notes[i], shift=DOWN * 0.1), run_time=0.3)
            add_pitches_sound(self, [tones[i]], duration=0.8)
            self.wait(0.6)
        self.settle()

        # {[2]} Checkpoint: four half steps each time
        self.say("count")
        counts = None
        for low, high in zip(tones[:2], tones[1:3]):
            group = half_step_count(keys, low, high, color=BLUE, size=30)
            if counts is not None:
                self.play(FadeOut(counts), run_time=0.2)
            self.play(FadeIn(group), run_time=0.3)
            add_pitches_sound(self, [low, high], duration=0.9)
            self.wait(1.4)
            counts = group
        self.settle()
        self.play(FadeOut(counts), run_time=0.2)

        # {[3]} Checkpoint: one more major third brings back C
        row.notes[3].set_color(BLUE)
        keys.press("C5", BLUE)
        last = half_step_count(keys, "G#4", "C5", color=BLUE, size=30)
        self.play(FadeIn(row.notes[3], shift=DOWN * 0.1), FadeIn(last), run_time=0.4)
        self.say("again")
        add_pitches_sound(self, ["G#4", "C5"], duration=0.9)
        self.wait(1.0)
        self.settle()
        octave = bracket(row.note_x(0) - 0.3, row.note_x(3) + 0.3, row.notes[0].get_bottom()[1] - 0.2,
                         self.t("octave"), color=BLUE, size=30)
        self.play(FadeOut(last), FadeIn(octave), run_time=0.4)
        self.caption("equal")

        # {[4]} Checkpoint: hear it — a wanderer like the diminished seventh
        self.say("hear")
        add_pitches_sound(self, tones[:3], duration=2.2)
        self.wait(2.6)
        self.settle()
        self.caption("vagrant", extra=0.3)

        # {[5]} Checkpoint: remember
        self.remember()


class TheRaisedFifthRises(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; raise the fifth of V
        self.title(tag=True)
        staff = ChordStaff([V_C, V_AUG, I_LOW])
        labels = staff.numerals(["V", "V+", "I"])
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(labels[0]), FadeIn(labels[1]), run_time=0.5)
        self.play(FadeIn(staff.connect(0, 1, "alto", color=HIGHLIGHT, width=6)), run_time=0.3)
        self.say("raise")
        play_chords(self, staff, order=[0, 1], seconds=1.5, last=1.8)
        self.settle()

        # {[2]} Checkpoint: D sharp rises to E
        self.play(FadeIn(staff.chord(2)), FadeIn(labels[2]), run_time=0.4)
        rise = staff.arrow(1, 2, "alto", color=GREEN)
        staff.voice(2, "alto").set_color(GREEN)
        self.play(FadeIn(rise), run_time=0.3)
        self.say("rises")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: in A minor — III+, at home
        minor = ChordStaff([I_A, III_AUG, VI_A], key="a")
        m_labels = minor.numerals(["i", "III+", "VI"])
        minor.voice(1, "alto").set_color(HIGHLIGHT)
        self.play(FadeIn(minor.frame), FadeIn(minor.chord(0)), FadeIn(minor.chord(1)),
                  FadeIn(m_labels[0]), FadeIn(m_labels[1]), run_time=0.5)
        self.say("minor")
        play_chords(self, minor, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[4]} Checkpoint: G sharp rises to A
        self.play(FadeIn(minor.chord(2)), FadeIn(m_labels[2]), run_time=0.4)
        minor.voice(2, "alto").set_color(GREEN)
        self.play(FadeIn(minor.arrow(1, 2, "alto", color=GREEN)), run_time=0.3)
        self.say("also")
        play_chords(self, minor, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class TheItalianSixth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; A flat below, F sharp above
        self.title(tag=True)
        staff = ChordStaff([I_C, IT6, V_OPEN, I_OPEN])
        labels = staff.numerals(["I", ("It+", "6"), "V", "I"])
        self.play(FadeIn(staff.frame), run_time=0.4)
        for v in ("bass", "alto"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        self.play(FadeIn(staff.voice(1, "bass")), FadeIn(staff.voice(1, "alto")), run_time=0.4)
        span = staff.interval(1, "bass", "alto", self.t("aug6"), color=HIGHLIGHT)
        self.play(FadeIn(span), run_time=0.4)
        self.say("interval")
        play_chords(self, staff, order=[1], last=2.2, voices=("bass", "alto"))
        self.settle()

        # {[2]} Checkpoint: both tones move outward onto G
        for v in ("bass", "alto"):
            staff.voice(2, v).set_color(GREEN)
        self.play(FadeIn(staff.voice(2, "bass")), FadeIn(staff.voice(2, "alto")), FadeOut(span), run_time=0.4)
        out = VGroup(staff.arrow(1, 2, "bass", color=GREEN), staff.arrow(1, 2, "alto", color=GREEN))
        self.play(FadeIn(out), run_time=0.3)
        self.say("outward")
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=2.0, voices=("bass", "alto"))
        self.settle()
        self.caption("octave")

        # {[3]} Checkpoint: the whole chord — the Italian sixth
        rest = VGroup(staff.chord(0), staff.chord(3),
                      *(staff.voice(i, v) for i in (1, 2) for v in ("tenor", "soprano")))
        self.play(FadeOut(out), FadeIn(rest), FadeIn(labels), run_time=0.5)
        labels[1].set_color(HIGHLIGHT)
        self.say("chord")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class WhereTheSixthComesFrom(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; start with ii
        self.title(tag=True)
        steps = [["D4", "F4", "A4"], ["D4", "F#4", "A4", "C5"], ["D4", "F#4", "A4", "C5", "E-5"],
                 ["F#4", "A4", "C5", "E-5"], ["F#4", "A-4", "C5", "E-5"], ["A-3", "C4", "E-4", "F#4"]]
        changed = [[], [1, 3], [4], [], [1], [0]]  # tones (from the bottom) new at each step
        keys = ["ii", "v7", "ninth", "root", "lower", "bass"]
        row = NoteRow(steps, duration="whole", staff_space=0.34, spacing_ss=5.0)
        row.place(0.0, 0.9)
        names = row.labels_under(["ii", "V7/V", "V9/V", "vii°7/V", None, "Ger+6/5"], size=30)
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)

        # {[2]} Checkpoint: step by step — one change at a time
        for i, column in enumerate(steps):
            for k in changed[i]:
                row.tones(i)[k].set_color(HIGHLIGHT)
            self.play(FadeIn(row.notes[i], shift=DOWN * 0.1), FadeIn(names[i]), run_time=0.4)
            if i == 3:  # the root left out: D ghosted in the step before
                row.tones(2)[0].set_color(MUTED)
            self.say(keys[i])
            add_pitches_sound(self, column, duration=1.4)
            self.wait(1.6)
            self.settle(extra=0.2)
            for k in changed[i]:
                row.tones(i)[k].set_color(INK)
        names[5].set_color(HIGHLIGHT)
        row.notes[5].set_color(HIGHLIGHT)
        self.clear_stage()

        # {[3]} Checkpoint: it stands where ii stands — before the six-four
        staff = ChordStaff([I_C, GER6, I64, V_C2, I_C])
        labels = staff.numerals(["I", ("Ger+", "6 5"), ("I", "6 4"), "V", "I"])
        labels[1].set_color(HIGHLIGHT)
        staff.light(1, HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(labels), run_time=0.5)
        self.say("place")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        staff.light(1, HIGHLIGHT)
        self.settle(extra=0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class TheGermanSixth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; straight to V — parallel fifths (wrong)
        self.title(tag=True)
        wrong = ChordStaff([GER6, V_FIFTHS], width=9.5)
        w_labels = wrong.numerals([("Ger+", "6 5"), "V"])
        for i in (0, 1):
            for v in ("bass", "tenor"):
                wrong.voice(i, v).set_color(RED)
        marks = VGroup(*(wrong.interval(i, "bass", "tenor", self.t("fifth"), color=RED) for i in (0, 1)))
        self.play(FadeIn(wrong), FadeIn(w_labels), run_time=0.5)
        self.play(FadeIn(marks), run_time=0.4)
        self.say("fifths", color=RED)
        play_chords(self, wrong, seconds=1.5, last=2.0, color=RED)
        self.settle()
        self.caption("mozart", color=RED)
        self.clear_stage()

        # {[2]} Checkpoint: through the six-four instead
        staff = ChordStaff([I_C, GER6, I64, V_C2, I_C])
        labels = staff.numerals(["I", ("Ger+", "6 5"), ("I", "6 4"), "V", "I"])
        staff.voice(1, "tenor").set_color(GREEN)
        staff.voice(2, "tenor").set_color(GREEN)
        up = staff.arrow(1, 2, "tenor", color=GREEN)
        self.play(FadeIn(staff), FadeIn(labels), FadeIn(up), run_time=0.5)
        self.say("through", color=GREEN)
        play_chords(self, staff, order=[1, 2, 3], seconds=1.4, last=1.8, color=GREEN)
        self.settle()

        # {[3]} Checkpoint: the whole cadence
        self.say("hear")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class TheFrenchSixth(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; A flat, C, D, F sharp
        self.title(tag=True)
        staff = ChordStaff([I_C, FR6, V_C2, I_C])
        labels = staff.numerals(["I", ("Fr+", "4 3"), "V", "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(labels[0]), FadeIn(labels[1]), run_time=0.5)
        self.say("chord")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: the second degree inside
        staff.voice(1, "tenor").set_color(BLUE)
        self.caption("inside")

        # {[3]} Checkpoint: two leading tones
        staff.voice(1, "alto").set_color(GREEN)
        staff.voice(1, "bass").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.chord(2)), FadeIn(labels[2]), run_time=0.4)
        moves = VGroup(staff.arrow(1, 2, "alto", color=GREEN), staff.arrow(1, 2, "bass", color=HIGHLIGHT))
        self.play(FadeIn(moves), run_time=0.3)
        self.say("leading")
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=1.8, voices=("bass", "alto"))
        self.settle()

        # {[4]} Checkpoint: D stays; the sixth opens onto G
        held = staff.connect(1, 2, "tenor", color=BLUE, width=7)
        staff.voice(2, "tenor").set_color(BLUE)
        self.play(FadeIn(held), FadeIn(staff.chord(3)), FadeIn(labels[3]), run_time=0.4)
        self.say("stays")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class TheVagrantChords(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; four chords, one by one
        self.title(tag=True)
        staff = ChordStaff([DIM7, V_AUG, N6, GER6])
        labels = staff.numerals(["vii°7", "V+", ("♭II", "6"), ("Ger+", "6 5")])
        self.play(FadeIn(staff.frame), run_time=0.4)
        for i, key in enumerate(("dim7", "aug", "neap", "ger")):
            labels[i].set_color(HIGHLIGHT)
            self.play(FadeIn(staff.chord(i), shift=DOWN * 0.1), FadeIn(labels[i]), run_time=0.4)
            self.say(key)
            play_chords(self, staff, order=[i], last=2.0)
            self.settle()
            labels[i].set_color(INK)

        # {[2]} Checkpoint: vagrant chords — they belong to no key alone
        self.say("vagrant")
        play_chords(self, staff, seconds=1.2, last=1.8, color=BLUE)
        self.settle()

        # {[3]} Checkpoint: Schoenberg's portrait — spies and troublemakers
        self.caption("spies", extra=0.5)

        # {[4]} Checkpoint: remember
        self.remember()


class OneSoundTwoRoads(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; in C the German sixth opens to the six-four
        self.title(tag=True)
        staff = ChordStaff([GER6, I64, V_C2, A_FLAT_7, D_FLAT])
        nums = key_numerals(staff, [("C:", 0, [("Ger+", "6 5"), ("I", "6 4"), "V"]), ("D♭:", 3, ["V7", "I"])])
        bar = barline(staff, 2)
        self.play(FadeIn(staff.frame), FadeIn(bar), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(staff.chord(2)), FadeIn(nums[0]), run_time=0.5)
        self.say("german")
        play_chords(self, staff, order=[0, 1, 2], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: F sharp written as G flat — a dominant seventh
        staff.voice(0, "alto").set_color(HIGHLIGHT)
        staff.voice(3, "alto").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.chord(3)), FadeIn(nums[1][0]), FadeIn(nums[1][1]), run_time=0.4)
        self.caption("respell")
        self.say("same")
        play_chords(self, staff, order=[0, 3], seconds=1.8, last=2.0)
        self.settle()

        # {[3]} Checkpoint: as a dominant seventh it leads to D flat
        self.play(FadeIn(staff.chord(4)), FadeIn(nums[1][2]), run_time=0.4)
        staff.voice(4, "soprano").set_color(GREEN)
        self.say("flat")
        play_chords(self, staff, order=[3, 4], seconds=1.5, last=2.0)
        self.settle()

        # {[4]} Checkpoint: one sound, two roads
        self.say("door")
        play_chords(self, staff, order=[0, 1, 2, 3, 4], seconds=1.1, last=1.8)
        self.settle(extra=0.3)

        # {[5]} Checkpoint: remember
        self.remember()
