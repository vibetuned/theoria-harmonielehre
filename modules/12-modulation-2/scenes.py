"""Module 12 lessons (Harmonielehre ch. XII, "Fortsetzung der Modulationen"):
modulation to the third and fourth circles. Upward through the parallel
minor's dominant (and dwelling on it); downward by treating the tonic as
a dominant; and the diminished seventh as a stand-in for the dominant.

One idea per video; every word on screen comes from content/<lang>/. Every
modulation is analysed in BOTH keys (ChordStaff.analysis, pivot boxed).
CHORD_EXAMPLES checks each key's segment in its own key under Schoenberg's
rules (theoria.rules.schoenberg); the pivot appears in both segments under
both names.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/12-modulation-2/scenes.py ThreeCirclesUp -w -l
"""

import numpy as np
from manimlib import PI, UP, ArcBetweenPoints, FadeIn, FadeOut, VGroup

from theoria.notation.chords import ChordStaff, play_chords
from theoria.notation.lesson import LessonScene, big, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_C = ("C3", "E4", "G4", "C5")
# one dominant, two keys
V_E = ("E3", "B3", "E4", "G#4")
I_AMIN = ("A2", "C4", "E4", "A4")
I_AMAJ = ("A2", "C#4", "E4", "A4")
# three circles up: C - (vi = a: i) - E - A, then the cadence in A
VI_C = ("A2", "E4", "A4", "C5")
V_A = ("E2", "E4", "G#4", "B4")
I_A = ("A2", "E4", "A4", "C#5")
IV_A = ("D3", "D4", "A4", "F#5")
V_A_CAD = ("E3", "B3", "G#4", "E5")
I_A_CAD = ("A2", "C#4", "A4", "E5")
# dwelling on the dominant: V - V7/V - V over a held bass E (Ex. 144)
V_DWELL = ("E2", "B3", "E4", "G#4")
V7_OF_V_PEDAL = ("E2", "A3", "D#4", "F#4")
V_AGAIN = ("E2", "G#3", "E4", "B4")
I_OPEN = ("A2", "A3", "E4", "C#5")
# four circles up: C - (iii = e: i) - B - E, then the cadence in E
III_C = ("E3", "E4", "G4", "B4")
V_B = ("B2", "D#4", "F#4", "B4")
I_E = ("E3", "E4", "G#4", "B4")
IV_E = ("A3", "E4", "A4", "C#5")
V_E_CAD = ("B3", "D#4", "F#4", "B4")
# three circles down: C, C7 (the tonic as a dominant), F minor = ii of E flat, B flat 7, E flat
C7 = ("C3", "E4", "B-4", "C5")
F_MINOR = ("F2", "F4", "A-4", "C5")
B_FLAT_7 = ("B-2", "D4", "A-4", "B-4")
E_FLAT = ("E-3", "E-4", "G4", "B-4")
# the diminished seventh as the means: C - ii (= A: iv) - vii°7 of A - A
II_C = ("D3", "D4", "F4", "A4")
DIM7_OF_A = ("G#2", "D4", "F4", "B4")
I_A2 = ("A2", "C#4", "E4", "A4")
IV_A2 = ("D3", "D4", "F#4", "A4")
V_A2 = ("E3", "B3", "E4", "G#4")

CHORD_EXAMPLES = {
    "dominant-to-minor": {"key": "a", "chords": [("V", V_E), ("i", I_AMIN)]},
    "dominant-to-major": {"key": "A", "chords": [("V", V_E), ("I", I_AMAJ)]},
    "to-a-in-c": {"key": "C", "chords": [("I", I_C), ("vi", VI_C)]},
    "to-a-in-a": {"key": "A", "chords": [("i", VI_C), ("V", V_A), ("I", I_A)]},
    "cadence-a": {"key": "A", "chords": [("I", I_A), ("IV", IV_A), ("V", V_A_CAD), ("I", I_A_CAD)]},
    "dwelling": {"key": "A", "chords": [
        ("i", I_AMIN), ("V", V_DWELL), ("V7/V", V7_OF_V_PEDAL), ("V", V_AGAIN), ("I", I_OPEN)]},
    "to-e-in-c": {"key": "C", "chords": [("I", I_C), ("iii", III_C)]},
    "to-e-in-e": {"key": "E", "chords": [("i", III_C), ("V", V_B), ("I", I_E)]},
    "cadence-e": {"key": "E", "chords": [("I", I_E), ("IV", IV_E), ("V", V_E_CAD), ("I", I_E)]},
    "to-e-flat-in-c": {"key": "C", "chords": [("I", I_C), ("V7/iv", C7), ("iv", F_MINOR)]},
    "to-e-flat-in-e-flat": {"key": "E-", "chords": [("ii", F_MINOR), ("V7", B_FLAT_7), ("I", E_FLAT)]},
    "dim7-means-in-c": {"key": "C", "chords": [("I", I_C), ("ii", II_C)]},
    "dim7-means-in-a": {"key": "A", "chords": [("iv", II_C), ("vii°7", DIM7_OF_A), ("I", I_A2)]},
    "cadence-a-again": {"key": "A", "chords": [("I", I_A2), ("IV", IV_A2), ("V", V_A2), ("I", I_A2)]},
}

CHORD_SECONDS = 1.3
ROW_GAP = 0.55


def system(chords, key="C", rows: int = 2) -> ChordStaff:
    """A grand staff leaving room for `rows` analysis rows under it (a touch
    smaller with two rows, so the second row stays clear of the caption)."""
    if rows == 1:
        return ChordStaff(chords, key=key)
    staff = ChordStaff(chords, key=key, staff_space=0.28, bounds=None)
    return staff.fit(3.15, -2.5, numeral_room=0.75 + ROW_GAP * (rows - 1))


def key_numerals(staff: ChordStaff, pairs, color=INK, key_color=BLUE) -> VGroup:
    """One row of numerals, a key label ('a:') left of each group's first
    numeral: pairs = [(key label, first chord index, [numerals...]), ...]."""
    group = VGroup()
    for key_label, start, labels in pairs:
        mobs = [staff.numeral(start + k, text, size=40, color=color) for k, text in enumerate(labels)]
        key = words(key_label, 36, key_color, weight="BOLD")
        key.move_to(np.array([mobs[0].get_left()[0] - 0.2 - key.get_width() / 2, mobs[0].get_center()[1], 0.0]))
        group.add(VGroup(key, *mobs))
    return group


def fifths_ladder(names, added, y: float = 0.7, gap: float = 2.3):
    """Keys one step apart on the circle of fifths, left to right: the key
    names, an arc per step with its number, and under each new key the
    sharp or flat that step adds. Returns (keys, arcs, numbers, added)."""
    n = len(names)
    xs = [(k - (n - 1) / 2) * gap for k in range(n)]
    keys = VGroup(*(big(name, color=INK, size=64).move_to(np.array([x, y, 0.0])) for name, x in zip(names, xs)))
    arcs, numbers, signs = VGroup(), VGroup(), VGroup()
    for k in range(n - 1):
        arc = ArcBetweenPoints(np.array([xs[k] + 0.4, y + 0.55, 0.0]), np.array([xs[k + 1] - 0.4, y + 0.55, 0.0]),
                               angle=-PI / 2.2).set_stroke(BLUE, width=5)
        arcs.add(arc)
        numbers.add(words(str(k + 1), 40, BLUE, weight="BOLD").next_to(arc, UP, buff=0.12))
    for k, sign in enumerate(added):
        signs.add(words(sign, 36, HIGHLIGHT, weight="BOLD").move_to(np.array([xs[k + 1], y - 0.9, 0.0])))
    return keys, arcs, numbers, signs


class _Journey(LessonScene):
    """Shared beats: the circle-of-fifths count, then the journey."""

    def ladder(self, names, added, key="steps"):
        keys, arcs, numbers, signs = fifths_ladder(names, added)
        self.play(FadeIn(keys[0]), run_time=0.3)
        self.say(key)
        for k in range(len(names) - 1):
            self.play(FadeIn(arcs[k]), FadeIn(numbers[k]), FadeIn(keys[k + 1]), FadeIn(signs[k]), run_time=0.45)
            self.wait(0.55)
        self.settle(extra=0.6)
        self.clear_stage()


# ---------------------------------------------------------------------------


class OneDominantTwoKeys(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; E major resolves to A minor
        self.title(tag=True)
        staff = ChordStaff([V_E, I_AMIN, V_E, I_AMAJ], key="a")
        nums = key_numerals(staff, [("a:", 0, ["V", "i"]), ("A:", 2, ["V", "I"])])
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.play(FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(nums[0]), run_time=0.4)
        self.say("minor")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: the very same chord leads to A major
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(nums[1]), run_time=0.4)
        self.say("major")
        play_chords(self, staff, order=[2, 3], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[3]} Checkpoint: only one tone differs — C or C sharp
        staff.voice(1, "tenor").set_color(BLUE)
        staff.voice(3, "tenor").set_color(HIGHLIGHT)
        self.say("differ")
        play_chords(self, staff, order=[1, 3], seconds=1.6, last=2.0)
        self.settle()

        # {[4]} Checkpoint: a door from minor to major
        for i in (0, 2):
            staff.light(i, GREEN)
        self.caption("door", extra=0.5)

        # {[5]} Checkpoint: remember
        self.remember()


class ThreeCirclesUp(_Journey):
    def construct(self):
        # {[1]} Checkpoint: title; three steps around the circle of fifths
        self.title(tag=True)
        self.ladder(["C", "G", "D", "A"], ["F♯", "C♯", "G♯"])

        # {[2]} Checkpoint: the door — vi, the A minor chord
        staff = system([I_C, VI_C, V_A, I_A])
        rows = staff.analysis([("C:", ["I", "vi", None, None]), ("A:", [None, "i", "V", "I"])])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(rows[0]), run_time=0.5)
        staff.light(1, BLUE)
        self.say("door")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.6)
        self.settle()

        # {[3]} Checkpoint: the means — E major brings G sharp
        self.play(FadeIn(staff.chord(2)), run_time=0.4)
        staff.voice(2, "alto").set_color(HIGHLIGHT)
        self.say("means")
        play_chords(self, staff, order=[1, 2], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[4]} Checkpoint: arrival — A major, C sharp
        self.play(FadeIn(staff.chord(3)), run_time=0.4)
        staff.voice(3, "soprano").set_color(HIGHLIGHT)
        self.say("arrive")
        play_chords(self, staff, order=[2, 3], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[5]} Checkpoint: both keys' numerals, the pivot boxed
        box = staff.pivot_box(1, rows)
        self.play(FadeIn(rows[1]), FadeIn(box), run_time=0.5)
        self.say("pivot")
        play_chords(self, staff, seconds=1.1, last=1.8)
        self.settle()
        self.clear_stage()

        # {[6]} Checkpoint: the cadence in A — F sharp joins
        cadence = ChordStaff([I_A, IV_A, V_A_CAD, I_A_CAD], key="A")
        labels = cadence.numerals(["I", "IV", "V", "I"])
        cadence.voice(1, "soprano").set_color(HIGHLIGHT)
        self.play(FadeIn(cadence), FadeIn(labels), run_time=0.5)
        self.say("cadence")
        play_chords(self, cadence, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.5)

        # {[7]} Checkpoint: remember
        self.remember()


class DwellingOnTheDominant(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; E arrives from A minor
        self.title(tag=True)
        staff = ChordStaff([I_AMIN, V_DWELL, V7_OF_V_PEDAL, V_AGAIN, I_OPEN], key="a")
        labels = staff.numerals(["i", "V", "V7/V", "V", "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(labels[0]), FadeIn(labels[1]), run_time=0.5)
        self.say("origin")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: stay on E — the bass holds it
        ties = VGroup(staff.tie(1, "bass", color=HIGHLIGHT), staff.tie(2, "bass", color=HIGHLIGHT))
        for i in (1, 2, 3):
            staff.voice(i, "bass").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(labels[2]), FadeIn(labels[3]),
                  FadeIn(ties), run_time=0.5)
        self.say("stay")
        play_chords(self, staff, order=[1, 2, 3], seconds=1.2, last=1.8, color=BLUE)
        self.settle()
        self.caption("pedal")

        # {[3]} Checkpoint: the connecting chord belongs to both keys
        labels[2].set_color(BLUE)
        for v in ("tenor", "alto", "soprano"):
            staff.voice(2, v).set_color(BLUE)
        self.caption("middle", extra=0.3)

        # {[4]} Checkpoint: E again — the minor forgotten
        labels[3].set_color(GREEN)
        self.say("again")
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=1.8)
        self.settle()

        # {[5]} Checkpoint: E opens into A major
        self.play(FadeIn(staff.chord(4)), FadeIn(labels[4]), run_time=0.4)
        staff.voice(4, "soprano").set_color(GREEN)
        self.say("open")
        play_chords(self, staff, seconds=1.1, last=2.0)
        self.settle(extra=0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class FourCirclesUp(_Journey):
    def construct(self):
        # {[1]} Checkpoint: title; four steps
        self.title(tag=True)
        self.ladder(["C", "G", "D", "A", "E"], ["F♯", "C♯", "G♯", "D♯"])

        # {[2]} Checkpoint: the door — iii, the E minor chord
        staff = system([I_C, III_C, V_B, I_E])
        rows = staff.analysis([("C:", ["I", "iii", None, None]), ("E:", [None, "i", "V", "I"])])
        box = staff.pivot_box(1, rows)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(rows), FadeIn(box),
                  run_time=0.5)
        staff.light(1, BLUE)
        self.say("door")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.6)
        self.settle()

        # {[3]} Checkpoint: B major brings D sharp
        self.play(FadeIn(staff.chord(2)), run_time=0.4)
        staff.voice(2, "tenor").set_color(HIGHLIGHT)
        self.say("means")
        play_chords(self, staff, order=[1, 2], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[4]} Checkpoint: into E major
        self.play(FadeIn(staff.chord(3)), run_time=0.4)
        staff.voice(3, "alto").set_color(HIGHLIGHT)
        self.say("arrive")
        play_chords(self, staff, seconds=1.1, last=1.8)
        self.settle()
        self.clear_stage()

        # {[5]} Checkpoint: the cadence in E
        cadence = ChordStaff([I_E, IV_E, V_E_CAD, I_E], key="E")
        labels = cadence.numerals(["I", "IV", "V", "I"])
        self.play(FadeIn(cadence), FadeIn(labels), run_time=0.5)
        self.say("cadence")
        play_chords(self, cadence, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.5)

        # {[6]} Checkpoint: remember
        self.remember()


class TonicTurnedDominant(_Journey):
    def construct(self):
        # {[1]} Checkpoint: title; three steps down
        self.title(tag=True)
        self.ladder(["C", "F", "B♭", "E♭"], ["B♭", "E♭", "A♭"])

        # {[2]} Checkpoint: the C chord as a dominant — B flat points to F
        staff = system([I_C, C7, F_MINOR, B_FLAT_7, E_FLAT])
        rows = staff.analysis([("C:", ["I", "V7/iv", "iv", None, None]), ("E♭:", [None, None, "ii", "V7", "I"])])
        staff.voice(1, "alto").set_color(BLUE)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)),
                  FadeIn(rows[0][0]), FadeIn(rows[0][1]), FadeIn(rows[0][3]), run_time=0.5)
        self.say("dominant")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[3]} Checkpoint: F minor answers — E rises, B flat falls
        self.play(FadeIn(staff.chord(2)), FadeIn(rows[0][2]), run_time=0.4)
        arrows = VGroup(staff.arrow(1, 2, "tenor", color=GREEN), staff.arrow(1, 2, "alto", color=BLUE))
        staff.voice(1, "tenor").set_color(GREEN)
        self.play(FadeIn(arrows), run_time=0.3)
        self.say("minor")
        play_chords(self, staff, order=[1, 2], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[4]} Checkpoint: the pivot — iv in C, ii in E flat
        box = staff.pivot_box(2, rows)
        self.play(FadeOut(arrows), FadeIn(rows[1]), FadeIn(box), run_time=0.5)
        self.caption("pivot", extra=0.3)

        # {[5]} Checkpoint: B flat 7 and E flat — home
        self.play(FadeIn(staff.chord(3)), FadeIn(staff.chord(4)), run_time=0.4)
        staff.voice(4, "soprano").set_color(HIGHLIGHT)
        self.say("home")
        play_chords(self, staff, seconds=1.1, last=2.0)
        self.settle(extra=0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class DiminishedSeventhAsMeans(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the diminished seventh stands in
        self.title(tag=True)
        staff = system([I_C, II_C, DIM7_OF_A, I_A2])
        rows = staff.analysis([("C:", ["I", "ii", None, None]), ("A:", [None, "iv", "vii°7", "I"])])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(rows[0]), run_time=0.5)
        self.say("standin")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.6)
        self.settle()

        # {[2]} Checkpoint: ii keeps D and F
        self.play(FadeIn(staff.chord(2)), run_time=0.4)
        for i in (1, 2):
            for v in ("tenor", "alto"):
                staff.voice(i, v).set_color(BLUE)
        held = VGroup(staff.connect(1, 2, "tenor", color=BLUE, width=7), staff.connect(1, 2, "alto", color=BLUE, width=7))
        self.play(FadeIn(held), run_time=0.3)
        self.say("shared")
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=1.8)
        self.settle()

        # {[3]} Checkpoint: the pivot — ii in C, iv in A
        box = staff.pivot_box(1, rows)
        self.play(FadeIn(rows[1]), FadeIn(box), run_time=0.5)
        self.caption("pivot", extra=0.3)

        # {[4]} Checkpoint: into A major
        self.play(FadeIn(staff.chord(3)), run_time=0.4)
        staff.voice(2, "bass").set_color(GREEN)
        moves = VGroup(staff.arrow(2, 3, "bass", color=GREEN), staff.arrow(2, 3, "alto", color=HIGHLIGHT))
        self.play(FadeIn(moves), run_time=0.3)
        self.say("into")
        play_chords(self, staff, seconds=1.1, last=1.8)
        self.settle()
        self.clear_stage()

        # {[5]} Checkpoint: the cadence in A
        cadence = ChordStaff([I_A2, IV_A2, V_A2, I_A2], key="A")
        labels = cadence.numerals(["I", "IV", "V", "I"])
        self.play(FadeIn(cadence), FadeIn(labels), run_time=0.5)
        self.say("cadence")
        play_chords(self, cadence, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.4)

        # {[6]} Checkpoint: remember
        self.remember()
