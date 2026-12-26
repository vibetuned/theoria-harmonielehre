"""Module 05 lessons (Harmonielehre ch. IV, pp. 62-99): the inversions of the
triad — the sixth chord (its bass line, its doubling), the three kinds of
motion and the ban on open parallels, a phrase with sixth chords, and the
six-four chord as an inversion (its cadential use belongs to module 09).

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/05-inversions/scenes.py TheSixthChord -w -l
"""

import numpy as np
from manimlib import DOWN, FadeIn, FadeOut, VGroup

from theoria.audio import add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LessonScene, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, ORANGE, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_CLOSE = ("C3", "E4", "G4", "C5")
I6_EXCHANGE = ("E3", "C4", "G4", "C5")  # bass and tenor trade C and E
I_OPEN = ("C3", "G3", "E4", "C5")
V_ROOT = ("G2", "G3", "D4", "B4")
V6_STEP = ("B2", "G3", "D4", "D5")  # fifth doubled: the bass steps C-B-C
I6_ROOT_DOUBLED = ("E3", "C4", "G4", "C5")
I6_FIFTH_DOUBLED = ("E3", "G3", "C4", "G4")
I6_THIRD_DOUBLED = ("E3", "C4", "G4", "E5")
IV_MOTION = ("F2", "A3", "F4", "C5")  # bass down, soprano holds, tenor and alto up
IV_MARCH = ("F3", "C4", "A4", "F5")  # every voice up a fourth: fifths and octaves
IV_BAND = ("F3", "A3", "F4", "C5")
PHRASE = (("I", I_CLOSE), ("IV6", ("A2", "C4", "F4", "C5")), ("ii", ("D3", "D4", "F4", "A4")),
          ("V6", ("B2", "D4", "G4", "D5")), ("I", ("C3", "C4", "G4", "E5")))
V_PEDAL = ("G2", "D4", "G4", "B4")
I64_PEDAL = ("G2", "E4", "G4", "C5")  # bass G doubled
III_LEAP = ("E3", "B3", "G4", "E5")  # root position: the bass must leap to G
III6_HELD = ("G2", "B3", "E4", "E5")  # sixth chord over G: the bass is already there
I64_HELD = ("G2", "C4", "G4", "E5")
V_AFTER = ("G2", "B3", "G4", "D5")

CHORD_EXAMPLES = {
    "exchange": {"key": "C", "chords": [("I", I_CLOSE), ("I6", I6_EXCHANGE)]},
    "root-bass": {"key": "C", "chords": [("I", I_OPEN), ("V", V_ROOT), ("I", I_OPEN)]},
    "stepping-bass": {"key": "C", "chords": [("I", I_OPEN), ("V6", V6_STEP), ("I", I_OPEN)]},
    "sixth-chord-doublings": {"key": "C", "connect": False, "chords": [
        ("I6", I6_ROOT_DOUBLED), ("I6", I6_FIFTH_DOUBLED), ("I6", I6_THIRD_DOUBLED)]},
    "three-motions": {"key": "C", "chords": [("I", I_OPEN), ("IV", IV_MOTION)]},
    "march": {"key": "C", "chords": [("I", I_OPEN), ("IV", IV_MARCH)], "expect": {"SCH-PAR-5", "SCH-PAR-8"}},
    "band-fix": {"key": "C", "chords": [("I", I_OPEN), ("IV", IV_BAND)]},
    "phrase": {"key": "C", "chords": list(PHRASE)},
    "six-four-alone": {"key": "C", "connect": False, "chords": [("I6/4", I64_PEDAL)]},
    "six-four-over-v": {"key": "C", "chords": [("V", V_PEDAL), ("I6/4", I64_PEDAL), ("V", V_PEDAL)]},
    "leap-into-six-four": {"key": "C", "chords": [("iii", III_LEAP), ("I6/4", I64_HELD), ("V", V_AFTER)],
                           "expect": {"SCH-64-PREP"}},
    "held-into-six-four": {"key": "C", "chords": [("iii6", III6_HELD), ("I6/4", I64_HELD), ("V", V_AFTER)]},
}


def gap_label(staff: ChordStaff, bracket, text: str, color):
    """An interval's name just above its bracket, kept in the gap between
    the staves (the kit's interval() label would sit on staff lines when
    the bracket lies inside the bass staff)."""
    label = words(text, 30, color, weight="BOLD")
    bass_top = staff.staves["bass"].get_top()[1]
    treble_bottom = staff.staves["treble"].get_bottom()[1]
    y = max(bracket.get_top()[1], bass_top) + 0.12 + label.get_height() / 2
    y = min(y, treble_bottom - 0.12 - label.get_height() / 2)
    return label.move_to(np.array([bracket.get_center()[0] + 0.1 + label.get_width() / 2, y, 0.0]))


class TheSixthChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; so far — the root in the bass
        self.title(tag=True)
        staff = ChordStaff([I_CLOSE, I6_EXCHANGE], width=9.5)
        first = staff.numeral(0, "I")
        staff.voice(0, "bass").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(first), run_time=0.5)
        add_pitches_sound(self, list(I_CLOSE), duration=1.6)
        self.caption("root")

        # {[2]} Checkpoint: bass and tenor trade tones — E down, C up
        for voice in ("bass", "tenor"):
            staff.voice(1, voice).set_color(BLUE)
        staff.voice(0, "tenor").set_color(BLUE)
        swaps = VGroup(staff.arrow(0, 1, "bass", color=BLUE), staff.arrow(0, 1, "tenor", color=BLUE))
        self.play(FadeIn(staff.chord(1)), FadeIn(swaps), run_time=0.5)
        self.say("swap")
        play_chords(self, staff, seconds=1.4, last=1.8, voices=("bass", "tenor"))
        self.settle(0.3)

        # {[3]} Checkpoint: a sixth above the bass — the sixth chord, I⁶
        sixth = staff.interval(1, "bass", "tenor", None, color=HIGHLIGHT)
        sixth.add(gap_label(staff, sixth, self.t("sixth"), HIGHLIGHT))
        second = staff.numeral(1, "I", figures="6")
        self.play(FadeIn(sixth), FadeIn(second), run_time=0.4)
        add_pitches_sound(self, list(I6_EXCHANGE), duration=1.8)
        self.caption("name")

        # {[4]} Checkpoint: the same three tones — only the bass has changed
        self.say("same")
        play_chords(self, staff, seconds=1.5, last=2.0)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class ASingingBass(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; roots in the bass — the bass leaps
        self.title(tag=True)
        staff = ChordStaff([I_OPEN, V_ROOT, I_OPEN], width=10.5)
        leaps = VGroup(*(staff.arrow(i, i + 1, "bass", color=ORANGE) for i in (0, 1)))
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "V", "I"])), FadeIn(leaps), run_time=0.5)
        self.say("leaps")
        play_voice(self, staff, "bass", seconds=0.9)
        play_chords(self, staff, seconds=1.1, last=1.5)
        self.settle(0.3)
        self.clear_stage()

        # {[2]} Checkpoint: V as a sixth chord — the bass steps C, B, C
        staff = ChordStaff([I_OPEN, V6_STEP, I_OPEN], width=10.5)
        steps = VGroup(*(staff.arrow(i, i + 1, "bass", color=GREEN) for i in (0, 1)))
        for i in range(3):
            staff.voice(i, "bass").set_color(GREEN)
        numerals = staff.numerals(["I", ("V", "6"), "I"])
        self.play(FadeIn(staff), FadeIn(numerals), FadeIn(steps), run_time=0.5)
        self.say("steps")
        play_voice(self, staff, "bass", seconds=0.9)
        play_chords(self, staff, seconds=1.1, last=1.5)
        self.settle(0.3)

        # {[3]} Checkpoint: the bass becomes a melody
        self.say("melody")
        play_voice(self, staff, "bass", seconds=0.8)
        play_voice(self, staff, "soprano", seconds=0.8)
        self.settle(0.3)

        # {[4]} Checkpoint: first and last chords stay in root position
        for i in (0, 2):
            staff.chord(i).set_color(HIGHLIGHT)
            numerals[i].set_color(HIGHLIGHT)
        self.say("ends")
        play_chords(self, staff, seconds=1.1, last=1.8)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class DoublingTheSixthChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; double the root ...
        self.title(tag=True)
        staff = ChordStaff([I6_ROOT_DOUBLED, I6_FIFTH_DOUBLED, I6_THIRD_DOUBLED])
        numerals = staff.numerals([("I", "6")] * 3)
        self.play(FadeIn(staff.frame), run_time=0.4)

        def show(i, key, color, doubled, verdict):
            self.play(FadeIn(staff.chord(i)), FadeIn(numerals[i]), run_time=0.4)
            for voice in doubled:
                staff.voice(i, voice).set_color(color)
            self.play(FadeIn(staff.above(i, self.t(verdict), color=color)), run_time=0.3)
            add_pitches_sound(self, list(staff.chords[i]), duration=1.7)
            self.caption(key)

        show(0, "root", GREEN, ("tenor", "soprano"), "good")

        # {[2]} Checkpoint: ... or the fifth
        show(1, "fifth", GREEN, ("tenor", "soprano"), "good")

        # {[3]} Checkpoint: not the bass tone — it already stands out
        show(2, "third", RED, ("bass", "soprano"), "avoid")

        # {[4]} Checkpoint: remember
        self.remember()


class ThreeKindsOfMotion(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; one connection, I to IV
        self.title(tag=True)
        staff = ChordStaff([I_OPEN, IV_MOTION], width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "IV"])), run_time=0.5)
        self.say("connection")
        play_chords(self, staff, seconds=1.4, last=1.8)
        self.settle(0.3)

        def pair(upper, mark, color, key):
            for i in (0, 1):
                staff.voice(i, upper).set_color(color)
                staff.voice(i, "bass" if upper != "tenor" else "alto").set_color(color)
            self.play(FadeIn(mark), run_time=0.4)
            self.say(key)
            voices = (upper, "bass") if upper != "tenor" else ("tenor", "alto")
            play_chords(self, staff, seconds=1.4, last=1.8, voices=voices, color=HIGHLIGHT)
            self.settle(0.3)
            self.play(FadeOut(mark), run_time=0.3)
            for i in range(2):
                staff.restore(i)

        # {[2]} Checkpoint: soprano and bass — oblique motion
        pair("soprano", VGroup(staff.tie(0, "soprano", color=BLUE), staff.arrow(0, 1, "bass", color=BLUE)), BLUE, "oblique")

        # {[3]} Checkpoint: alto and bass — contrary motion
        pair("alto", VGroup(staff.arrow(0, 1, "alto", color=GREEN), staff.arrow(0, 1, "bass", color=GREEN)), GREEN, "contrary")

        # {[4]} Checkpoint: tenor and alto — parallel motion
        pair("tenor", VGroup(staff.arrow(0, 1, "tenor", color=ORANGE), staff.arrow(0, 1, "alto", color=ORANGE)), ORANGE, "parallel")

        # {[5]} Checkpoint: all three at once
        marks = VGroup(staff.tie(0, "soprano", color=BLUE), staff.arrow(0, 1, "bass", color=GREEN),
                       staff.arrow(0, 1, "alto", color=ORANGE), staff.arrow(0, 1, "tenor", color=ORANGE))
        self.play(FadeIn(marks), run_time=0.4)
        self.say("all")
        play_chords(self, staff, seconds=1.4, last=2.0)
        self.settle(0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class OpenParallels(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I to IV, every voice climbing a fourth
        self.title(tag=True)
        staff = ChordStaff([I_OPEN, IV_MARCH], width=9.5)
        climbs = VGroup(*(staff.arrow(0, 1, v, color=RED) for v in ("bass", "tenor", "alto", "soprano")))
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "IV"])), FadeIn(climbs), run_time=0.5)
        self.say("march")
        play_chords(self, staff, seconds=1.4, last=1.8, color=RED)
        self.settle(0.3)
        self.play(FadeOut(climbs), run_time=0.3)

        # {[2]} Checkpoint: bass and tenor — fifth to fifth
        fifths = VGroup(*(staff.interval(i, "bass", "tenor", None, color=RED) for i in (0, 1)))
        fifths.add(*(gap_label(staff, fifths[i], self.t("fifth"), RED) for i in (0, 1)))
        self.play(FadeIn(fifths), run_time=0.4)
        self.say("fifths")
        play_chords(self, staff, seconds=1.4, last=1.8, voices=("bass", "tenor"), color=RED)
        self.settle(0.3)

        # {[3]} Checkpoint: bass and soprano — octave to octave
        octaves = VGroup(*(staff.interval(i, "bass", "soprano", self.t("octave"), color=RED, side=-1) for i in (0, 1)))
        self.play(FadeIn(octaves), run_time=0.4)
        self.say("octaves")
        play_chords(self, staff, seconds=1.4, last=1.8, voices=("bass", "soprano"), color=RED)
        self.settle(0.3)

        # {[4]} Checkpoint: the rule — avoid them completely while learning
        self.caption("rule", color=RED, extra=0.4)
        self.clear_stage()

        # {[5]} Checkpoint: the fix — the band and the shortest way
        fix = ChordStaff([I_OPEN, IV_BAND], width=9.5)
        for i in (0, 1):
            fix.voice(i, "soprano").set_color(GREEN)
        marks = VGroup(fix.tie(0, "soprano", color=GREEN), *(fix.arrow(0, 1, v, color=GREEN) for v in ("tenor", "alto")))
        self.play(FadeIn(fix), FadeIn(fix.numerals(["I", "IV"])), FadeIn(marks), run_time=0.5)
        self.say("fix")
        play_chords(self, fix, seconds=1.5, last=2.0, color=GREEN)
        self.settle(0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class PhraseWithSixthChords(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I, IV⁶, ii, V⁶, I
        self.title(tag=True)
        staff = ChordStaff([c for _, c in PHRASE])
        numerals = staff.numerals(["I", ("IV", "6"), "ii", ("V", "6"), "I"])
        for i in (1, 3):
            numerals[i].set_color(BLUE)
        self.play(FadeIn(staff), FadeIn(numerals), run_time=0.5)
        self.say("phrase")
        play_chords(self, staff, seconds=1.1, last=1.6)
        self.settle(0.3)

        # {[2]} Checkpoint: the bass line — C, A, D, B, C
        for i in range(5):
            staff.voice(i, "bass").set_color(BLUE)
        line = VGroup(*(staff.connect(i, i + 1, "bass", color=BLUE, width=4) for i in range(4)))
        self.play(FadeIn(line), run_time=0.4)
        self.say("bass")
        play_voice(self, staff, "bass", seconds=0.8)
        self.settle(0.3)

        # {[3]} Checkpoint: the band stays where it can
        bands = VGroup(staff.tie(0, "soprano", color=GREEN), staff.tie(1, "alto", color=GREEN),
                       staff.tie(2, "tenor", color=GREEN), staff.tie(3, "alto", color=GREEN))
        for i, v in ((0, "soprano"), (1, "soprano"), (1, "alto"), (2, "alto"), (2, "tenor"), (3, "tenor"), (3, "alto"), (4, "alto")):
            staff.voice(i, v).set_color(GREEN)
        self.play(FadeIn(bands), run_time=0.4)
        self.say("laws")
        play_chords(self, staff, seconds=1.1, last=1.4)
        self.settle(0.3)

        # {[4]} Checkpoint: the other voices take the shortest way
        moves = VGroup(*(staff.arrow(i, i + 1, v, color=HIGHLIGHT) for i, v in
                         ((0, "tenor"), (0, "alto"), (1, "tenor"), (1, "soprano"),
                          (2, "alto"), (2, "soprano"), (3, "tenor"), (3, "soprano"))))
        self.play(FadeIn(moves), run_time=0.4)
        self.say("nearest")
        play_voice(self, staff, "soprano", seconds=0.8)
        self.settle(0.3)

        # {[5]} Checkpoint: first and last — I in root position
        for i in (0, 4):
            numerals[i].set_color(HIGHLIGHT)
        self.say("ends")
        play_chords(self, staff, seconds=1.1, last=2.0)
        self.settle(0.3)

        # {[6]} Checkpoint: remember
        self.remember()


class TheSixFourChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the fifth in the bass
        self.title(tag=True)
        # the six-four alone: shown after I it would sound like a leap into
        # its bass, the very thing the next lesson forbids
        staff = ChordStaff([I64_PEDAL], width=8.0)
        staff.voice(0, "bass").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.play(FadeIn(staff.chord(0), shift=DOWN * 0.1), run_time=0.4)
        add_pitches_sound(self, list(I64_PEDAL), duration=1.8)
        self.caption("fifth")

        # {[2]} Checkpoint: a sixth and a fourth above the bass — I⁶₄
        figures = staff.figures(0, "6 4", color=HIGHLIGHT)
        # brackets only: the stacked figures under the bass carry the digits
        marks = VGroup(staff.interval(0, "bass", "tenor", None, color=HIGHLIGHT),
                       staff.interval(0, "bass", "soprano", None, color=HIGHLIGHT, side=-1))
        self.play(FadeIn(marks), FadeIn(figures), run_time=0.4)
        self.caption("name")

        # {[3]} Checkpoint: unsettled — its bass wants to be a root
        self.say("unsettled")
        add_pitches_sound(self, list(I64_PEDAL), duration=2.4)
        self.wait(2.5)
        self.settle(0.3)
        self.clear_stage()

        # {[4]} Checkpoint: it leans on V, over the same bass
        lean = ChordStaff([V_PEDAL, I64_PEDAL, V_PEDAL])
        numerals = lean.numerals(["V", ("I", "6 4"), "V"])
        holds = VGroup(lean.tie(0, "bass", color=HIGHLIGHT), lean.tie(1, "bass", color=HIGHLIGHT))
        for i in range(3):
            lean.voice(i, "bass").set_color(HIGHLIGHT)
        self.play(FadeIn(lean), FadeIn(numerals), FadeIn(holds), run_time=0.5)
        self.say("leans")
        play_chords(self, lean, seconds=1.4, last=2.0)
        self.settle(0.3)

        # {[5]} Checkpoint: treat it with care — its bass G doubled
        lean.voice(1, "alto").set_color(GREEN)
        lean.voice(1, "bass").set_color(GREEN)
        self.say("doubled")
        add_pitches_sound(self, list(I64_PEDAL), duration=2.0)
        self.wait(2.1)
        self.settle(0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class SixFourBass(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the wrong way — the bass leaps into the six-four
        self.title(tag=True)
        wrong = ChordStaff([III_LEAP, I64_HELD, V_AFTER])
        leap = wrong.arrow(0, 1, "bass", color=RED)
        wrong.voice(1, "bass").set_color(RED)
        label = wrong.above(1, self.t("leap"), color=RED, size=30)
        self.play(FadeIn(wrong), FadeIn(wrong.numerals(["iii", ("I", "6 4"), "V"])), FadeIn(leap), FadeIn(label), run_time=0.5)
        self.say("wrong")
        play_voice(self, wrong, "bass", seconds=0.9)
        play_chords(self, wrong, seconds=1.2, last=1.6, color=RED)
        self.settle(0.3)
        self.clear_stage()

        # {[2]} Checkpoint: better — the bass G is already there and stays
        right = ChordStaff([III6_HELD, I64_HELD, V_AFTER])
        numerals = right.numerals([("iii", "6"), ("I", "6 4"), "V"])
        for i in range(3):
            right.voice(i, "bass").set_color(GREEN)
        self.play(FadeIn(right.frame), FadeIn(right.chord(0)), FadeIn(right.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), FadeIn(right.tie(0, "bass", color=GREEN)), run_time=0.5)
        self.say("held")
        play_chords(self, right, order=[0, 1], seconds=1.3, last=1.6)
        self.settle(0.3)

        # {[3]} Checkpoint: ... and stays again into V
        self.play(FadeIn(right.chord(2)), FadeIn(numerals[2]), FadeIn(right.tie(1, "bass", color=GREEN)), run_time=0.4)
        self.say("after")
        play_chords(self, right, seconds=1.2, last=1.8)
        self.settle(0.3)

        # {[4]} Checkpoint: the rule — hold it, or reach it by step
        self.say("rule")
        play_voice(self, right, "bass", seconds=0.9)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()
