"""Module 13 lessons (Harmonielehre ch. XIII, "Beziehungen zur
Moll-Unterdominante"): the tonic as the dominant of F minor, iv after IV,
♭VI reached by half steps, and the Neapolitan sixth as a stand-in for ii.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/13-minor-subdominant/scenes.py TheNeapolitan -w -l
"""

from manimlib import FadeIn, FadeOut, VGroup

from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LessonScene
from theoria.theme import BLUE, GREEN, HIGHLIGHT, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano), C major ---
I_C = ("C3", "E4", "G4", "C5")
IV_MINOR = ("F2", "F4", "A-4", "C5")  # E (tenor) rises to F, as a leading tone would
V_C = ("G2", "D4", "G4", "B4")
# IV6 -> iv6: the chromatic third in the bass (p. 277), A - A flat - G
IV6 = ("A2", "F4", "F4", "C5")
IV6_MINOR = ("A-2", "F4", "F4", "C5")
# the flat six, reached by half steps; both borrowed tones fall
FLAT_VI = ("A-2", "E-4", "A-4", "C5")
IV6_AFTER = ("A-2", "C4", "F4", "C5")
V_LOW = ("G2", "B3", "D4", "G4")
I_LOW = ("C3", "C4", "E4", "G4")
# ii6 and the Neapolitan in the same spacing, then the six-four
II6 = ("F2", "F4", "A4", "D5")
N6 = ("F2", "F4", "A-4", "D-5")  # bass F doubled
I64 = ("G2", "E4", "G4", "C5")

CHORD_EXAMPLES = {
    "tonic-to-f-minor": {"key": "C", "chords": [("I", I_C), ("iv", IV_MINOR), ("V", V_C), ("I", I_C)]},
    "light-dims": {"key": "C", "chords": [("I", I_C), ("IV6", IV6), ("iv6", IV6_MINOR), ("V", V_C), ("I", I_C)]},
    "climbs-back": {"key": "C", "chords": [("iv6", IV6_MINOR), ("IV6", IV6)], "expect": {"SCH-LOW6"}},
    "flat-six": {"key": "C", "chords": [
        ("I", I_C), ("♭VI", FLAT_VI), ("iv6", IV6_AFTER), ("V", V_LOW), ("I", I_LOW)]},
    "ii6-cadence": {"key": "C", "chords": [("I", I_C), ("ii6", II6), ("I6/4", I64), ("V", V_C), ("I", I_C)]},
    "neapolitan-cadence": {"key": "C", "chords": [("I", I_C), ("♭II6", N6), ("I6/4", I64), ("V", V_C), ("I", I_C)]},
    "neapolitan-to-v": {"key": "C", "chords": [("I", I_C), ("♭II6", N6), ("V", V_C), ("I", I_C)]},
}

CHORD_SECONDS = 1.3


class TheMinorSubdominant(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; C major as a dominant, leading to F minor
        self.title(tag=True)
        staff = ChordStaff([I_C, IV_MINOR, V_C, I_C])
        labels = staff.numerals(["I", "iv", "V", "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(labels[0]), FadeIn(labels[1]), run_time=0.5)
        self.say("dominant")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: E rises to F, like a leading tone
        staff.voice(0, "tenor").set_color(GREEN)
        rise = staff.arrow(0, 1, "tenor", color=GREEN)
        self.play(FadeIn(rise), run_time=0.3)
        self.say("lead")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=1.6, voices=("tenor",))
        self.settle()

        # {[3]} Checkpoint: F minor's chords may join C major — iv first
        staff.voice(1, "alto").set_color(BLUE)
        labels[1].set_color(BLUE)
        self.caption("join")
        self.caption("marriage", extra=0.3)

        # {[4]} Checkpoint: iv in a cadence
        self.play(FadeOut(rise), FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(labels[2]), FadeIn(labels[3]),
                  run_time=0.5)
        self.say("cadence")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class TheLightDims(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; IV then iv
        self.title(tag=True)
        staff = ChordStaff([I_C, IV6, IV6_MINOR, V_C, I_C])
        labels = staff.numerals(["I", ("IV", "6"), ("iv", "6"), "V", "I"])
        self.play(FadeIn(staff), FadeIn(labels), run_time=0.5)
        self.say("light")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: the bass sinks by half steps — A, A flat, G
        for i, color in ((1, HIGHLIGHT), (2, BLUE), (3, BLUE)):
            staff.voice(i, "bass").set_color(color)
        steps = VGroup(staff.arrow(1, 2, "bass", color=BLUE), staff.arrow(2, 3, "bass", color=BLUE))
        self.play(FadeIn(steps), run_time=0.3)
        self.say("bass")
        play_voice(self, staff, "bass", order=[1, 2, 3], seconds=1.0)
        self.settle()
        self.caption("schoenberg")

        # {[3]} Checkpoint: the lowered tone falls
        self.say("falls")
        play_chords(self, staff, order=[2, 3], seconds=1.5, last=1.8, color=BLUE)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: climbing back up to A (wrong)
        wrong = ChordStaff([IV6_MINOR, IV6], width=9.5)
        w_labels = wrong.numerals([("iv", "6"), ("IV", "6")])
        for i in (0, 1):
            wrong.voice(i, "bass").set_color(RED)
        climb = wrong.arrow(0, 1, "bass", color=RED)
        self.play(FadeIn(wrong), FadeIn(w_labels), FadeIn(climb), run_time=0.5)
        self.say("wrong", color=RED)
        play_chords(self, wrong, seconds=1.5, last=1.8, color=RED)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class TheFlatSix(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; C stays, E and G move a half step
        self.title(tag=True)
        staff = ChordStaff([I_C, FLAT_VI, IV6_AFTER, V_LOW, I_LOW])
        labels = staff.numerals(["I", "♭VI", ("iv", "6"), "V", "I"])
        held = staff.connect(0, 1, "soprano", color=GREEN, width=7)
        moves = VGroup(staff.arrow(0, 1, "tenor", color=BLUE), staff.arrow(0, 1, "alto", color=HIGHLIGHT))
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(labels[0]), FadeIn(labels[1]), run_time=0.5)
        self.play(FadeIn(held), FadeIn(moves), run_time=0.4)
        self.say("steps")
        play_chords(self, staff, order=[0, 1], seconds=1.5, last=1.8)
        self.settle()

        # {[2]} Checkpoint: A flat major — two borrowed tones
        for v in ("bass", "tenor", "alto"):
            staff.voice(1, v).set_color(HIGHLIGHT)
        labels[1].set_color(HIGHLIGHT)
        self.caption("flat-six")
        self.caption("connect", extra=0.3)

        # {[3]} Checkpoint: both borrowed tones fall
        self.play(FadeOut(held), FadeOut(moves), FadeIn(staff.chord(2)), FadeIn(staff.chord(3)),
                  FadeIn(labels[2]), FadeIn(labels[3]), run_time=0.5)
        falls = VGroup(staff.arrow(1, 2, "tenor", color=BLUE), staff.arrow(2, 3, "bass", color=BLUE))
        self.play(FadeIn(falls), run_time=0.3)
        self.say("fall")
        play_chords(self, staff, order=[1, 2, 3], seconds=1.3, last=1.6)
        self.settle()

        # {[4]} Checkpoint: the whole cadence
        self.play(FadeIn(staff.chord(4)), FadeIn(labels[4]), run_time=0.4)
        self.say("hear")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class TheNeapolitan(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a familiar cadence with ii6
        self.title(tag=True)
        staff = ChordStaff([I_C, II6, I64, V_C, I_C])
        labels = staff.numerals(["I", ("ii", "6"), ("I", "6 4"), "V", "I"])
        self.play(FadeIn(staff), FadeIn(labels), run_time=0.5)
        self.say("cadence")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: darken two tones — the Neapolitan sixth
        dark = ChordStaff([I_C, N6, I64, V_C, I_C])
        new_alto = dark.voice(1, "alto").set_color(HIGHLIGHT)
        new_soprano = dark.voice(1, "soprano").set_color(HIGHLIGHT)
        new_label = dark.numeral(1, "♭II", figures="6", color=HIGHLIGHT)
        self.say("darken")
        self.play(FadeOut(staff.voice(1, "alto")), FadeOut(staff.voice(1, "soprano")), FadeOut(labels[1]),
                  FadeIn(new_alto), FadeIn(new_soprano), FadeIn(new_label), run_time=0.8)
        staff.voices[1][2], staff.voices[1][3] = new_alto, new_soprano
        staff.chords[1] = N6
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[3]} Checkpoint: it stands in for ii; its tones come from F minor
        self.caption("standin", extra=0.3)

        # {[4]} Checkpoint: D flat falls to C over the six-four
        fall = staff.arrow(1, 2, "soprano", color=BLUE)
        staff.voice(2, "soprano").set_color(BLUE)
        self.play(FadeIn(fall), run_time=0.3)
        self.say("falls")
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=1.8)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class NeapolitanToTheDominant(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; right after I
        self.title(tag=True)
        staff = ChordStaff([I_C, N6, V_C, I_C])
        labels = staff.numerals(["I", ("♭II", "6"), "V", "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(labels[0]), FadeIn(labels[1]), run_time=0.5)
        self.say("place")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: the bass F doubled
        for v in ("bass", "tenor"):
            staff.voice(1, v).set_color(GREEN)
        self.say("double")
        play_chords(self, staff, order=[1], last=2.0, voices=("bass", "tenor"), color=GREEN)
        self.settle()

        # {[3]} Checkpoint: straight to V
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(labels[2]), FadeIn(labels[3]), run_time=0.5)
        self.say("direct")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[4]} Checkpoint: D flat falls to B — a diminished third
        staff.voice(1, "soprano").set_color(BLUE)
        staff.voice(2, "soprano").set_color(BLUE)
        fall = staff.arrow(1, 2, "soprano", color=BLUE)
        self.play(FadeIn(fall), run_time=0.3)
        self.say("third")
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=1.8, voices=("soprano",))
        self.settle(extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()
