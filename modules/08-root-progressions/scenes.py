"""Module 08 lessons (Harmonielehre ch. VI pp. 137-139 and ch. VII pp. 140-153):
judging a progression by its roots — strong, weak and superstrong steps,
labelled on screen — the connection without a common tone (contrary
motion), and designing a phrase of your own.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.
All chords sit on the grand staff (ChordStaff) — no low ledger notes on a
lone treble staff.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/08-root-progressions/scenes.py StrongProgressions -w -l
"""

import numpy as np
from manimlib import FadeIn, FadeOut, VGroup

from theoria.notation.chords import ChordStaff, play_chords
from theoria.notation.lesson import LessonScene, bracket, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, MUTED, ORANGE, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_C = ("C3", "E4", "G4", "C5")
IV_C = ("F3", "F4", "A4", "C5")  # C held: root of I, fifth of IV
VI_C = ("A2", "E4", "A4", "C5")  # C held: root of I, third of vi
V_C = ("G2", "D4", "G4", "B4")  # G held: fifth of I, root of V
III_C = ("E3", "E4", "G4", "B4")  # E held: third of I, root of iii
VI_AFTER_III = ("A3", "E4", "A4", "C5")
VI_AFTER_V = ("A2", "C4", "E4", "A4")  # V to vi: nothing shared
V_PARALLEL = ("G3", "G4", "B4", "D5")  # every voice up with the bass
V_CONTRARY = ("G3", "D4", "G4", "B4")  # upper voices against the bass
# the designed phrase: I - V - vi - IV - V - I
DESIGN = (("C3", "E4", "G4", "C5"), ("G2", "D4", "G4", "B4"), ("A2", "C4", "E4", "A4"),
          ("F2", "C4", "F4", "A4"), ("G2", "B3", "D4", "G4"), ("C3", "C4", "E4", "G4"))
DESIGN_NUMERALS = ("I", "V", "vi", "IV", "V", "I")

CHORD_EXAMPLES = {
    "fourth-up": {"key": "C", "chords": [("I", I_C), ("IV", IV_C)]},
    "third-down": {"key": "C", "chords": [("I", I_C), ("vi", VI_C)]},
    "fifth-up": {"key": "C", "chords": [("I", I_C), ("V", V_C)]},
    "third-up": {"key": "C", "chords": [("I", I_C), ("iii", III_C)]},
    "weak-then-strong": {"key": "C", "chords": [("I", I_C), ("iii", III_C), ("vi", VI_AFTER_III)]},
    "v-vi": {"key": "C", "chords": [("V", V_C), ("vi", VI_AFTER_V)]},
    "iv-v": {"key": "C", "chords": [("IV", IV_C), ("V", V_CONTRARY)]},
    "parallel": {"key": "C", "chords": [("IV", IV_C), ("V", V_PARALLEL)],
                 "expect": {"SCH-PAR-8", "SCH-PAR-5", "SCH-CONTRARY"}},
    "design": {"key": "C", "chords": list(zip(DESIGN_NUMERALS, DESIGN))},
}

PAIR = {"width": 9.5}
TAGGED_TOP = 2.45  # system top leaving room above it for a verdict tag
CHORD_SECONDS = 1.4
COLOR_OF = {"strong": GREEN, "weak": ORANGE, "superstrong": HIGHLIGHT}


# --- local helpers ----------------------------------------------------------


def system(chords, top: float = TAGGED_TOP, bottom: float = -2.45, room: float = 0.85, **kwargs) -> ChordStaff:
    """A ChordStaff between `top` and `bottom` whose staff space is chosen so
    the system fits WITHOUT the kit's fit() shrinking it — fit() scales the
    notes but keeps the numeral offset, so shrunk numerals hang into the
    caption band."""
    ss = kwargs.pop("staff_space", 0.3)
    trial = ChordStaff(chords, staff_space=ss, bounds=None, **kwargs)
    span = trial.notes_top() - trial.notes_bottom()
    if span + room > top - bottom:
        ss *= (top - bottom - room) / span * 0.98
    return ChordStaff(chords, staff_space=ss, bounds=(top, bottom), **kwargs)


def tag_between(staff: ChordStaff, i: int, j: int, text: str, color, level: int = 0, size: float = 36,
                gap: float = 0.5):
    """A big bold verdict ('strong', 'weak', 'superstrong') above the system,
    centred between chords i and j; `level` 1 stacks it one row higher (so
    neighbouring tags never collide)."""
    mob = words(text, size, color, weight="BOLD")
    y = staff.notes_top() + 0.4 + level * gap
    return mob.move_to(np.array([(staff.x(i) + staff.x(j)) / 2, y, 0.0]))


def tone_name(staff: ChordStaff, i: int, text: str, color=HIGHLIGHT):
    """A chord-tone name ('root', '5th') above the system at chord i."""
    return staff.above(i, text, size=32, color=color)


def interval(staff: ChordStaff, i: int, low, high, text: str, color=RED, side: float = 1.0) -> VGroup:
    """ChordStaff.interval with its label moved into the gap between the
    staves wherever the bracket reaches it (the kit centres it on the
    bracket, which can put the words on a staff line)."""
    mark = staff.interval(i, low, high, text, color=color, side=side)
    line = mark[0]
    top = min(line.get_top()[1], staff.staves["treble"].get_bottom()[1])
    bottom = max(line.get_bottom()[1], staff.staves["bass"].get_top()[1])
    if top - bottom > 0.3:
        mark[-1].set_y((top + bottom) / 2)
    return mark


def show(scene, staff: ChordStaff, numerals: VGroup, run_time: float = 0.5):
    scene.play(FadeIn(staff), FadeIn(numerals), run_time=run_time)


# ---------------------------------------------------------------------------


class StrongProgressions(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I to IV — the root rises a fourth
        self.title(tag=True)
        staff = system([I_C, IV_C], **PAIR)
        numerals = staff.numerals(["I", "IV"])
        root_move = staff.arrow(0, 1, "bass", color=BLUE)
        show(self, staff, numerals)
        self.say("judge")
        self.play(FadeIn(root_move), run_time=0.4)
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle()

        # {[2]} Checkpoint: C, the old root, becomes the fifth of IV
        for i in (0, 1):
            staff.voice(i, "soprano").set_color(HIGHLIGHT)
        names = VGroup(tone_name(staff, 0, self.t("root")), tone_name(staff, 1, self.t("fifth")))
        self.say("conquer")
        self.play(FadeIn(names), run_time=0.4)
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle()

        # {[3]} Checkpoint: Schoenberg's name — strong
        verdict = tag_between(staff, 0, 1, self.t("strong"), GREEN)
        self.play(FadeOut(names), FadeIn(verdict, scale=1.2), run_time=0.5)
        self.caption("name")
        self.clear_stage()

        # {[4]} Checkpoint: I to vi — the root falls a third
        staff = system([I_C, VI_C], **PAIR)
        numerals = staff.numerals(["I", "vi"])
        for i in (0, 1):
            staff.voice(i, "soprano").set_color(HIGHLIGHT)
        names = VGroup(tone_name(staff, 0, self.t("root")), tone_name(staff, 1, self.t("third")))
        root_move = staff.arrow(0, 1, "bass", color=BLUE)
        show(self, staff, numerals)
        self.say("third-down")
        self.play(FadeIn(names), FadeIn(root_move), run_time=0.4)
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle()

        # {[5]} Checkpoint: strong as well
        verdict = tag_between(staff, 0, 1, self.t("strong"), GREEN)
        self.play(FadeOut(names), FadeIn(verdict, scale=1.2), run_time=0.5)
        self.caption("also")

        # {[6]} Checkpoint: remember
        self.remember()


class WeakProgressions(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I to V — the fifth becomes the root
        self.title(tag=True)
        staff = system([I_C, V_C], **PAIR)
        numerals = staff.numerals(["I", "V"])
        for i in (0, 1):
            staff.voice(i, "alto").set_color(HIGHLIGHT)
        names = VGroup(tone_name(staff, 0, self.t("fifth")), tone_name(staff, 1, self.t("root")))
        show(self, staff, numerals)
        self.say("fifth-up")
        self.play(FadeIn(names), run_time=0.4)
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle()

        # {[2]} Checkpoint: the new chord was inside the old — weak
        verdict = tag_between(staff, 0, 1, self.t("weak"), ORANGE)
        self.play(FadeOut(names), FadeIn(verdict, scale=1.2), run_time=0.5)
        self.caption("inside")
        self.clear_stage()

        # {[3]} Checkpoint: I to iii — only one new tone
        staff = system([I_C, III_C], **PAIR)
        numerals = staff.numerals(["I", "iii"])
        for i in (0, 1):
            staff.voice(i, "tenor").set_color(HIGHLIGHT)
        staff.voice(1, "soprano").set_color(BLUE)
        names = VGroup(tone_name(staff, 0, self.t("third")), tone_name(staff, 1, self.t("root")))
        show(self, staff, numerals)
        self.say("third-up")
        self.play(FadeIn(names), run_time=0.4)
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle()
        verdict = tag_between(staff, 0, 1, self.t("weak"), ORANGE)
        self.play(FadeOut(names), FadeIn(verdict, scale=1.2), run_time=0.5)
        self.wait(1.2)
        self.clear_stage()

        # {[4]} Checkpoint: a weak step answered by a strong one — I, iii, vi
        staff = system([I_C, III_C, VI_AFTER_III], width=10.5)
        numerals = staff.numerals(["I", "iii", "vi"])
        tags = VGroup(tag_between(staff, 0, 1, self.t("weak"), ORANGE),
                      tag_between(staff, 1, 2, self.t("strong"), GREEN))
        total = bracket(staff.x(0), staff.x(2), staff.notes_top() + 0.2, self.t("strong"), color=GREEN,
                        below=False, size=36)
        show(self, staff, numerals)
        self.play(FadeIn(tags), run_time=0.4)
        self.say("answer")
        play_chords(self, staff, seconds=1.4, last=1.8)
        self.play(FadeOut(tags), FadeIn(total), run_time=0.5)
        play_chords(self, staff, order=[0, 2], seconds=1.6, last=2.0, color=GREEN)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class SuperstrongProgressions(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V to vi — nothing shared
        self.title(tag=True)
        staff = system([V_C, VI_AFTER_V], **PAIR)
        numerals = staff.numerals(["V", "vi"])
        staff.light(1, BLUE)
        show(self, staff, numerals)
        self.say("step")
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle()

        # {[2]} Checkpoint: the old theory's hidden chord — V, (iii), vi
        ghost = words("(iii)", 40, MUTED, weight="BOLD")
        ghost.move_to(np.array([(staff.x(0) + staff.x(1)) / 2, numerals[0].get_center()[1], 0.0]))
        self.say("hidden")
        self.play(FadeIn(ghost), run_time=0.4)
        self.settle(extra=0.8)

        # {[3]} Checkpoint: Schoenberg's name — superstrong
        verdict = tag_between(staff, 0, 1, self.t("superstrong"), HIGHLIGHT)
        self.say("name")
        self.play(FadeIn(verdict, scale=1.2), run_time=0.5)
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: keep it for special places — IV to V
        staff = system([IV_C, V_CONTRARY], **PAIR)
        numerals = staff.numerals(["IV", "V"])
        verdict = tag_between(staff, 0, 1, self.t("superstrong"), HIGHLIGHT)
        show(self, staff, numerals)
        self.play(FadeIn(verdict), run_time=0.4)
        self.say("places")
        play_chords(self, staff, seconds=1.6, last=2.2)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class NoCommonTone(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; IV to V — nothing to hold
        self.title(tag=True)
        staff = system([IV_C, V_PARALLEL], top=2.9, width=10.0, spacing_ss=10.0)
        numerals = staff.numerals(["IV", "V"])
        show(self, staff, numerals)
        self.say("nothing")
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle()

        # {[2]} Checkpoint: wrong — every voice up with the bass
        marks = VGroup()
        for i in (0, 1):
            for v in ("bass", "tenor", "soprano"):
                staff.voice(i, v).set_color(RED)
            marks.add(interval(staff, i, "bass", "tenor", self.t("octave"), side=-1),
                      interval(staff, i, "tenor", "soprano", self.t("fifth")))
        verdict = staff.above(1, self.t("wrong-title"), color=RED)
        self.say("wrong", color=RED)
        self.play(FadeIn(marks), FadeIn(verdict), run_time=0.5)
        play_chords(self, staff, seconds=1.6, last=2.0, color=RED)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: right — the upper voices move against the bass
        staff = system([IV_C, V_CONTRARY], top=2.9, width=10.0, spacing_ss=10.0)
        numerals = staff.numerals(["IV", "V"])
        arrows = VGroup(*(staff.arrow(0, 1, v, color=GREEN) for v in ("tenor", "alto", "soprano")))
        arrows.add(staff.arrow(0, 1, "bass", color=BLUE))
        show(self, staff, numerals)
        self.say("right")
        self.play(FadeIn(arrows), run_time=0.4)
        play_chords(self, staff, seconds=1.6, last=2.2)
        self.settle()

        # {[4]} Checkpoint: remember
        self.remember()


class DesignYourPlan(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; begin on I
        self.title(tag=True)
        staff = system(list(DESIGN), top=2.35)
        numerals = staff.numerals(list(DESIGN_NUMERALS), size=44)
        self.play(FadeIn(staff.frame), FadeIn(numerals[0]), run_time=0.5)
        self.caption("start")

        # {[2]} Checkpoint: each new root, judged as it comes
        steps = (("to-v", "weak", 0), ("to-vi", "superstrong", 1), ("to-iv", "strong", 0))
        tags = VGroup()
        for k, (key, kind, level) in enumerate(steps, start=1):
            tag = tag_between(staff, k - 1, k, self.t(kind), COLOR_OF[kind], level=level, size=32, gap=0.42)
            tags.add(tag)
            self.play(FadeIn(numerals[k]), FadeIn(tag, scale=1.2), run_time=0.4)
            self.caption(key)
        close = VGroup(tag_between(staff, 3, 4, self.t("superstrong"), HIGHLIGHT, level=1, size=32, gap=0.42),
                       tag_between(staff, 4, 5, self.t("strong"), GREEN, size=32, gap=0.42))
        tags.add(*close)
        self.play(FadeIn(numerals[4]), FadeIn(numerals[5]), FadeIn(close, scale=1.2), run_time=0.5)
        self.caption("close")

        # {[3]} Checkpoint: the plan, judged as a whole
        self.caption("judge")

        # {[4]} Checkpoint: written out in four parts
        self.say("write")
        for i in range(len(DESIGN)):
            self.play(FadeIn(staff.chord(i)), run_time=0.3)
            play_chords(self, staff, order=[i], last=0.9)
        play_chords(self, staff, seconds=1.2, last=2.2)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()
