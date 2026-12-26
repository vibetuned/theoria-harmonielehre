"""Module 10 lessons (Harmonielehre ch. IX "Modulation", pp. 182-212): the
nearest keys on the circle of fifths, the chords two keys share (neutral
chords), the three steps of a modulation (C to G), the way down to F, and
the relative minor.

One idea per video; every word on screen comes from content/<lang>/. Every
modulation is analysed in BOTH keys, as Schoenberg asks (p. 198): the old
key's numerals in one row, the new key's in a second row (ChordStaff.
analysis), the last neutral chord boxed (pivot_box). CHORD_EXAMPLES checks
each key's stretch in its own key (the neutral chords appear in both, under
both names) against Schoenberg's rules via tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/10-modulation-1/scenes.py ThreePhases -w -l
"""

import numpy as np
from manimlib import PI, TAU, Circle, FadeIn, VGroup

from theoria.audio import add_events_sound
from theoria.notation.chords import ChordStaff, play_chords
from theoria.notation.glyphs import SmuflGlyph
from theoria.notation.lesson import STAGE_TOP_TAGGED, LessonScene, NoteRow, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, ORANGE, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_C = ("C3", "E4", "G4", "C5")
VI_C = ("A2", "E4", "A4", "C5")
IV_C = ("F3", "F4", "A4", "C5")
II_C = ("D3", "D4", "F4", "A4")
# to G: V and I of G, then the cadence in G
V_G = ("D3", "F#4", "A4", "D5")
I_G = ("G3", "G4", "B4", "D5")
IV_G = ("C3", "G4", "C5", "E5")
I64_G = ("D3", "G4", "B4", "D5")
# to F: ii, V, I of F
II_F = ("G2", "G4", "B-4", "D5")
V_F = ("C3", "E4", "G4", "C5")
I_F = ("F3", "F4", "A4", "C5")
# to A minor: V and i, then the cadence in A minor
V_A = ("E3", "B3", "E4", "G#4")
I_A = ("A2", "C4", "E4", "A4")
I64_A = ("E3", "C4", "E4", "A4")

CHORD_EXAMPLES = {
    "to-g-in-c": {"key": "C", "chords": [("I", I_C), ("vi", VI_C)]},
    "to-g-in-g": {"key": "G", "chords": [("IV", I_C), ("ii", VI_C), ("V", V_G), ("I", I_G)]},
    "g-cadence": {"key": "G", "chords": [("I", I_G), ("IV", IV_G), ("I6/4", I64_G), ("V", V_G), ("I", I_G)]},
    "c-or-f-in-c": {"key": "C", "chords": [("I", I_C), ("IV", IV_C)]},
    "c-or-f-in-f": {"key": "F", "chords": [("V", I_C), ("I", IV_C)]},
    "to-f-in-c": {"key": "C", "chords": [("I", I_C), ("vi", VI_C)]},
    "to-f-in-f": {"key": "F", "chords": [("iii", VI_C), ("ii", II_F), ("V", V_F), ("I", I_F)]},
    "relative-in-c": {"key": "C", "chords": [("I", I_C), ("ii", II_C)]},
    "relative-in-a": {"key": "a", "chords": [("III", I_C), ("iv", II_C), ("V", V_A), ("i", I_A)]},
    "a-cadence": {"key": "a", "chords": [("i", I_A), ("iv", II_C), ("i6/4", I64_A), ("V", V_A), ("i", I_A)]},
}

# the circle of fifths (clockwise from C) and the relative minors inside it
MAJORS = ("C", "G", "D", "A", "E", "B", "F#/Gb", "Db", "Ab", "Eb", "Bb", "F")
MINORS = ("a", "e", "b", "f#", "c#", "g#", "eb", "bb", "f", "c", "g", "d")
TONICS = ("C4", "G4", "D4", "A4", "E4", "B4", "F#4", "D-4", "A-4", "E-4", "B-4", "F4")
CENTER = np.array([0.0, 0.3, 0.0])
R_MAJOR, R_MINOR = 2.3, 1.4
TRIAD = {"C": ("C4", "E4", "G4"), "G": ("G3", "B3", "D4"), "F": ("F3", "A3", "C4"),
         "a": ("A3", "C4", "E4"), "e": ("E4", "G4", "B4"), "d": ("D4", "F4", "A4")}

# the seven triads of C major, and which also belong to G major
TRIADS_C = [["C4", "E4", "G4"], ["D4", "F4", "A4"], ["E4", "G4", "B4"], ["F4", "A4", "C5"],
            ["G4", "B4", "D5"], ["A4", "C5", "E5"], ["B4", "D5", "F5"]]
C_NUMERALS = ["I", "ii", "iii", "IV", "V", "vi", "vii°"]
IN_G = {0: "IV", 2: "vi", 4: "I", 5: "ii"}
F_TONE = {1: 1, 3: 0, 6: 2}  # column -> index of its F (bottom to top)

CHORD_SECONDS = 1.3
ANALYSIS_ROOM = 1.5  # two rows of numerals under the system


# --- local helpers ----------------------------------------------------------


def system(chords, top: float = STAGE_TOP_TAGGED, bottom: float = -2.45, room: float = 0.85, **kwargs) -> ChordStaff:
    """A ChordStaff between `top` and `bottom` whose staff space is chosen so
    it fits WITHOUT the kit's fit() shrinking it (fit() scales the notes but
    keeps the numeral offset, so shrunk numerals hang into the caption
    band); `room` is the space kept under the notes (1.5 for two rows of
    analysis)."""
    ss = kwargs.pop("staff_space", 0.3)
    trial = ChordStaff(chords, staff_space=ss, bounds=None, **kwargs)
    span = trial.notes_top() - trial.notes_bottom()
    if span + room > top - bottom:
        ss *= (top - bottom - room) / span * 0.98
    return ChordStaff(chords, staff_space=ss, bounds=None, **kwargs).fit(top, bottom, numeral_room=room)


def key_name(spec: str, size: float, color=INK) -> VGroup:
    """A key's name: letters as text, sharps and flats as Bravura glyphs
    (never Pango — CLAUDE.md); 'F#/Gb' gives both spellings."""
    group = VGroup()
    for k, part in enumerate(spec.split("/")):
        if k:
            group.add(words("/", size, color, weight="BOLD"))
        letter = words(part[0].upper() if part[0].isupper() else part[0], size, color, weight="BOLD")
        group.add(letter)
        if len(part) > 1:
            name = "accidentalSharp" if part[1] == "#" else "accidentalFlat"
            sign = SmuflGlyph(name, staff_space=0.1, color=color)
            sign.set_height(letter.get_height() * (1.15 if part[1] == "#" else 1.25))
            group.add(sign)
    group.arrange(np.array([1.0, 0.0, 0.0]), buff=0.04)
    for mob in group:
        if isinstance(mob, SmuflGlyph):
            mob.shift(np.array([0.0, 0.08, 0.0]))
    return group


def ring(names, radius: float, size: float, color) -> VGroup:
    group = VGroup()
    for i, name in enumerate(names):
        angle = PI / 2 - i * TAU / 12
        group.add(key_name(name, size, color).move_to(CENTER + radius * np.array([np.cos(angle), np.sin(angle), 0.0])))
    return group


def sign_count(count: str, glyph: str, color) -> VGroup:
    """'1' plus a sharp or flat glyph: one sign in the key signature."""
    digit = words(count, 34, color, weight="BOLD")
    sign = SmuflGlyph(glyph, staff_space=0.1, color=color)
    sign.set_height(digit.get_height() * 1.2)
    return VGroup(digit, sign).arrange(np.array([1.0, 0.0, 0.0]), buff=0.05)


def play_triads(scene, names, seconds: float = 1.0, lights=None, color=HIGHLIGHT):
    """Sound tonic triads one after another, lighting each key's name."""
    add_events_sound(scene, [(k * seconds, TRIAD[n], seconds * 0.95) for k, n in enumerate(names)])
    for k, _ in enumerate(names):
        if lights is not None:
            before = lights[k].get_fill_color()
            lights[k].set_color(color)
        scene.wait(seconds)
        if lights is not None:
            lights[k].set_color(before)


def play_columns(scene, row: NoteRow, columns, seconds: float = 1.1, last: float = 1.6, color=HIGHLIGHT):
    """Sound chord columns of a NoteRow, each lit while it sounds; every
    part gets its own colour back afterwards."""
    columns = list(columns)
    durations = [seconds] * (len(columns) - 1) + [last]
    add_events_sound(scene, [(sum(durations[:k]), tuple(TRIADS_C[c]), d * 0.95)
                             for k, (c, d) in enumerate(zip(columns, durations))])
    for c, d in zip(columns, durations):
        saved = [(m, m.get_fill_color(), m.get_stroke_color()) for m in row.notes[c].family_members_with_points()]
        row.notes[c].set_color(color)
        scene.wait(d)
        for m, fill, stroke in saved:
            m.set_fill(fill)
            m.set_stroke(stroke)


# ---------------------------------------------------------------------------


class TheNearestKeys(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the keys, a fifth at a time, in a circle
        self.title(tag=True)
        majors = ring(MAJORS, R_MAJOR, 46, INK)
        self.say("circle")
        add_events_sound(self, [(k * 0.4, (p,), 0.38) for k, p in enumerate(TONICS)])
        for k in range(12):
            self.play(FadeIn(majors[k], scale=1.2), run_time=0.2)
            self.wait(0.2)
        self.settle()

        # {[2]} Checkpoint: one fifth up — G major, one sharp
        majors[0].set_color(HIGHLIGHT)
        majors[1].set_color(BLUE)
        g_ring = Circle(radius=0.48).set_stroke(BLUE, width=5).move_to(majors[1])
        direction = majors[1].get_center() - CENTER
        sharp = sign_count("1", "accidentalSharp", BLUE).move_to(CENTER + direction * 1.38)
        self.say("up")
        self.play(FadeIn(g_ring), FadeIn(sharp), run_time=0.4)
        play_triads(self, ["C", "G"], seconds=1.3)
        self.settle()

        # {[3]} Checkpoint: one fifth down — F major, one flat
        majors[11].set_color(ORANGE)
        f_ring = Circle(radius=0.48).set_stroke(ORANGE, width=5).move_to(majors[11])
        direction = majors[11].get_center() - CENTER
        flat = sign_count("1", "accidentalFlat", ORANGE).move_to(CENTER + direction * 1.38)
        self.say("down")
        self.play(FadeIn(f_ring), FadeIn(flat), run_time=0.4)
        play_triads(self, ["C", "F"], seconds=1.3)
        self.settle()

        # {[4]} Checkpoint: the relative minors inside — a, e, d
        minors = ring(MINORS, R_MINOR, 36, MUTED)
        for k, color in ((0, HIGHLIGHT), (1, BLUE), (11, ORANGE)):
            minors[k].set_color(color)
        self.say("minors")
        self.play(FadeIn(minors, lag_ratio=0.05), run_time=0.8)
        play_triads(self, ["a", "e", "d"], seconds=1.2, lights=[minors[0], minors[1], minors[11]])
        self.settle()

        # {[5]} Checkpoint: C major's first circle — five nearest keys
        nearest = {0, 1, 11}
        others = VGroup(*(majors[k] for k in range(12) if k not in nearest),
                        *(minors[k] for k in range(12) if k not in nearest))
        self.say("first")
        self.play(others.animate.set_opacity(0.25), run_time=0.5)
        play_triads(self, ["C", "G", "F", "a", "e", "d"], seconds=0.9,
                    lights=[majors[0], majors[1], majors[11], minors[0], minors[1], minors[11]])
        self.settle()

        # {[6]} Checkpoint: remember
        self.remember()


class SharedChords(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the seven triads of C major
        self.title(tag=True)
        row = NoteRow(TRIADS_C, staff_space=0.38, spacing_ss=4.2, duration="whole").place(0.3, 0.9)
        c_row = row.labels_under(C_NUMERALS, size=40)
        y_g = c_row[0].get_center()[1] - 0.65
        g_row = VGroup(*(words(IN_G[c], 40, BLUE, weight="BOLD").move_to(np.array([row.note_x(c), y_g, 0.0]))
                         for c in sorted(IN_G)))
        c_key = words("C:", 34, INK, weight="BOLD").move_to(np.array([row.note_x(0) - 1.0, c_row[0].get_center()[1], 0.0]))
        g_key = words("G:", 34, BLUE, weight="BOLD").move_to(np.array([row.note_x(0) - 1.0, y_g, 0.0]))
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(c_key), run_time=0.4)
        self.say("triads")
        for c in range(7):
            self.play(FadeIn(row.notes[c]), FadeIn(c_row[c]), run_time=0.25)
            play_columns(self, row, [c], last=0.75)
        self.settle()

        # {[2]} Checkpoint: ii, IV and vii° contain F — C major only
        for c, k in F_TONE.items():
            row.notes[c].set_color(MUTED)
            row.tones(c)[k].set_color(RED)
            c_row[c].set_color(MUTED)
        self.say("only-c")
        play_columns(self, row, [1, 3, 6], seconds=1.0, last=1.4, color=RED)
        self.settle()

        # {[3]} Checkpoint: the other four are chords of G major too
        for c in IN_G:
            row.notes[c].set_color(GREEN)
        self.say("shared")
        self.play(FadeIn(g_key), FadeIn(g_row, lag_ratio=0.2), run_time=0.6)
        play_columns(self, row, sorted(IN_G), seconds=1.1, last=1.6, color=BLUE)
        self.settle()

        # {[4]} Checkpoint: neutral chords — at home in both keys
        self.say("neutral")
        play_columns(self, row, sorted(IN_G), seconds=1.0, last=1.6, color=BLUE)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class ThreePhases(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; step 1 — neutral chords I and vi
        self.title(tag=True)
        staff = system([I_C, VI_C, V_G, I_G], room=ANALYSIS_ROOM, width=11.0)
        rows = staff.analysis([("C:", ["I", "vi", None, None]), ("G:", ["IV", "ii", "V", "I"])])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(rows[0]), run_time=0.5)
        self.say("neutral")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: vi of C is ii of G — one chord, two names
        box = staff.pivot_box(1, rows)
        self.say("pivot")
        self.play(FadeIn(rows[1][0:2]), FadeIn(rows[1][4]), FadeIn(box), run_time=0.5)
        play_chords(self, staff, order=[1], last=2.0, color=BLUE)
        self.settle()

        # {[3]} Checkpoint: step 2 — the modulation chord, V of G (F sharp)
        staff.voice(2, "tenor").set_color(HIGHLIGHT)
        self.say("means")
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(rows[1][2:4]), run_time=0.5)
        play_chords(self, staff, order=[1, 2, 3], seconds=1.4, last=2.0)
        self.settle()
        self.clear_stage()

        # {[4]} Checkpoint: step 3 — a full close in G, under G's signature
        staff = system([I_G, IV_G, I64_G, V_G, I_G], key="G", room=ANALYSIS_ROOM)
        rows = staff.analysis([("G:", ["I", "IV", ("I", "6 4"), "V", "I"])], colors=[BLUE])
        self.play(FadeIn(staff), FadeIn(rows), run_time=0.5)
        self.say("cadence")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.4)
        self.settle()

        # {[5]} Checkpoint: remember
        self.remember()


class DownToF(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; C to F — I to IV, or V to I?
        self.title(tag=True)
        staff = system([I_C, IV_C], room=ANALYSIS_ROOM, width=9.5)
        rows = staff.analysis([("C:", ["I", "IV"]), ("F:", ["V", "I"])])
        self.play(FadeIn(staff), FadeIn(rows), run_time=0.5)
        self.say("already")
        play_chords(self, staff, seconds=1.6, last=2.2)
        self.settle()

        # {[2]} Checkpoint: it falls down by itself
        self.say("falls")
        play_chords(self, staff, seconds=1.6, last=2.2, color=ORANGE)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: neutral chords — vi of C is iii of F
        staff = system([I_C, VI_C, II_F, V_F, I_F], room=ANALYSIS_ROOM)
        rows = staff.analysis([("C:", ["I", "vi", None, None, None]), ("F:", ["V", "iii", "ii", "V", "I"])])
        box = staff.pivot_box(1, rows)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(rows[0]),
                  FadeIn(rows[1][0:2]), FadeIn(rows[1][5]), FadeIn(box), run_time=0.5)
        self.say("neutral")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[4]} Checkpoint: B flat, the tone C major lacks, in ii of F
        staff.voice(2, "alto").set_color(HIGHLIGHT)
        self.say("b-flat")
        self.play(FadeIn(staff.chord(2)), FadeIn(rows[1][2]), run_time=0.4)
        play_chords(self, staff, order=[1, 2], seconds=1.4, last=2.0)
        self.settle()

        # {[5]} Checkpoint: ii, V, I in F settles it
        self.say("close")
        self.play(FadeIn(staff.chord(3)), FadeIn(staff.chord(4)), FadeIn(rows[1][3:5]), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.4)
        self.settle()

        # {[6]} Checkpoint: remember
        self.remember()


class ToTheRelativeMinor(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the same seven tones, one signature
        self.title(tag=True)
        staff = system([I_C, II_C, V_A, I_A], room=ANALYSIS_ROOM, width=11.0)
        rows = staff.analysis([("C:", ["I", "ii", None, None]), ("a:", ["III", "iv", "V", "i"])])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(rows[0]), run_time=0.5)
        self.say("same")
        play_chords(self, staff, order=[0, 1], seconds=CHORD_SECONDS, last=1.8)
        self.settle()

        # {[2]} Checkpoint: ii of C is iv of A minor
        box = staff.pivot_box(1, rows)
        self.say("pivot")
        self.play(FadeIn(rows[1][0:2]), FadeIn(rows[1][4]), FadeIn(box), run_time=0.5)
        play_chords(self, staff, order=[1], last=2.0, color=BLUE)
        self.settle()

        # {[3]} Checkpoint: the only foreign tone — G sharp, in V
        staff.voice(2, "soprano").set_color(HIGHLIGHT)
        self.say("g-sharp")
        self.play(FadeIn(staff.chord(2)), FadeIn(staff.chord(3)), FadeIn(rows[1][2:4]), run_time=0.5)
        play_chords(self, staff, order=[1, 2, 3], seconds=1.4, last=2.0)
        self.settle()

        # {[4]} Checkpoint: the turning points hold — G and F fall, G sharp rises
        for i in (0, 1):
            staff.voice(i, "alto").set_color(ORANGE)
        staff.voice(2, "soprano").set_color(BLUE)
        paths = VGroup(staff.arrow(0, 1, "alto", color=ORANGE), staff.arrow(1, 2, "alto", color=ORANGE),
                       staff.arrow(2, 3, "soprano", color=BLUE))
        self.say("turning")
        self.play(FadeIn(paths), run_time=0.4)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.0)
        self.settle()
        self.clear_stage()

        # {[5]} Checkpoint: a full close in A minor
        staff = system([I_A, II_C, I64_A, V_A, I_A], key="a", room=ANALYSIS_ROOM)
        rows = staff.analysis([("a:", ["i", "iv", ("i", "6 4"), "V", "i"])], colors=[BLUE])
        self.play(FadeIn(staff), FadeIn(rows), run_time=0.5)
        self.say("cadence")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=2.4)
        self.settle()

        # {[6]} Checkpoint: remember
        self.remember()
