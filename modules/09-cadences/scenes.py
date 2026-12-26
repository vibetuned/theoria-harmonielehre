"""Module 09 lessons (Harmonielehre ch. VII pp. 153-177 and ch. VIII pp. 178-181):
closes and cadences, one per video — the full close (IV or ii, V, I), the
half close, the plagal close after a full close, the deceptive cadence in
major and in minor, the cadential six-four (its role in the cadence; the
six-four as an inversion belongs to module 05), and the freer vii°6.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/09-cadences/scenes.py TheFullClose -w -l
"""

from manimlib import FadeIn, FadeOut, VGroup

from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import STAGE_TOP_TAGGED, LessonScene, bracket
from theoria.theme import BLUE, GREEN, HIGHLIGHT, ORANGE

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_C = ("C3", "E4", "G4", "C5")
IV_C = ("F3", "F4", "A4", "C5")
V_C = ("G3", "D4", "G4", "B4")
II_C = ("D3", "D4", "F4", "A4")
# the half close: I - vi - IV - V
VI_HALF = ("A2", "E4", "A4", "C5")
IV_HALF = ("F2", "F4", "A4", "C5")
V_HALF = ("G2", "D4", "G4", "B4")
# the deceptive cadence and the close prepared again
VI_DECEPTIVE = ("A3", "C4", "E4", "A4")
IV_AGAIN = ("F3", "C4", "F4", "A4")
V_AGAIN = ("G3", "B3", "D4", "G4")
I_AGAIN = ("C3", "C4", "E4", "G4")
# A minor: i - iv - V - VI (G sharp rises, the third of VI doubled)
I_A = ("A2", "C4", "E4", "A4")
IV_A = ("D3", "D4", "F4", "A4")
V_A = ("E3", "B3", "E4", "G#4")
VI_A = ("F3", "A3", "C4", "A4")
# the cadential six-four over the bass of V
I64 = ("G3", "E4", "G4", "C5")
# the freer vii°6, in C and in A minor
VII6_C = ("D3", "D4", "F4", "B4")
I6_C = ("E3", "C4", "G4", "C5")
VII6_A = ("B2", "B3", "D4", "G#4")
I6_A = ("C3", "A3", "E4", "A4")

CHORD_EXAMPLES = {
    "full-close": {"key": "C", "chords": [("I", I_C), ("IV", IV_C), ("V", V_C), ("I", I_C)]},
    "full-close-ii": {"key": "C", "chords": [("I", I_C), ("ii", II_C), ("V", V_C), ("I", I_C)]},
    "half-close": {"key": "C", "chords": [("I", I_C), ("vi", VI_HALF), ("IV", IV_HALF), ("V", V_HALF)]},
    "plagal": {"key": "C", "chords": [("I", I_C), ("V", V_C), ("I", I_C), ("IV", IV_C), ("I", I_C)]},
    "deceived": {"key": "C", "chords": [("I", I_C), ("IV", IV_C), ("V", V_C), ("vi", VI_DECEPTIVE)]},
    "close-again": {"key": "C", "chords": [("vi", VI_DECEPTIVE), ("IV", IV_AGAIN), ("V", V_AGAIN), ("I", I_AGAIN)]},
    "deceptive-minor": {"key": "a", "chords": [("i", I_A), ("iv", IV_A), ("V", V_A), ("VI", VI_A)]},
    "cadential-six-four": {"key": "C", "chords": [("I", I_C), ("IV", IV_C), ("I6/4", I64), ("V", V_C), ("I", I_C)]},
    "freer-vii": {"key": "C", "chords": [("I", I_C), ("vii°6", VII6_C), ("I6", I6_C)]},
    "freer-vii-minor": {"key": "a", "chords": [("i", I_A), ("vii°6", VII6_A), ("i6", I6_A)]},
}

CHORD_SECONDS = 1.3


# --- local helpers ----------------------------------------------------------


def system(chords, top: float = STAGE_TOP_TAGGED, bottom: float = -2.45, room: float = 0.85, **kwargs) -> ChordStaff:
    """A ChordStaff between `top` and `bottom` whose staff space is chosen so
    it fits WITHOUT the kit's fit() shrinking it (fit() scales the notes
    but keeps the numeral offset, so shrunk numerals hang into the caption
    band); `room` is the space kept under the notes for numerals (more for
    figures above numerals)."""
    ss = kwargs.pop("staff_space", 0.3)
    trial = ChordStaff(chords, staff_space=ss, bounds=None, **kwargs)
    span = trial.notes_top() - trial.notes_bottom()
    if span + room > top - bottom:
        ss *= (top - bottom - room) / span * 0.98
    return ChordStaff(chords, staff_space=ss, bounds=None, **kwargs).fit(top, bottom, numeral_room=room)


def show(scene, staff: ChordStaff, numerals: VGroup, run_time: float = 0.5):
    scene.play(FadeIn(staff), FadeIn(numerals), run_time=run_time)


def over(staff: ChordStaff, i: int, j: int, text: str, color) -> VGroup:
    """A bracket over chords i..j, its label above (names a stretch)."""
    pad = 0.35
    return bracket(staff.x(i) - pad, staff.x(j) + pad, staff.notes_top() + 0.35, text, color=color,
                   below=False, size=32)


# ---------------------------------------------------------------------------


class TheFullClose(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I - IV - V - I
        self.title(tag=True)
        staff = system([I_C, IV_C, V_C, I_C])
        numerals = staff.numerals(["I", "IV", "V", "I"])
        show(self, staff, numerals)
        self.say("stop")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.2)
        self.settle()

        # {[2]} Checkpoint: IV brings F — not G major
        for v in ("bass", "tenor"):
            staff.voice(1, v).set_color(BLUE)
        numerals[1].set_color(BLUE)
        self.say("f")
        play_chords(self, staff, order=[1], last=2.0, color=BLUE)
        self.settle()

        # {[3]} Checkpoint: V brings B — not F major
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        numerals[2].set_color(HIGHLIGHT)
        self.say("b")
        play_chords(self, staff, order=[2], last=2.0)
        self.settle()

        # {[4]} Checkpoint: F and B together: only C major — home to I
        numerals[3].set_color(GREEN)
        self.say("only")
        play_chords(self, staff, order=[1, 2, 3], seconds=1.4, last=2.4, color=GREEN)
        self.settle()
        self.clear_stage()

        # {[5]} Checkpoint: ii stands in for IV
        staff = system([I_C, II_C, V_C, I_C])
        numerals = staff.numerals(["I", "ii", "V", "I"])
        staff.voice(1, "alto").set_color(BLUE)
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        numerals[1].set_color(BLUE)
        show(self, staff, numerals)
        self.say("ii")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.4)
        self.settle()

        # {[6]} Checkpoint: remember
        self.remember()


class TheHalfClose(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a phrase that stops on V
        self.title(tag=True)
        staff = system([I_C, VI_HALF, IV_HALF, V_HALF])
        numerals = staff.numerals(["I", "vi", "IV", "V"])
        show(self, staff, numerals)
        self.say("phrase")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.4)
        self.settle()

        # {[2]} Checkpoint: V pulls on — a comma
        numerals[3].set_color(BLUE)
        self.say("comma")
        play_chords(self, staff, order=[3], last=2.6, color=BLUE, keep=True)
        self.settle()

        # {[3]} Checkpoint: the phrase breathes
        self.say("breathe")
        staff.restore(3)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.6, color=BLUE)
        self.settle()

        # {[4]} Checkpoint: remember
        self.remember()


class ThePlagalClose(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; first the real close, V to I
        self.title(tag=True)
        staff = system([I_C, V_C, I_C, IV_C, I_C], top=2.6)
        numerals = staff.numerals(["I", "V", "I", "IV", "I"])
        full = over(staff, 1, 2, self.t("full"), GREEN)
        self.play(FadeIn(staff.frame), *(FadeIn(staff.chord(i)) for i in range(3)),
                  *(FadeIn(numerals[i]) for i in range(3)), run_time=0.5)
        self.say("first")
        self.play(FadeIn(full), run_time=0.3)
        play_chords(self, staff, order=[0, 1, 2], seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: then IV to I — the Amen
        plagal = over(staff, 3, 4, self.t("plagal"), BLUE)
        numerals[3].set_color(BLUE)
        self.say("amen")
        self.play(FadeIn(staff.chord(3)), FadeIn(staff.chord(4)), FadeIn(numerals[3]), FadeIn(numerals[4]),
                  FadeIn(plagal), run_time=0.5)
        play_chords(self, staff, order=[2, 3, 4], seconds=1.6, last=2.6, color=BLUE)
        self.settle()

        # {[3]} Checkpoint: it confirms what V to I has done
        self.say("confirm")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.6)
        self.settle()

        # {[4]} Checkpoint: remember
        self.remember()


class TheDeceptiveCadence(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the full close you know
        self.title(tag=True)
        staff = system([I_C, IV_C, V_C, I_C])
        twin = system([I_C, IV_C, V_C, VI_DECEPTIVE])  # same layout, vi in place of I
        numerals = staff.numerals(["I", "IV", "V", "I"])
        show(self, staff, numerals)
        self.say("expect")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.2)
        self.settle()

        # {[2]} Checkpoint: V goes to vi instead — deceived
        vi = twin.chord(3).set_color(ORANGE)
        vi_numeral = twin.numeral(3, "vi", color=ORANGE)
        verdict = twin.above(3, self.t("deceptive"), color=ORANGE)
        self.say("instead")
        self.play(FadeOut(staff.chord(3)), FadeOut(numerals[3]), FadeIn(vi), FadeIn(vi_numeral),
                  FadeIn(verdict), run_time=0.5)
        staff.voices[3] = twin.voices[3]
        staff.chords[3] = VI_DECEPTIVE
        play_chords(self, staff, order=[1, 2, 3], seconds=1.4, last=2.4)
        self.settle()

        # {[3]} Checkpoint: the phrase goes on — the close can come again
        self.caption("again-why")
        self.clear_stage()

        # {[4]} Checkpoint: IV, V, I again — and it lands
        staff = system([VI_DECEPTIVE, IV_AGAIN, V_AGAIN, I_AGAIN])
        numerals = staff.numerals(["vi", "IV", "V", "I"])
        numerals[0].set_color(ORANGE)
        numerals[3].set_color(GREEN)
        show(self, staff, numerals)
        self.say("again")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.6)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class DeceptiveInMinor(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; i - iv - V - VI in A minor
        self.title(tag=True)
        staff = system([I_A, IV_A, V_A, VI_A], key="a")
        numerals = staff.numerals(["i", "iv", "V", "VI"])
        numerals[3].set_color(ORANGE)
        show(self, staff, numerals)
        self.say("minor")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.2)
        self.settle()

        # {[2]} Checkpoint: G sharp is a turning point — it rises to A
        staff.voice(2, "soprano").set_color(BLUE)
        rise = staff.arrow(2, 3, "soprano", color=BLUE)
        self.say("rises")
        self.play(FadeIn(rise), run_time=0.4)
        play_voice(self, staff, "soprano", order=[2, 3], seconds=1.1)
        self.settle()

        # {[3]} Checkpoint: the other voices move against the bass
        moves = VGroup(staff.arrow(2, 3, "tenor", color=GREEN), staff.arrow(2, 3, "alto", color=GREEN),
                       staff.arrow(2, 3, "bass", color=BLUE))
        self.say("against")
        self.play(FadeIn(moves), run_time=0.4)
        play_chords(self, staff, order=[2, 3], seconds=1.5, last=2.2)
        self.settle()

        # {[4]} Checkpoint: the third of VI, A, is doubled
        staff.voice(3, "tenor").set_color(HIGHLIGHT)
        staff.voice(3, "soprano").set_color(HIGHLIGHT)
        self.say("double")
        play_chords(self, staff, order=[3], last=2.4)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class TheCadentialSixFour(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I - IV - I six-four - V - I
        self.title(tag=True)
        staff = system([I_C, IV_C, I64, V_C, I_C], room=1.6)
        numerals = staff.numerals(["I", "IV", "I", "V", "I"], buff=1.05)
        show(self, staff, numerals)
        self.say("cadence")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.2)
        self.settle()

        # {[2]} Checkpoint: the bass reaches G early and stays
        for i in (2, 3):
            staff.voice(i, "bass").set_color(BLUE)
        held = staff.tie(2, "bass", color=BLUE)
        self.say("bass")
        self.play(FadeIn(held), run_time=0.4)
        play_voice(self, staff, "bass", order=[1, 2, 3], seconds=1.0)
        self.settle()

        # {[3]} Checkpoint: 6 falls to 5, 4 falls to 3 — that is V
        six_four, five_three = staff.figures(2, "6 4"), staff.figures(3, "5 3")
        for group in (six_four, five_three):
            group[0].set_color(GREEN)
            group[1].set_color(HIGHLIGHT)
        staff.voice(2, "tenor").set_color(GREEN)
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        falls = VGroup(staff.arrow(2, 3, "tenor", color=GREEN), staff.arrow(2, 3, "soprano", color=HIGHLIGHT))
        self.say("lean")
        self.play(FadeIn(six_four), FadeIn(five_three), FadeIn(falls), run_time=0.5)
        play_chords(self, staff, order=[2, 3], seconds=1.8, last=2.2)
        self.settle()

        # {[4]} Checkpoint: a delay before V — then the close feels certain
        self.say("delay")
        play_chords(self, staff, order=[1, 2, 3, 4], seconds=1.4, last=2.6)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class TheFreerSeventhDegree(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I - vii°6 - I6, the bass walks up
        self.title(tag=True)
        staff = system([I_C, VII6_C, I6_C], width=10.0)
        numerals = staff.numerals(["I", ("vii°", "6"), ("I", "6")])
        walk = VGroup(staff.arrow(0, 1, "bass", color=BLUE), staff.arrow(1, 2, "bass", color=BLUE))
        show(self, staff, numerals)
        self.say("passing")
        self.play(FadeIn(walk), run_time=0.4)
        play_chords(self, staff, seconds=1.4, last=2.2)
        self.settle()

        # {[2]} Checkpoint: the diminished fifth arrives unprepared
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        self.say("free")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0)
        self.settle()

        # {[3]} Checkpoint: its third, D, is doubled
        staff.voice(1, "bass").set_color(BLUE)
        staff.voice(1, "tenor").set_color(BLUE)
        self.say("third")
        play_chords(self, staff, order=[1], last=2.2, color=BLUE)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: in minor — and G sharp still rises
        staff = system([I_A, VII6_A, I6_A], key="a", width=10.0)
        numerals = staff.numerals(["i", ("vii°", "6"), ("i", "6")])
        staff.voice(1, "soprano").set_color(BLUE)
        marks = VGroup(staff.arrow(1, 2, "soprano", color=BLUE),
                       staff.arrow(0, 1, "bass", color=BLUE), staff.arrow(1, 2, "bass", color=BLUE))
        show(self, staff, numerals)
        self.say("minor")
        self.play(FadeIn(marks), run_time=0.4)
        play_chords(self, staff, seconds=1.4, last=2.2)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()
