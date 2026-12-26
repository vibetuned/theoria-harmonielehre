"""Module 11 lessons (Harmonielehre ch. X): secondary dominants
(Nebendominanten), the diminished seventh as a vagrant chord, and the one
rhythm rule Schoenberg keeps — the cadential six-four on the strong beat.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/11-secondary-dominants/scenes.py SecondaryDominants -w -l
"""

import numpy as np
from manimlib import DOWN, FadeIn, FadeOut, Line, VGroup

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords
from theoria.notation.lesson import (
    Keyboard,
    LessonScene,
    NoteRow,
    bracket,
    half_step_count,
    time_signature,
    words,
)
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano), C major unless noted ---
I_C = ("C3", "E4", "G4", "C5")
V_C = ("G3", "D4", "G4", "B4")  # V -> I: B rises to C
V_OF_II = ("A3", "E4", "A4", "C#5")  # the same shape a step higher: C# rises to D
II = ("D3", "F4", "A4", "D5")
VI = ("A3", "E4", "A4", "C5")  # vi: the same root as V/ii, C natural
V_HIGH = ("G3", "G4", "B4", "D5")
I_END = ("C3", "G4", "C5", "E5")
IV_AFTER = ("F3", "F4", "A4", "C5")  # V/ii -> IV: C# falls back (wrong)
V7_OF_V = ("D3", "D4", "F#4", "C5")  # the Wechseldominante with its seventh
V_AFTER = ("G2", "D4", "G4", "B4")
V_SEVENTH_RISES = ("G2", "B3", "G4", "D5")  # the seventh C climbs to D (wrong)
IV_C = ("F3", "F4", "A4", "C5")
DIM7_C = ("B2", "F4", "A-4", "D5")  # vii°7 enters freely: A becomes A flat
I_A = ("A2", "E4", "A4", "C5")
IV_A = ("D3", "D4", "A4", "F5")
DIM7_A = ("G#2", "D4", "B4", "F5")
I_A_END = ("A2", "C4", "A4", "E5")
# one sound, four minor keys (p. 237): vii°7 -> i in f#, a, c, e flat
DIM7_FS, I_FS = ("E#3", "D4", "G#4", "B4"), ("F#3", "C#4", "F#4", "A4")
DIM7_AM, I_AM = ("G#2", "D4", "F4", "B4"), ("A2", "C4", "E4", "A4")
DIM7_CM, I_CM = ("B2", "F4", "A-4", "D5"), ("C3", "E-4", "G4", "C5")
DIM7_EBM, I_EBM = ("D3", "F4", "A-4", "C-5"), ("E-3", "E-4", "G-4", "B-4")
# meter: I IV I6/4 V I
IV_M = ("F3", "F4", "A4", "C5")
I64_M = ("G3", "E4", "G4", "C5")
V_M = ("G3", "D4", "G4", "B4")

CHORD_EXAMPLES = {
    "v-i": {"key": "C", "chords": [("V", V_C), ("I", I_C)]},
    "v-of-ii": {"key": "C", "chords": [("V/ii", V_OF_II), ("ii", II)]},
    "phrase-secondary": {"key": "C", "chords": [
        ("I", I_C), ("V/ii", V_OF_II), ("ii", II), ("V", V_HIGH), ("I", I_END)]},
    "phrase-plain": {"key": "C", "chords": [("I", I_C), ("vi", VI), ("ii", II), ("V", V_HIGH), ("I", I_END)]},
    "broken-promise": {"key": "C", "chords": [("I", I_C), ("V/ii", V_OF_II), ("IV", IV_AFTER)],
                       "expect": {"SCH-SECDOM-RES", "SCH-SECDOM-LT"}},
    "v7-of-v": {"key": "C", "chords": [("I", I_C), ("V7/V", V7_OF_V), ("V", V_AFTER), ("I", I_C)]},
    "seventh-rises": {"key": "C", "chords": [("V7/V", V7_OF_V), ("V", V_SEVENTH_RISES)],
                      "expect": {"SCH-SECDOM-7"}},
    "dim7-major": {"key": "C", "chords": [("IV", IV_C), ("vii°7", DIM7_C), ("I", I_C)]},
    "dim7-minor": {"key": "a", "chords": [("iv", IV_A), ("vii°7", DIM7_A), ("i", I_A_END)]},
    "dim7-f-sharp": {"key": "f#", "chords": [("vii°7", DIM7_FS), ("i", I_FS)]},
    "dim7-a": {"key": "a", "chords": [("vii°7", DIM7_AM), ("i", I_AM)]},
    "dim7-c": {"key": "c", "chords": [("vii°7", DIM7_CM), ("i", I_CM)]},
    "dim7-e-flat": {"key": "e-", "chords": [("vii°7", DIM7_EBM), ("i", I_EBM)]},
    "six-four-in-time": {"key": "C", "chords": [
        ("I", I_C), ("IV", IV_M), ("I6/4", I64_M), ("V", V_M), ("I", I_C)]},
}

CHORD_SECONDS = 1.3


def barline(staff: ChordStaff, after: int, color=MUTED, width: float = 3) -> Line:
    """A bar line through both staves between chord `after` and the next."""
    x = (staff.x(after) + staff.x(after + 1)) / 2
    top = staff.staves["treble"].lines.get_top()[1]
    bottom = staff.staves["bass"].lines.get_bottom()[1]
    return Line(np.array([x, top, 0.0]), np.array([x, bottom, 0.0])).set_stroke(color, width=width)


def key_numerals(staff: ChordStaff, pairs, color=INK, key_color=BLUE) -> VGroup:
    """Numerals with a key label ('a:') left of each group's first numeral:
    pairs = [(key label, first chord index, [numerals...]), ...]."""
    group = VGroup()
    for key_label, start, labels in pairs:
        mobs = [staff.numeral(start + k, text, size=38, color=color) for k, text in enumerate(labels)]
        key = words(key_label, 36, key_color, weight="BOLD")
        key.move_to(np.array([mobs[0].get_left()[0] - 0.2 - key.get_width() / 2, mobs[0].get_center()[1], 0.0]))
        group.add(VGroup(key, *mobs))
    return group


def play_accented(scene, staff: ChordStaff, strong: set, seconds: float = 1.0, last: float = 1.8, color=HIGHLIGHT):
    """Sound the chords back to back, strong beats louder, each lit while
    it sounds (then back to its own colours)."""
    n = len(staff.chords)
    durations = [seconds] * (n - 1) + [last]
    events, t = [], 0.0
    for i, d in enumerate(durations):
        events.append((t, tuple(staff.pitches(i)), d * 0.97, 112 if i in strong else 58))
        t += d
    add_events_sound(scene, events)
    for i, d in enumerate(durations):
        before = [m[0].get_fill_color() if m is not None else None for m in staff.voices[i]]
        staff.light(i, color)
        scene.wait(d)
        for mob, c in zip(staff.voices[i], before):
            if mob is not None and c is not None:
                mob.set_color(c)


# ---------------------------------------------------------------------------


class SecondaryDominants(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V to I — the leading tone rises
        self.title(tag=True)
        staff = ChordStaff([V_C, I_C, V_OF_II, II])
        numerals = staff.numerals(["V", "I", "V/ii", "ii"])
        bar = barline(staff, 1)
        self.play(FadeIn(staff.frame), FadeIn(bar), run_time=0.4)
        self.play(FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(numerals[0]), FadeIn(numerals[1]), run_time=0.4)
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        rise = staff.arrow(0, 1, "soprano", color=HIGHLIGHT)
        self.play(FadeIn(rise), run_time=0.3)
        self.say("home")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        staff.voice(0, "soprano").set_color(HIGHLIGHT)
        self.settle()

        # {[2]} Checkpoint: A major to D minor — the same move a step higher
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(numerals[3]), run_time=0.4)
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        rise2 = staff.arrow(2, 3, "soprano", color=HIGHLIGHT)
        self.play(FadeIn(rise2), run_time=0.3)
        self.say("copy")
        play_chords(self, staff, order=[2, 3], seconds=CHORD_SECONDS, last=1.8)
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        self.settle()

        # {[3]} Checkpoint: its name — V of ii, a Nebendominante
        numerals[2].set_color(HIGHLIGHT)
        self.play(FadeIn(numerals[2], scale=1.2), run_time=0.4)
        self.caption("name")
        self.caption("term")
        sharp = staff.above(2, "C♯", size=38, color=HIGHLIGHT)
        self.play(FadeIn(sharp), run_time=0.3)
        self.caption("artificial")
        self.clear_stage()

        # {[4]} Checkpoint: in a phrase — I V/ii ii V I
        phrase = ChordStaff([I_C, V_OF_II, II, V_HIGH, I_END])
        labels = phrase.numerals(["I", "V/ii", "ii", "V", "I"])
        labels[1].set_color(HIGHLIGHT)
        phrase.voice(1, "soprano").set_color(HIGHLIGHT)
        self.play(FadeIn(phrase), FadeIn(labels), run_time=0.5)
        self.play(FadeIn(phrase.arrow(1, 2, "soprano", color=HIGHLIGHT)), run_time=0.3)
        self.say("phrase")
        play_chords(self, phrase, seconds=CHORD_SECONDS, last=2.0)
        self.settle(extra=0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class WhereTheyStand(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a plain phrase I vi ii V I
        self.title(tag=True)
        staff = ChordStaff([I_C, VI, II, V_HIGH, I_END])
        labels = staff.numerals(["I", "vi", "ii", "V", "I"])
        self.play(FadeIn(staff), FadeIn(labels), run_time=0.5)
        self.say("plain")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: vi and V/ii share the root A
        staff.voice(1, "bass").set_color(BLUE)
        labels[1].set_color(BLUE)
        self.caption("shared")

        # {[3]} Checkpoint: raise C to C sharp — vi becomes V/ii
        bright = ChordStaff([I_C, V_OF_II, II, V_HIGH, I_END])
        new_label = bright.numeral(1, "V/ii", color=HIGHLIGHT)
        sharp = bright.voice(1, "soprano").set_color(HIGHLIGHT)
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        self.caption("raise", wait=False)
        self.play(FadeOut(staff.voice(1, "soprano")), FadeIn(sharp), FadeOut(labels[1]), FadeIn(new_label), run_time=0.8)
        self.wait(1.6)
        staff.voices[1][3] = sharp  # the system now shows V/ii
        staff.chords[1] = V_OF_II
        lean = staff.arrow(1, 2, "soprano", color=HIGHLIGHT)
        self.play(FadeIn(lean), run_time=0.3)
        self.say("same")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[4]} Checkpoint: the guideline
        self.caption("rule", extra=0.4)
        self.clear_stage()

        # {[5]} Checkpoint: the broken promise — C sharp falls back (wrong)
        wrong = ChordStaff([I_C, V_OF_II, IV_AFTER])
        w_labels = wrong.numerals(["I", "V/ii", "IV"])
        w_labels[2].set_color(RED)
        wrong.voice(1, "soprano").set_color(RED)
        wrong.voice(2, "soprano").set_color(RED)
        fall = wrong.arrow(1, 2, "soprano", color=RED)
        self.play(FadeIn(wrong), FadeIn(w_labels), run_time=0.5)
        self.play(FadeIn(fall), run_time=0.3)
        self.say("wrong", color=RED)
        play_chords(self, wrong, seconds=CHORD_SECONDS, last=1.8, color=RED)
        self.settle()
        self.caption("broken", color=RED)

        # {[6]} Checkpoint: the promise kept — into ii
        right = ChordStaff([I_C, V_OF_II, II])
        r_labels = right.numerals(["I", "V/ii", "ii"])
        r_labels[2].set_color(GREEN)
        right.voice(1, "soprano").set_color(GREEN)
        right.voice(2, "soprano").set_color(GREEN)
        up = right.arrow(1, 2, "soprano", color=GREEN)
        self.play(FadeOut(VGroup(wrong, w_labels, fall)), run_time=0.3)
        self.play(FadeIn(right), FadeIn(r_labels), FadeIn(up), run_time=0.5)
        self.say("right", color=GREEN)
        play_chords(self, right, seconds=CHORD_SECONDS, last=1.8, color=GREEN)
        self.settle()

        # {[7]} Checkpoint: remember
        self.remember()


class SecondaryDominantSeventh(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V7 of V in a phrase
        self.title(tag=True)
        staff = ChordStaff([I_C, V7_OF_V, V_AFTER, I_C])
        labels = staff.numerals(["I", "V7/V", "V", "I"])
        self.play(FadeIn(staff), FadeIn(labels), run_time=0.5)
        self.say("add")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: the seventh is held over from I
        for i in (0, 1):
            staff.voice(i, "soprano").set_color(BLUE)
        held = staff.connect(0, 1, "soprano", color=BLUE, width=7)
        self.play(FadeIn(held), run_time=0.3)
        self.caption("held")

        # {[3]} Checkpoint: two duties — F sharp rises, C falls
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        rise = staff.arrow(1, 2, "alto", color=HIGHLIGHT)
        fall = staff.arrow(1, 2, "soprano", color=BLUE)
        self.play(FadeIn(rise), FadeIn(fall), run_time=0.4)
        self.caption("duties")
        self.say("hear")
        play_chords(self, staff, order=[1, 2], seconds=1.6, last=2.2, voices=("alto", "soprano"))
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: the seventh climbs (wrong)
        wrong = ChordStaff([V7_OF_V, V_SEVENTH_RISES], width=9.5)
        w_labels = wrong.numerals(["V7/V", "V"])
        for i in (0, 1):
            wrong.voice(i, "soprano").set_color(RED)
        climb = wrong.arrow(0, 1, "soprano", color=RED)
        self.play(FadeIn(wrong), FadeIn(w_labels), FadeIn(climb), run_time=0.5)
        self.say("wrong", color=RED)
        play_chords(self, wrong, seconds=1.5, last=2.0, color=RED)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class DiminishedSeventh(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; stack minor thirds B, D, F, A flat
        self.title(tag=True)
        tones = ["B4", "D5", "F5", "A-5", "B5"]
        row = NoteRow(tones, duration="whole", staff_space=0.4, spacing_ss=5.0)
        row.place(0.0, 1.7)
        keys = Keyboard("B4", "C6", white_width=0.85, height=1.9)
        keys.move_to(np.array([0.0, -1.3, 0.0]))
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(keys), run_time=0.5)
        self.say("stack")
        for i in range(4):
            row.notes[i].set_color(HIGHLIGHT)
            keys.press(tones[i])
            self.play(FadeIn(row.notes[i], shift=DOWN * 0.1), run_time=0.3)
            add_pitches_sound(self, [tones[i]], duration=0.8)
            self.wait(0.6)
        self.settle()

        # {[2]} Checkpoint: count — three half steps each time
        self.say("count")
        counts = None
        for low, high in zip(tones[:3], tones[1:4]):
            group = half_step_count(keys, low, high, color=BLUE, size=30)
            if counts is not None:
                self.play(FadeOut(counts), run_time=0.2)
            self.play(FadeIn(group), run_time=0.3)
            add_pitches_sound(self, [low, high], duration=0.9)
            self.wait(1.2)
            counts = group
        self.settle()
        self.play(FadeOut(counts), run_time=0.2)

        # {[3]} Checkpoint: one more minor third brings back B
        row.notes[4].set_color(BLUE)
        keys.press("B5", BLUE)
        last = half_step_count(keys, "A-5", "B5", color=BLUE, size=30)
        self.play(FadeIn(row.notes[4], shift=DOWN * 0.1), FadeIn(last), run_time=0.4)
        self.say("again")
        add_pitches_sound(self, ["A-5", "B5"], duration=0.9)
        self.wait(1.0)
        self.settle()
        octave = bracket(row.note_x(0) - 0.3, row.note_x(4) + 0.3, row.staff.get_bottom()[1] - 0.45,
                         self.t("octave"), color=BLUE, size=30)
        self.play(FadeOut(last), FadeIn(octave), run_time=0.4)
        self.caption("equal")

        # {[4]} Checkpoint: hear the chord
        self.say("hear")
        add_pitches_sound(self, tones[:4], duration=2.2)
        self.wait(2.6)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class DiminishedSeventhResolves(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a dominant ninth without its root
        self.title(tag=True)
        ninth = NoteRow([["G4", "B4", "D5", "F5", "A-5"], ["B4", "D5", "F5", "A-5"]], duration="whole",
                        staff_space=0.45, spacing_ss=10.0)
        ninth.place(0.0, 0.9)
        names = ninth.labels_under(["V9", "vii°7"], size=40)
        root = ninth.tones(0)[0]
        root.set_color(BLUE)
        self.play(FadeIn(ninth.staff), FadeIn(ninth.clef), FadeIn(ninth.notes[0]), FadeIn(names[0]), run_time=0.4)
        self.say("ninth")
        add_pitches_sound(self, ["G4", "B4", "D5", "F5", "A-5"], duration=1.8)
        self.wait(2.0)
        self.settle()
        self.say("drop")
        self.play(root.animate.set_opacity(0.25), FadeIn(ninth.notes[1], shift=np.array([0.3, 0.0, 0.0])),
                  FadeIn(names[1]), run_time=0.6)
        add_pitches_sound(self, ["B4", "D5", "F5", "A-5"], duration=1.8)
        self.wait(2.0)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: in C — it enters freely
        staff = ChordStaff([IV_C, DIM7_C, I_C])
        labels = staff.numerals(["IV", "vii°7", "I"])
        staff.voice(1, "alto").set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(labels), run_time=0.5)
        self.say("free")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.6)
        self.settle()

        # {[3]} Checkpoint: it leaves like a dominant
        staff.voice(1, "bass").set_color(GREEN)
        for v in ("tenor", "alto"):
            staff.voice(1, v).set_color(BLUE)
        arrows = VGroup(
            staff.arrow(1, 2, "bass", color=GREEN),
            staff.arrow(1, 2, "tenor", color=BLUE),
            staff.arrow(1, 2, "alto", color=BLUE),
        )
        self.play(FadeIn(arrows), run_time=0.4)
        self.say("duties")
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=2.0)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: in A minor the same
        minor = ChordStaff([IV_A, DIM7_A, I_A_END], key="a")
        m_labels = minor.numerals(["iv", "vii°7", "i"])
        minor.voice(1, "bass").set_color(GREEN)
        minor.voice(1, "soprano").set_color(BLUE)
        m_arrows = VGroup(minor.arrow(1, 2, "bass", color=GREEN), minor.arrow(1, 2, "soprano", color=BLUE))
        self.play(FadeIn(minor), FadeIn(m_labels), FadeIn(m_arrows), run_time=0.5)
        self.say("minor")
        play_chords(self, minor, seconds=CHORD_SECONDS, last=2.0)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class OneSoundFourKeys(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; four spellings, the same four keys
        self.title(tag=True)
        spellings = [["E#4", "G#4", "B4", "D5"], ["F4", "G#4", "B4", "D5"],
                     ["F4", "A-4", "B4", "D5"], ["F4", "A-4", "C-5", "D5"]]
        changed = [None, 0, 1, 2]  # the tone respelled in each column (index from the bottom)
        row = NoteRow(spellings, duration="whole", staff_space=0.4, spacing_ss=6.5)
        row.place(0.0, 1.55)
        keys = Keyboard("E4", "E5", white_width=0.85, height=1.8)
        keys.move_to(np.array([0.0, -1.3, 0.0]))
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(keys), run_time=0.5)
        self.say("spell")
        for i, column in enumerate(spellings):
            self.play(FadeIn(row.notes[i]), run_time=0.3)
            if changed[i] is not None:
                row.tones(i)[changed[i]].set_color(HIGHLIGHT)
            for p in column:
                keys.press(p, BLUE)  # the same four keys every time: they stay lit
            add_pitches_sound(self, column, duration=1.2)
            self.wait(1.5)
        self.settle()

        # {[2]} Checkpoint: the same sound — only three such chords
        self.say("same")
        for i, column in enumerate(spellings):
            row.notes[i].set_color(HIGHLIGHT)
            add_pitches_sound(self, column, duration=0.8)
            self.wait(0.9)
            row.notes[i].set_color(INK)
        self.settle()
        self.caption("only", extra=0.3)
        self.clear_stage()

        # {[3]} Checkpoint: each spelling resolves into its own minor key
        first = ChordStaff([DIM7_FS, I_FS, DIM7_AM, I_AM])
        nums = key_numerals(first, [("f♯:", 0, ["vii°7", "i"]), ("a:", 2, ["vii°7", "i"])])
        arrows = VGroup(first.arrow(0, 1, "bass", color=GREEN), first.arrow(2, 3, "bass", color=GREEN))
        self.play(FadeIn(first), FadeIn(nums), FadeIn(arrows), run_time=0.5)
        self.say("resolve")
        play_chords(self, first, seconds=1.2, last=1.8)
        self.settle()

        # {[4]} Checkpoint: two more keys
        second = ChordStaff([DIM7_CM, I_CM, DIM7_EBM, I_EBM])
        nums2 = key_numerals(second, [("c:", 0, ["vii°7", "i"]), ("e♭:", 2, ["vii°7", "i"])])
        arrows2 = VGroup(second.arrow(0, 1, "bass", color=GREEN), second.arrow(2, 3, "bass", color=GREEN))
        self.play(FadeOut(VGroup(first, nums, arrows)), run_time=0.3)
        self.play(FadeIn(second), FadeIn(nums2), FadeIn(arrows2), run_time=0.5)
        self.say("more")
        play_chords(self, second, seconds=1.2, last=1.8)
        self.settle()

        # {[5]} Checkpoint: Schoenberg's name — the vagrant chord
        self.caption("vagrant", extra=0.5)

        # {[6]} Checkpoint: remember
        self.remember()


class MeterAndHarmony(LessonScene):
    def _system(self, bars, beats):
        staff = ChordStaff([I_C, IV_M, I64_M, V_M, I_C], duration="half", staff_space=0.27)
        meter = VGroup()
        for name in ("treble", "bass"):
            sig = time_signature("4", "4", staff_space=staff.staff_space)
            sig.move_to(staff.staves[name].point_for(5.0, 4))
            meter.add(sig)
        lines = VGroup(*(barline(staff, i, color=INK) for i in bars))
        counts = VGroup(*(staff.above(i, b, size=34, color=MUTED) for i, b in enumerate(beats)))
        labels = staff.numerals(["I", "IV", ("I", "6 4"), "V", "I"])
        return staff, meter, lines, counts, labels

    def construct(self):
        # {[1]} Checkpoint: title; two half-note chords to a 4/4 bar
        self.title(tag=True)
        staff, meter, lines, counts, labels = self._system((1, 3), ["1", "2", "1", "2", "1"])
        self.play(FadeIn(staff), FadeIn(meter), FadeIn(lines), FadeIn(counts), FadeIn(labels), run_time=0.6)
        self.say("bars")
        play_accented(self, staff, strong={0, 2, 4})
        self.settle()

        # {[2]} Checkpoint: the six-four takes the strong beat
        for mob in (counts[2], labels[2]):
            mob.set_color(GREEN)
        staff.light(2, GREEN)
        self.say("strong")
        play_accented(self, staff, strong={0, 2, 4}, color=HIGHLIGHT)
        staff.light(2, GREEN)
        self.settle()

        # {[3]} Checkpoint: V on two, I on the next one
        counts[3].set_color(BLUE)
        counts[4].set_color(BLUE)
        self.caption("then", extra=0.3)
        self.clear_stage()

        # {[4]} Checkpoint: bar lines moved — the six-four on a weak beat (wrong)
        staff, meter, lines, counts, labels = self._system((0, 2), ["2", "1", "2", "1", "2"])
        for mob in (counts[2], labels[2]):
            mob.set_color(RED)
        staff.light(2, RED)
        self.play(FadeIn(staff), FadeIn(meter), FadeIn(lines), FadeIn(counts), FadeIn(labels), run_time=0.6)
        self.say("wrong", color=RED)
        play_accented(self, staff, strong={1, 3}, color=HIGHLIGHT)
        staff.light(2, RED)
        self.settle()
        self.caption("weak", color=RED)

        # {[5]} Checkpoint: remember
        self.remember()
