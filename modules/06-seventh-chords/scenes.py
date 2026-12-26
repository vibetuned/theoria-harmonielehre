"""Module 06 lessons (Harmonielehre ch. IV, "Septakkorde" pp. 99-115): the
seventh chord — what it is, its preparation, its resolution (and why it is
never doubled), its four positions, the 2 chord, and chains of sevenths.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/06-seventh-chords/scenes.py TheSeventhChord -w -l
"""

import numpy as np
from manimlib import DOWN, FadeIn, FadeOut, VGroup

from theoria.audio import add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LABEL_SIZE, LessonScene, NoteRow, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
V7_COMPLETE = ("G2", "D4", "F4", "B4")  # G B D F, each tone once
# preparation and resolution: ii - V7 - I (the F of ii held; V7 without its
# fifth, root doubled; I complete)
II_PREP = ("D3", "A3", "F4", "D5")
V7_PREP = ("G2", "G3", "F4", "B4")
I_RES = ("C3", "G3", "E4", "C5")
I_BEFORE = ("C3", "G3", "E4", "C5")  # no F before V7: unprepared
I_RISEN = ("C3", "G3", "G4", "C5")  # F rose to G
# the doubled seventh: both Fs fall to E in octaves
II_DOUBLED = ("D3", "F3", "A3", "F4")
V7_DOUBLED = ("G2", "F3", "B3", "F4")
I_DOUBLED = ("C3", "E3", "C4", "E4")
# the four positions of V7
V65 = ("B2", "D4", "F4", "G4")
V43 = ("D3", "G3", "B3", "F4")
V2 = ("F3", "D4", "G4", "B4")
# the 2 chord: IV - V2 - I6 (F prepared and falling in the bass)
IV_BASS_F = ("F3", "F4", "A4", "C5")
I6 = ("E3", "C4", "G4", "C5")
# a chain: I - vi7 - ii7 - V7 - I (ii7 without its fifth)
I_CHAIN = ("C3", "E4", "G4", "C5")
VI7 = ("A2", "E4", "G4", "C5")
II7 = ("D3", "D4", "F4", "C5")
V7_CHAIN = ("G3", "D4", "F4", "B4")
I_CHAIN_END = ("C3", "C4", "E4", "G4")

CHORD_EXAMPLES = {
    "complete-v7": {"key": "C", "connect": False, "chords": [("V7", V7_COMPLETE)]},
    "prepared": {"key": "C", "chords": [("ii", II_PREP), ("V7", V7_PREP), ("I", I_RES)]},
    "unprepared": {"key": "C", "chords": [("I", I_BEFORE), ("V7", V7_PREP), ("I", I_RES)],
                   "expect": {"SCH-7-PREP"}},
    "seventh-rises": {"key": "C", "chords": [("ii", II_PREP), ("V7", V7_PREP), ("I", I_RISEN)],
                      "expect": {"SCH-7-RES"}},
    "seventh-doubled": {"key": "C", "chords": [("ii", II_DOUBLED), ("V7", V7_DOUBLED), ("I", I_DOUBLED)],
                        "expect": {"SCH-7-DBL", "SCH-PAR-8"}},
    "positions": {"key": "C", "connect": False,
                  "chords": [("V7", V7_COMPLETE), ("V6/5", V65), ("V4/3", V43), ("V2", V2)]},
    "two-chord": {"key": "C", "chords": [("IV", IV_BASS_F), ("V2", V2), ("I6", I6)]},
    "chain": {"key": "C", "chords": [("I", I_CHAIN), ("vi7", VI7), ("ii7", II7), ("V7", V7_CHAIN),
                                     ("I", I_CHAIN_END)]},
}

STACK = ("G4", "B4", "D5", "F5")  # the chord built third by third
CHORD_SECONDS = 1.4


# --- local helpers ----------------------------------------------------------


def labels_right(heads, texts, x: float, colors=None, size: float = LABEL_SIZE) -> VGroup:
    """Labels in a column to the RIGHT of a staff's end (off the staff
    lines), each at the height of its notehead."""
    group = VGroup()
    for k, (head, text) in enumerate(zip(heads, texts)):
        color = colors[k] if colors else INK
        mob = words(text, size, color, weight="BOLD")
        mob.move_to(np.array([x + mob.get_width() / 2, head.get_center()[1], 0.0]))
        group.add(mob)
    return group


def interval(staff: ChordStaff, i: int, low, high, text: str, color=HIGHLIGHT, side: float = 1.0) -> VGroup:
    """ChordStaff.interval with its label moved into the gap between the
    staves when the bracket spans both (the kit centres it on the bracket,
    which can put the words on a staff line)."""
    mark = staff.interval(i, low, high, text, color=color, side=side)
    line = mark[0]
    top = min(line.get_top()[1], staff.staves["treble"].get_bottom()[1])
    bottom = max(line.get_bottom()[1], staff.staves["bass"].get_top()[1])
    if top - bottom > 0.4:
        mark[-1].set_y((top + bottom) / 2)
    return mark


def show(scene, staff: ChordStaff, numerals: VGroup, run_time: float = 0.5):
    scene.play(FadeIn(staff), FadeIn(numerals), run_time=run_time)


# ---------------------------------------------------------------------------


class TheSeventhChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a triad, built third by third
        self.title(tag=True)
        row = NoteRow([list(STACK)], staff_space=0.62, duration="whole", left_margin_ss=5.0, right_margin_ss=3.0)
        row.place(-1.6, 0.5)
        tones = row.tones(0)
        names = labels_right([t[0] for t in tones], [self.t(k) for k in ("root", "third", "fifth", "seventh")],
                             row.staff.get_right()[0] + 0.45,
                             colors=[INK, INK, INK, HIGHLIGHT], size=38)
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)
        self.say("build")
        for k in range(3):
            self.play(FadeIn(tones[k], shift=DOWN * 0.1), FadeIn(names[k]), run_time=0.35)
            add_pitches_sound(self, [STACK[k]], duration=0.8)
            self.wait(0.7)
        add_pitches_sound(self, list(STACK[:3]), duration=1.6)
        self.wait(1.8)
        self.settle()

        # {[2]} Checkpoint: one more third on top — the seventh
        tones[3].set_color(HIGHLIGHT)
        self.say("add")
        self.play(FadeIn(tones[3], shift=DOWN * 0.1), FadeIn(names[3]), run_time=0.4)
        add_pitches_sound(self, [STACK[3]], duration=0.9)
        self.wait(1.0)
        add_pitches_sound(self, list(STACK), duration=1.8)
        self.wait(2.0)
        self.settle()

        # {[3]} Checkpoint: hear the triad at rest, the seventh chord leaning
        self.say("compare")
        tones[3].set_opacity(0.2)
        names[3].set_opacity(0.2)
        add_pitches_sound(self, list(STACK[:3]), duration=1.6)
        self.wait(1.9)
        tones[3].set_opacity(1.0)
        names[3].set_opacity(1.0)
        add_pitches_sound(self, list(STACK), duration=2.0)
        self.wait(2.2)
        self.settle(extra=0.0)
        tones[0].set_color(RED)
        tones[3].set_color(RED)
        self.caption("rub", extra=0.3)
        self.clear_stage()

        # {[4]} Checkpoint: in four parts every voice takes one tone
        staff = ChordStaff([V7_COMPLETE], width=5.2, center=(-1.3, 0.5))
        heads = [staff.voice(0, v)[0] for v in ("bass", "tenor", "alto", "soprano")]
        texts = [self.t(k) for k in ("root", "fifth", "seventh", "third")]
        names = labels_right(heads, texts, staff.staves["treble"].get_right()[0] + 0.45,
                             colors=[INK, INK, HIGHLIGHT, INK])
        staff.voice(0, "alto").set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(staff.numerals([("V", "7")])), FadeIn(names), run_time=0.5)
        self.say("four")
        play_chords(self, staff, seconds=2.2, last=2.2)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class PreparingTheSeventh(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; ii - V7 - I, the seventh of V7
        self.title(tag=True)
        staff = ChordStaff([II_PREP, V7_PREP, I_RES], width=10.0)
        numerals = staff.numerals(["ii", ("V", "7"), "I"])
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        show(self, staff, numerals)
        self.say("here")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: one chord back — F is already there
        staff.voice(0, "alto").set_color(GREEN)
        held = staff.tie(0, "alto", color=GREEN)
        self.say("before")
        self.play(FadeIn(held), run_time=0.4)
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[3]} Checkpoint: the voice holds F; the harmony turns it into a seventh
        self.say("held")
        play_voice(self, staff, "alto", seconds=1.0)
        self.settle()

        # {[4]} Checkpoint: in ii the F is a consonance — that is preparation
        self.caption("consonant")
        self.clear_stage()

        # {[5]} Checkpoint: the wrong way — F jumps in unprepared
        staff = ChordStaff([I_BEFORE, V7_PREP, I_RES], width=10.0)
        numerals = staff.numerals(["I", ("V", "7"), "I"])
        staff.voice(0, "alto").set_color(RED)
        staff.voice(1, "alto").set_color(RED)
        verdict = staff.above(1, self.t("wrong-title"), color=RED)
        jump = staff.arrow(0, 1, "alto", color=RED)
        show(self, staff, numerals)
        self.say("wrong", color=RED)
        self.play(FadeIn(verdict), FadeIn(jump), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0, color=RED)
        self.settle()

        # {[6]} Checkpoint: remember
        self.remember()


class ResolvingTheSeventh(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V7 to I — the seventh falls to E
        self.title(tag=True)
        staff = ChordStaff([II_PREP, V7_PREP, I_RES], width=10.0)
        numerals = staff.numerals(["ii", ("V", "7"), "I"])
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        staff.voice(2, "alto").set_color(GREEN)
        fall = staff.arrow(1, 2, "alto", color=GREEN)
        show(self, staff, numerals)
        self.say("falls")
        self.play(FadeIn(fall), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: the root leaps a fourth up, G to C
        leap = staff.arrow(1, 2, "bass", color=BLUE)
        staff.voice(1, "bass").set_color(BLUE)
        staff.voice(2, "bass").set_color(BLUE)
        self.say("root")
        self.play(FadeIn(leap), run_time=0.4)
        play_voice(self, staff, "bass", order=[1, 2], seconds=1.1)
        play_chords(self, staff, order=[1, 2], seconds=CHORD_SECONDS, last=1.8)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: wrong — F rises to G
        staff = ChordStaff([II_PREP, V7_PREP, I_RISEN], width=10.0)
        numerals = staff.numerals(["ii", ("V", "7"), "I"])
        staff.voice(1, "alto").set_color(RED)
        staff.voice(2, "alto").set_color(RED)
        verdict = staff.above(2, self.t("rises-title"), color=RED)
        rise = staff.arrow(1, 2, "alto", color=RED)
        show(self, staff, numerals)
        self.say("rises", color=RED)
        self.play(FadeIn(verdict), FadeIn(rise), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0, color=RED)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: wrong — the doubled seventh falls in octaves
        staff = ChordStaff([II_DOUBLED, V7_DOUBLED, I_DOUBLED], width=10.0)
        numerals = staff.numerals(["ii", ("V", "7"), "I"])
        for i in (1, 2):
            staff.voice(i, "tenor").set_color(RED)
            staff.voice(i, "soprano").set_color(RED)
        octaves = VGroup(*(interval(staff, i, "tenor", "soprano", self.t("octave"), color=RED) for i in (1, 2)))
        verdict = staff.above(1, self.t("double-title"), color=RED)
        show(self, staff, numerals)
        self.say("double", color=RED)
        self.play(FadeIn(verdict), FadeIn(octaves), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0, color=RED)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class SeventhInversions(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; root position, figure 7
        self.title(tag=True)
        staff = ChordStaff([V7_COMPLETE, V65, V43, V2])
        numerals = staff.numerals([("V", "7"), ("V", "6 5"), ("V", "4 3"), ("V", "2")])
        for i in range(4):
            staff.voice(i, "bass").set_color(BLUE)
            for v in ("tenor", "alto", "soprano", "bass"):
                if staff.chords[i][("bass", "tenor", "alto", "soprano").index(v)].startswith("F"):
                    staff.voice(i, v).set_color(HIGHLIGHT)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(numerals[0]), run_time=0.5)
        self.say("root")
        play_chords(self, staff, order=[0], last=2.0)
        self.settle()

        # {[2]} Checkpoint: B, D, then F in the bass — three inversions
        self.say("others")
        for i in (1, 2, 3):
            self.play(FadeIn(staff.chord(i)), FadeIn(numerals[i]), run_time=0.4)
            play_chords(self, staff, order=[i], last=1.6)
        self.settle()

        # {[3]} Checkpoint: the figures count up from the bass — 6 5
        self.caption("figures")
        marks = VGroup(
            interval(staff, 1, "bass", "alto", self.t("fifth"), color=GREEN),
            interval(staff, 1, "bass", "soprano", self.t("sixth"), color=GREEN, side=-1),
        )
        numerals[1].set_color(GREEN)
        self.say("six-five")
        self.play(FadeIn(marks), run_time=0.4)
        play_chords(self, staff, order=[1], last=2.0, color=GREEN)
        self.settle()

        # {[4]} Checkpoint: F is the seventh in every position
        self.play(FadeOut(marks), run_time=0.3)
        numerals[1].set_color(INK)
        self.say("duty")
        play_chords(self, staff, seconds=1.3, last=1.8)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class TheTwoChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the seventh lies in the bass
        self.title(tag=True)
        staff = ChordStaff([IV_BASS_F, V2, I6], width=10.0)
        numerals = staff.numerals(["IV", ("V", "2"), ("I", "6")])
        staff.voice(1, "bass").set_color(HIGHLIGHT)
        show(self, staff, numerals)
        self.say("bass")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: prepared in the bass by IV
        staff.voice(0, "bass").set_color(GREEN)
        held = staff.tie(0, "bass", color=GREEN)
        self.say("prepared")
        self.play(FadeIn(held), run_time=0.4)
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[3]} Checkpoint: the bass falls one step, F to E
        fall = staff.arrow(1, 2, "bass", color=BLUE)
        staff.voice(2, "bass").set_color(BLUE)
        self.say("falls")
        self.play(FadeIn(fall), run_time=0.4)
        play_voice(self, staff, "bass", order=[1, 2], seconds=1.1)
        self.settle()

        # {[4]} Checkpoint: a 6 chord follows — V2 to I6
        numerals[2].set_color(BLUE)
        self.say("six")
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=2.2)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class ChainOfSevenths(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; roots rising by fourths
        self.title(tag=True)
        staff = ChordStaff([I_CHAIN, VI7, II7, V7_CHAIN, I_CHAIN_END])
        numerals = staff.numerals(["I", ("vi", "7"), ("ii", "7"), ("V", "7"), "I"])
        show(self, staff, numerals)
        self.say("chain")
        play_chords(self, staff, seconds=1.2, last=2.0)
        self.settle()

        # {[2]} Checkpoint: G falls to F; C is held and becomes the next seventh
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        staff.voice(1, "soprano").set_color(GREEN)
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        marks = VGroup(staff.arrow(1, 2, "alto", color=BLUE), staff.tie(1, "soprano", color=GREEN))
        self.say("first")
        self.play(FadeIn(marks), run_time=0.4)
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=1.8)
        self.settle()

        # {[3]} Checkpoint: C falls to B; F is held and becomes the seventh of V7
        staff.voice(2, "alto").set_color(GREEN)
        staff.voice(3, "alto").set_color(HIGHLIGHT)
        more = VGroup(staff.arrow(2, 3, "soprano", color=BLUE), staff.tie(2, "alto", color=GREEN))
        self.say("second")
        self.play(FadeIn(more), run_time=0.4)
        play_chords(self, staff, order=[2, 3], seconds=1.5, last=1.8)
        self.settle()

        # {[4]} Checkpoint: F falls to E — home
        last = staff.arrow(3, 4, "alto", color=BLUE)
        self.say("third")
        self.play(FadeIn(last), run_time=0.4)
        play_chords(self, staff, order=[3, 4], seconds=1.5, last=2.0)
        self.settle()

        # {[5]} Checkpoint: ii7 is incomplete — no fifth, root doubled
        staff.voice(2, "bass").set_color(BLUE)
        staff.voice(2, "tenor").set_color(BLUE)
        self.say("missing")
        play_chords(self, staff, order=[2], last=2.0, color=BLUE)
        self.settle()
        play_chords(self, staff, seconds=1.2, last=2.0)

        # {[6]} Checkpoint: remember
        self.remember()
