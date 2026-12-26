"""Module 04 lessons (Harmonielehre ch. IV, "Die VII. Stufe", pp. 53-62): the
diminished triad on vii and the first dissonance treatment — preparation,
resolution (vii° to iii), never doubling the dissonance, and the four
questions in a phrase.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules by tests/test_scene_examples.py. vii° always appears with
its preparing chord and its resolution, so the checker sees the whole duty.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/04-seventh-degree/scenes.py PrepareTheDissonance -w -l
"""

import numpy as np
from manimlib import DOWN, RIGHT, FadeIn, Line, VGroup

from theoria.audio import add_pitches_sound, add_sequence_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LessonScene, NoteRow, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, ORANGE, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_START = ("C3", "G3", "E4", "C5")
IV_PREP = ("F3", "A3", "F4", "C5")  # F (root of IV) in the alto: preparation by the octave
VII = ("B2", "D4", "F4", "D5")  # third doubled; F in the alto
III_RES = ("E3", "B3", "E4", "G5")  # F falls to E, root B to E a fourth up
V_UNPREP = ("G3", "D4", "G4", "B4")  # F will step in from G: unprepared
III_F_RISES = ("E3", "B3", "G4", "E5")  # F goes up to G: unresolved
II_PREP = ("D3", "D4", "F4", "A4")  # F (third of ii) in the alto
II_F_DOUBLED = ("D3", "A3", "F4", "F5")  # prepares two F's
VII_F_DOUBLED = ("B2", "D4", "F4", "F5")  # the dissonant fifth doubled
III_FROM_DOUBLED = ("E3", "B3", "E4", "E5")  # both F's fall: octaves, no G
I_PHRASE_START = ("C3", "E4", "G4", "C5")
I_PHRASE_END = ("C3", "C4", "E4", "G5")

CHORD_EXAMPLES = {
    "prepared-by-iv": {"key": "C", "chords": [("IV", IV_PREP), ("vii°", VII), ("iii", III_RES)]},
    "unprepared": {"key": "C", "chords": [("V", V_UNPREP), ("vii°", VII), ("iii", III_RES)],
                   "expect": {"SCH-DIM5-PREP"}},
    "f-rises": {"key": "C", "chords": [("IV", IV_PREP), ("vii°", VII), ("iii", III_F_RISES)],
                "expect": {"SCH-DIM5-RES"}},
    "fifth-doubled": {"key": "C", "chords": [("ii", II_F_DOUBLED), ("vii°", VII_F_DOUBLED), ("iii", III_FROM_DOUBLED)],
                      "expect": {"SCH-DIM5-DBL", "SCH-PAR-8"}},
    "third-doubled": {"key": "C", "chords": [("ii", II_PREP), ("vii°", VII), ("iii", III_RES)]},
    "phrase": {"key": "C", "chords": [("I", I_PHRASE_START), ("ii", II_PREP), ("vii°", VII),
                                      ("iii", III_RES), ("I", I_PHRASE_END)]},
}


def side_bracket(low, high, x, color):
    """A thin bracket at x joining two noteheads of one chord column."""
    a, b = low.get_center()[1], high.get_center()[1]
    return VGroup(
        Line(np.array([x, a, 0]), np.array([x, b, 0])),
        Line(np.array([x - 0.1, a, 0]), np.array([x, a, 0])),
        Line(np.array([x - 0.1, b, 0]), np.array([x, b, 0])),
    ).set_stroke(color, width=4)


class OddTriad(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I — a perfect fifth from C to G
        self.title(tag=True)
        triads = (("C4", "E4", "G4"), ("B4", "D5", "F5"))
        row = NoteRow([list(t) for t in triads], staff_space=0.42, spacing_ss=12.0, duration="whole", named=True)
        row.place(0.0, 1.1)
        numerals = row.labels_under(["I", "vii°"], size=46)
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(row.notes[0]), FadeIn(numerals[0]), run_time=0.5)

        def fifth(k, color, key):
            tones = row.tones(k)
            mark = side_bracket(tones[0][0], tones[2][0], tones[0][0].get_right()[0] + 0.3, color)
            name = words(self.t(key), 30, color, weight="BOLD").next_to(numerals[k], DOWN, buff=0.3)
            for tone in (tones[0], tones[2]):
                tone.set_color(color)
            numerals[k].set_color(color)
            self.play(FadeIn(mark), FadeIn(name), run_time=0.4)
            pitches = [triads[k][0], triads[k][2]]
            add_sequence_sound(self, pitches, note_duration=0.7)
            self.wait(1.4)
            add_pitches_sound(self, pitches, duration=1.6)
            self.wait(1.6)

        self.say("perfect")
        fifth(0, BLUE, "perfect-name")
        self.settle(0.3)

        # {[2]} Checkpoint: vii° — B up to F, a diminished fifth
        self.play(FadeIn(row.notes[1]), FadeIn(numerals[1]), run_time=0.4)
        self.say("diminished")
        fifth(1, RED, "dim-name")
        self.settle(0.3)

        # {[3]} Checkpoint: hear the two fifths side by side
        self.say("hear")
        for k in (0, 1):
            add_pitches_sound(self, [triads[k][0], triads[k][2]], duration=1.5)
            self.wait(1.7)
        self.settle(0.3)

        # {[4]} Checkpoint: not a near overtone — a dissonance that needs care
        self.say("dissonance")
        add_pitches_sound(self, list(triads[1]), duration=2.0)
        self.wait(2.0)
        self.settle(0.3)
        self.caption("care", extra=0.5)

        # {[5]} Checkpoint: remember
        self.remember()


class PrepareTheDissonance(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; IV to vii° — the F is already there
        self.title(tag=True)
        staff = ChordStaff([IV_PREP, VII, III_RES])
        numerals = staff.numerals(["IV", "vii°", "iii"])
        for i in (0, 1):
            staff.voice(i, "alto").set_color(GREEN)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.5)
        self.say("held")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=1.6)
        self.settle(0.3)

        # {[2]} Checkpoint: held in the same voice — prepared
        tie = staff.tie(0, "alto", color=GREEN)
        word = staff.above(1, self.t("word"), color=GREEN, size=30)
        self.play(FadeIn(tie), FadeIn(word), run_time=0.4)
        self.say("prepared")
        play_voice(self, staff, "alto", order=[0, 1], seconds=1.1)
        self.settle(0.3)
        self.play(FadeIn(staff.chord(2)), FadeIn(numerals[2]), run_time=0.4)
        play_chords(self, staff, seconds=1.1, last=1.6)
        self.clear_stage()

        # {[3]} Checkpoint: the wrong way — F steps in from G, unprepared
        wrong = ChordStaff([V_UNPREP, VII, III_RES])
        wrong.voice(1, "alto").set_color(RED)
        marks = VGroup(wrong.arrow(0, 1, "alto", color=RED), wrong.above(1, self.t("wrong-word"), color=RED, size=30))
        self.play(FadeIn(wrong), FadeIn(wrong.numerals(["V", "vii°", "iii"])), FadeIn(marks), run_time=0.5)
        self.say("wrong")
        play_voice(self, wrong, "alto", order=[0, 1], seconds=1.0)
        play_chords(self, wrong, seconds=1.1, last=1.6, color=RED)
        self.settle(0.3)
        self.clear_stage()

        # {[4]} Checkpoint: ii holds the F too — it can prepare as well
        other = ChordStaff([II_PREP, VII, III_RES])
        for i in (0, 1):
            other.voice(i, "alto").set_color(GREEN)
        self.play(FadeIn(other), FadeIn(other.numerals(["ii", "vii°", "iii"])), FadeIn(other.tie(0, "alto", color=GREEN)), run_time=0.5)
        self.say("before")
        play_chords(self, other, seconds=1.2, last=1.8)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class ResolveTheDissonance(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; F falls one step to E
        self.title(tag=True)
        staff = ChordStaff([IV_PREP, VII, III_RES])
        staff.voice(0, "alto").set_color(GREEN)
        staff.voice(1, "alto").set_color(GREEN)
        staff.voice(2, "alto").set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["IV", "vii°", "iii"])), FadeIn(staff.tie(0, "alto", color=GREEN)), run_time=0.5)
        fall = staff.arrow(1, 2, "alto", color=HIGHLIGHT)
        self.play(FadeIn(fall), run_time=0.4)
        self.say("falls")
        play_voice(self, staff, "alto", seconds=1.0)
        self.settle(0.3)

        # {[2]} Checkpoint: the root leaps a fourth up — vii° to iii
        staff.voice(1, "bass").set_color(BLUE)
        staff.voice(2, "bass").set_color(BLUE)
        leap = staff.arrow(1, 2, "bass", color=BLUE)
        self.play(FadeIn(leap), run_time=0.4)
        self.say("root")
        play_voice(self, staff, "bass", order=[1, 2], seconds=1.0)
        self.settle(0.3)

        # {[3]} Checkpoint: hear the tension released
        self.say("hear")
        play_chords(self, staff, seconds=1.3, last=2.0)
        self.settle(0.3)
        self.clear_stage()

        # {[4]} Checkpoint: the wrong way — F rises to G
        wrong = ChordStaff([IV_PREP, VII, III_F_RISES])
        wrong.voice(1, "alto").set_color(RED)
        wrong.voice(2, "alto").set_color(RED)
        marks = VGroup(wrong.arrow(1, 2, "alto", color=RED), wrong.above(2, self.t("wrong-word"), color=RED, size=30))
        self.play(FadeIn(wrong), FadeIn(wrong.numerals(["IV", "vii°", "iii"])), FadeIn(marks), run_time=0.5)
        self.say("wrong")
        play_chords(self, wrong, seconds=1.2, last=1.8, color=RED)
        self.settle(0.3)

        # {[5]} Checkpoint: remember
        self.remember()


class NeverDoubleTheDissonance(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; two voices carry the F
        self.title(tag=True)
        wrong = ChordStaff([II_F_DOUBLED, VII_F_DOUBLED, III_FROM_DOUBLED])
        for voice in ("alto", "soprano"):
            wrong.voice(1, voice).set_color(RED)
        self.play(FadeIn(wrong.frame), FadeIn(wrong.chord(0)), FadeIn(wrong.chord(1)),
                  FadeIn(wrong.numerals(["ii", "vii°", None])), run_time=0.5)
        add_pitches_sound(self, list(VII_F_DOUBLED), duration=1.6)
        self.caption("wrong")

        # {[2]} Checkpoint: both fall — the same step in octaves
        falls = VGroup(*(wrong.arrow(1, 2, v, color=RED) for v in ("alto", "soprano")))
        for voice in ("alto", "soprano"):
            wrong.voice(2, voice).set_color(RED)
        self.play(FadeIn(wrong.chord(2)), FadeIn(wrong.numeral(2, "iii")), FadeIn(falls), run_time=0.5)
        self.say("octaves")
        play_chords(self, wrong, order=[1, 2], seconds=1.4, last=1.8, voices=("alto", "soprano"), color=RED)
        self.settle(0.3)

        # {[3]} Checkpoint: iii comes out lopsided — no G
        self.say("lopsided")
        play_chords(self, wrong, order=[2], seconds=1.8, last=2.0, color=ORANGE)
        self.settle(0.3)
        self.clear_stage()

        # {[4]} Checkpoint: the right way — double the third, D
        right = ChordStaff([II_PREP, VII, III_RES])
        for voice in ("tenor", "soprano"):
            right.voice(1, voice).set_color(GREEN)
        right.voice(1, "alto").set_color(HIGHLIGHT)
        fall = right.arrow(1, 2, "alto", color=HIGHLIGHT)
        self.play(FadeIn(right), FadeIn(right.numerals(["ii", "vii°", "iii"])), FadeIn(fall), run_time=0.5)
        add_pitches_sound(self, list(VII), duration=1.6)
        self.caption("right")

        # {[5]} Checkpoint: one fall is enough
        self.say("hear")
        play_chords(self, right, seconds=1.3, last=2.0)
        self.settle(0.3)

        # {[6]} Checkpoint: remember
        self.remember()


class FourQuestions(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the phrase I-ii-vii°-iii-I
        self.title(tag=True)
        staff = ChordStaff([I_PHRASE_START, II_PREP, VII, III_RES, I_PHRASE_END])
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "ii", "vii°", "iii", "I"])), run_time=0.5)
        self.say("phrase")
        play_chords(self, staff, seconds=1.1, last=1.6)
        self.settle(0.3)

        # {[2]} Checkpoint: a fourth question — is there a dissonance?
        staff.voice(2, "alto").set_color(RED)
        staff.voice(2, "bass").set_color(RED)
        add_pitches_sound(self, list(VII), duration=1.6)
        self.caption("new")

        # {[3]} Checkpoint: before vii° — prepare (the F of ii held)
        staff.voice(1, "alto").set_color(GREEN)
        staff.voice(2, "alto").set_color(GREEN)
        self.play(FadeIn(staff.tie(1, "alto", color=GREEN)), run_time=0.4)
        self.say("prepare")
        play_voice(self, staff, "alto", order=[1, 2], seconds=1.0)
        self.settle(0.3)

        # {[4]} Checkpoint: after vii° — resolve (F falls to E)
        staff.voice(3, "alto").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.arrow(2, 3, "alto", color=HIGHLIGHT)), run_time=0.4)
        self.say("resolve")
        play_voice(self, staff, "alto", order=[2, 3], seconds=1.0)
        self.settle(0.3)

        # {[5]} Checkpoint: the band stays only where it can — B leaves the bass
        staff.voice(2, "bass").set_color(BLUE)
        staff.voice(3, "tenor").set_color(BLUE)
        self.play(FadeIn(staff.arrow(2, 3, "bass", color=BLUE)), run_time=0.4)
        self.say("band")
        play_chords(self, staff, order=[2, 3], seconds=1.3, last=1.6, voices=("bass", "tenor"))
        self.settle(0.3)

        # {[6]} Checkpoint: the whole phrase again
        self.say("hear")
        play_chords(self, staff, seconds=1.1, last=2.0)
        self.settle(0.3)

        # {[7]} Checkpoint: remember
        self.remember()
