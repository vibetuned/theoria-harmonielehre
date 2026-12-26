"""Module 15 lessons (Harmonielehre ch. XV, "Modulation in den II., V. und
VI. Quintenzirkel ... durch Zerlegung des Weges und durch Zwischentonarten"):
the far journeys built from simple ones — the second circle as 1 + 1, the
fifth as 4 + 1, the sixth as 3 + 3 (where up and down meet), and beyond
the sixth, the shorter road the other way.

One idea per video; every word on screen comes from content/<lang>/. Every
leg of a journey is analysed in both its keys (ChordStaff.analysis, pivot
boxed); CHORD_EXAMPLES checks each key's segment in its own key under
Schoenberg's rules (theoria.rules.schoenberg).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/15-modulation-3/scenes.py TheSecondCircle -w -l
"""

import numpy as np
from manimlib import PI, UP, ArcBetweenPoints, FadeIn, VGroup

from theoria.notation.chords import ChordStaff, play_chords
from theoria.notation.lesson import LessonScene, big, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_C = ("C3", "E4", "G4", "C5")
# the second circle: C - G (station) - D
VI_C = ("A2", "E4", "A4", "C5")
V7_G = ("D3", "F#4", "A4", "C5")  # its seventh C held from vi
I_G = ("G2", "D4", "G4", "B4")
V7_D = ("A2", "C#4", "G4", "A4")  # its seventh G held from G's tonic
I_D = ("D3", "D4", "F#4", "A4")
# five circles: C - E (station, the four-circle road) - B
III_C = ("E3", "E4", "G4", "B4")
V_B_MAJOR = ("B2", "D#4", "F#4", "B4")
I_E = ("E3", "E4", "G#4", "B4")
V7_B = ("F#3", "E4", "F#4", "A#4")
I_B = ("B2", "D#4", "F#4", "B4")
# six circles down, 3 + 3: C - E flat - G flat (the tonic turns dominant twice)
C7 = ("C3", "E4", "B-4", "C5")
F_MINOR = ("F2", "F4", "A-4", "C5")
B_FLAT_7 = ("B-2", "D4", "A-4", "B-4")
E_FLAT = ("E-3", "E-4", "G4", "B-4")
E_FLAT_7 = ("E-3", "E-4", "G4", "D-5")
A_FLAT_MINOR = ("A-2", "E-4", "A-4", "C-5")
D_FLAT_7 = ("D-3", "D-4", "F4", "C-5")
G_FLAT = ("G-3", "D-4", "G-4", "B-4")
F_SHARP = ("F#3", "C#4", "F#4", "A#4")  # the same keys as G_FLAT
# beyond the sixth: C sharp major = D flat major
C_SHARP = ("C#3", "G#3", "E#4", "C#5")
D_FLAT = ("D-3", "A-3", "F4", "D-5")

CHORD_EXAMPLES = {
    "second-in-c": {"key": "C", "chords": [("I", I_C), ("vi", VI_C)]},
    "second-in-g": {"key": "G", "chords": [("ii", VI_C), ("V7", V7_G), ("I", I_G)]},
    "second-in-d": {"key": "D", "chords": [("IV", I_G), ("V7", V7_D), ("I", I_D)]},
    "fifth-in-c": {"key": "C", "chords": [("I", I_C), ("iii", III_C)]},
    "fifth-in-e": {"key": "E", "chords": [("i", III_C), ("V", V_B_MAJOR), ("I", I_E)]},
    "fifth-in-b": {"key": "B", "chords": [("IV", I_E), ("V7", V7_B), ("I", I_B)]},
    "sixth-in-c": {"key": "C", "chords": [("I", I_C), ("V7/iv", C7), ("iv", F_MINOR)]},
    "sixth-in-e-flat": {"key": "E-", "chords": [("ii", F_MINOR), ("V7", B_FLAT_7), ("I", E_FLAT)]},
    "sixth-on-from-e-flat": {"key": "E-", "chords": [("I", E_FLAT), ("V7/iv", E_FLAT_7), ("iv", A_FLAT_MINOR)]},
    "sixth-in-g-flat": {"key": "G-", "chords": [("ii", A_FLAT_MINOR), ("V7", D_FLAT_7), ("I", G_FLAT)]},
    "f-sharp-major": {"key": "F#", "connect": False, "chords": [("I", F_SHARP)]},
    "g-flat-major": {"key": "G-", "connect": False, "chords": [("I", G_FLAT)]},
    "c-sharp-major": {"key": "C#", "connect": False, "chords": [("I", C_SHARP)]},
    "d-flat-major": {"key": "D-", "connect": False, "chords": [("I", D_FLAT)]},
}

CHORD_SECONDS = 1.2
ROW_GAP = 0.55


def system(chords, key="C", rows: int = 2) -> ChordStaff:
    """A grand staff leaving room for `rows` analysis rows under it."""
    staff = ChordStaff(chords, key=key, staff_space=0.28, bounds=None)
    return staff.fit(3.15, -2.5, numeral_room=0.75 + ROW_GAP * (rows - 1))


def key_numerals(staff: ChordStaff, pairs, color=INK, key_color=BLUE) -> VGroup:
    """One row of numerals, a key label left of each group's first numeral."""
    group = VGroup()
    for key_label, start, labels in pairs:
        mobs = [staff.numeral(start + k, text, size=40, color=color) for k, text in enumerate(labels)]
        key = words(key_label, 36, key_color, weight="BOLD")
        key.move_to(np.array([mobs[0].get_left()[0] - 0.2 - key.get_width() / 2, mobs[0].get_center()[1], 0.0]))
        group.add(VGroup(key, *mobs))
    return group


def fifths_ladder(names, y: float = 0.7, gap: float = 2.0, color=BLUE, size: float = 60):
    """Keys one step apart on the circle of fifths: names, and an arc with
    its step number between neighbours. Returns (keys, arcs, numbers)."""
    n = len(names)
    xs = [(k - (n - 1) / 2) * gap for k in range(n)]
    keys = VGroup(*(big(name, color=INK, size=size).move_to(np.array([x, y, 0.0])) for name, x in zip(names, xs)))
    arcs, numbers = VGroup(), VGroup()
    for k in range(n - 1):
        arc = ArcBetweenPoints(np.array([xs[k] + 0.35, y + 0.5, 0.0]), np.array([xs[k + 1] - 0.35, y + 0.5, 0.0]),
                               angle=-PI / 2.2).set_stroke(color, width=5)
        arcs.add(arc)
        numbers.add(words(str(k + 1), 36, color, weight="BOLD").next_to(arc, UP, buff=0.1))
    return keys, arcs, numbers


class _Journey(LessonScene):
    def ladder(self, names, key, y=0.7, gap=2.0, color=BLUE, clear=True):
        keys, arcs, numbers = fifths_ladder(names, y=y, gap=gap, color=color)
        self.play(FadeIn(keys[0]), run_time=0.3)
        self.say(key)
        for k in range(len(names) - 1):
            self.play(FadeIn(arcs[k]), FadeIn(numbers[k]), FadeIn(keys[k + 1]), run_time=0.35)
            self.wait(0.35)
        self.settle(extra=0.5)
        if clear:
            self.clear_stage()
        return VGroup(keys, arcs, numbers)

    def leg(self, chords, rows, pivot, key_name, caption, color=HIGHLIGHT):
        """One leg of a journey: the system, both keys' numerals, the pivot
        boxed, the chords played under a caption."""
        staff = system(chords, key=key_name)
        analysis = staff.analysis(rows)
        box = staff.pivot_box(pivot, analysis)
        self.play(FadeIn(staff), FadeIn(analysis), FadeIn(box), run_time=0.5)
        self.say(caption)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8, color=color)
        self.settle()
        return staff, analysis, box


# ---------------------------------------------------------------------------


class TheSecondCircle(_Journey):
    def construct(self):
        # {[1]} Checkpoint: title; C to D — two steps, few shared chords
        self.title(tag=True)
        ladder = self.ladder(["C", "G", "D"], "near", gap=2.6, clear=False)

        # {[2]} Checkpoint: divide the road — C to G, then G to D
        ladder[1][0].set_stroke(HIGHLIGHT)
        ladder[1][1].set_stroke(GREEN)
        ladder[0][1].set_color(HIGHLIGHT)
        self.caption("divide", extra=0.3)
        self.clear_stage()

        # {[3]} Checkpoint: first leg — vi of C is ii of G, G touched
        staff, rows, box = self.leg([I_C, VI_C, V7_G, I_G],
                                    [("C:", ["I", "vi", None, None]), ("G:", [None, "ii", "V7", "I"])], 1, "C", "leg1")

        # {[4]} Checkpoint: a station, not a home
        staff.light(3, BLUE)
        rows[1][2].set_color(HIGHLIGHT)
        self.caption("station", extra=0.3)
        self.clear_stage()

        # {[5]} Checkpoint: second leg — G's tonic is IV of D
        staff, rows, box = self.leg([I_G, V7_D, I_D],
                                    [("G:", ["I", None, None]), ("D:", ["IV", "V7", "I"])], 0, "C", "leg2", color=GREEN)
        for i in range(3):
            rows[1][i].set_color(GREEN)
        self.caption("home", extra=0.3)

        # {[6]} Checkpoint: remember
        self.remember()


class FiveCircles(_Journey):
    def construct(self):
        # {[1]} Checkpoint: title; five steps, built as four plus one
        self.title(tag=True)
        self.ladder(["C", "G", "D", "A", "E", "B"], "far", gap=2.0)

        # {[2]} Checkpoint: four circles first — into E
        staff, rows, box = self.leg([I_C, III_C, V_B_MAJOR, I_E],
                                    [("C:", ["I", "iii", None, None]), ("E:", [None, "i", "V", "I"])], 1, "C", "leg1")

        # {[3]} Checkpoint: E is a station
        staff.light(3, BLUE)
        self.caption("station", extra=0.3)
        self.clear_stage()

        # {[4]} Checkpoint: one step more — E is IV of B
        staff, rows, box = self.leg([I_E, V7_B, I_B],
                                    [("E:", ["I", None, None]), ("B:", ["IV", "V7", "I"])], 0, "C", "leg2", color=GREEN)

        # {[5]} Checkpoint: remember
        self.remember()


class TheMeetingPoint(_Journey):
    def construct(self):
        # {[1]} Checkpoint: title; six steps up, six steps down
        self.title(tag=True)
        up = self.ladder(["C", "G", "D", "A", "E", "B", "F♯"], "up", y=1.6, gap=1.9, clear=False)
        down = self.ladder(["C", "F", "B♭", "E♭", "A♭", "D♭", "G♭"], "down", y=-0.9, gap=1.9, color=HIGHLIGHT,
                           clear=False)
        up[0][-1].set_color(GREEN)
        down[0][-1].set_color(GREEN)
        self.wait(0.6)
        self.clear_stage()

        # {[2]} Checkpoint: F sharp major is G flat major
        pair = ChordStaff([F_SHARP, G_FLAT], width=9.5)
        names = key_numerals(pair, [("F♯:", 0, ["I"]), ("G♭:", 1, ["I"])])
        self.play(FadeIn(pair), FadeIn(names), run_time=0.5)
        self.say("same")
        play_chords(self, pair, seconds=1.6, last=2.0, color=GREEN)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: first leg — C to E flat
        self.leg([I_C, C7, F_MINOR, B_FLAT_7, E_FLAT],
                 [("C:", ["I", "V7/iv", "iv", None, None]), ("E♭:", [None, None, "ii", "V7", "I"])], 2, "C", "first")
        self.clear_stage()

        # {[4]} Checkpoint: second leg — E flat to G flat, the same road
        self.leg([E_FLAT, E_FLAT_7, A_FLAT_MINOR, D_FLAT_7, G_FLAT],
                 [("E♭:", ["I", "V7/iv", "iv", None, None]), ("G♭:", [None, None, "ii", "V7", "I"])], 2, "C", "second",
                 color=GREEN)

        # {[5]} Checkpoint: remember
        self.remember()


class BeyondTheSixth(_Journey):
    def construct(self):
        # {[1]} Checkpoint: title; seven steps up — C sharp major
        self.title(tag=True)
        self.ladder(["C", "G", "D", "A", "E", "B", "F♯", "C♯"], "seven", y=1.6, gap=1.65, clear=False)

        # {[2]} Checkpoint: five steps down — D flat major
        self.ladder(["C", "F", "B♭", "E♭", "A♭", "D♭"], "five", y=-0.9, gap=1.65, color=HIGHLIGHT)

        # {[3]} Checkpoint: the same sound
        sharp = ChordStaff([C_SHARP], key="C#", width=5.9, center=(-3.5, 0.5))
        flat = ChordStaff([D_FLAT], key="D-", width=5.9, center=(3.6, 0.5))
        labels = VGroup(key_numerals(sharp, [("C♯:", 0, ["I"])]), key_numerals(flat, [("D♭:", 0, ["I"])]))
        self.play(FadeIn(sharp), FadeIn(flat), FadeIn(labels), run_time=0.5)
        self.say("same")
        play_chords(self, sharp, last=1.8, color=BLUE)
        play_chords(self, flat, last=2.0, color=HIGHLIGHT)
        self.settle()

        # {[4]} Checkpoint: beyond six, count the other way
        self.caption("rule", extra=0.5)

        # {[5]} Checkpoint: remember
        self.remember()
