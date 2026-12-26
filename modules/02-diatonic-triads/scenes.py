"""Module 02 lessons (Harmonielehre ch. IV, pp. 34-43): the seven diatonic
triads, their three kinds, naming them by degree — and setting a chord in
four parts: the voices, doubling, close and open position, and the three
positions (8, 5, 3).

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/02-diatonic-triads/scenes.py ThreeKindsOfTriad -w -l
"""

import numpy as np
from manimlib import DOWN, RIGHT, FadeIn, FadeOut, Line, VGroup

from theoria.audio import add_pitches_sound, add_sequence_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LABEL_SIZE, SMALL_SIZE, LessonScene, NoteRow, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, ORANGE, RED

# --- the seven triads of C major (root, third, fifth) ---
TRIADS = (
    ("C4", "E4", "G4"), ("D4", "F4", "A4"), ("E4", "G4", "B4"), ("F4", "A4", "C5"),
    ("G4", "B4", "D5"), ("A4", "C5", "E5"), ("B4", "D5", "F5"),
)
NUMERALS = ("I", "ii", "iii", "IV", "V", "vi", "vii°")
KIND = ("major", "minor", "minor", "major", "major", "minor", "diminished")
KIND_COLOR = {"major": BLUE, "minor": GREEN, "diminished": RED}

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_OPEN = ("C3", "G3", "E4", "C5")  # root doubled, open, octave position
I_FIFTH_DOUBLED = ("C3", "G3", "E4", "G4")
I_THIRD_DOUBLED = ("C3", "G3", "E4", "E5")
I_CLOSE = ("C3", "C4", "E4", "G4")  # close, fifth position
I_TOO_WIDE = ("C3", "G3", "C4", "E5")  # alto-soprano a tenth
I_BASS_FAR = ("C3", "E4", "G4", "C5")  # bass-tenor a tenth: fine
I_OCTAVE_POS = ("C3", "E4", "G4", "C5")
I_FIFTH_POS = ("C3", "C4", "E4", "G4")
I_THIRD_POS = ("C3", "G3", "C4", "E4")

CHORD_EXAMPLES = {
    "four-voices": {"key": "C", "connect": False, "chords": [("I", I_OPEN)]},
    "doublings": {"key": "C", "connect": False,
                  "chords": [("I", I_OPEN), ("I", I_FIFTH_DOUBLED), ("I", I_THIRD_DOUBLED)]},
    "close-and-open": {"key": "C", "connect": False,
                       "chords": [("I", I_CLOSE), ("I", I_OPEN), ("I", I_TOO_WIDE), ("I", I_BASS_FAR)]},
    "positions": {"key": "C", "connect": False,
                  "chords": [("I", I_OCTAVE_POS), ("I", I_FIFTH_POS), ("I", I_THIRD_POS)]},
}

# the overtones of C (module 01): the letters, for the doubling lesson
OVERTONE_LETTERS = ("C", "C", "G", "C", "E", "G", "B♭", "C")
OVERTONE_PITCHES = ("C2", "C3", "G3", "C4", "E4", "G4", None, "C5")


def triad_row(columns, staff_space=0.38, spacing_ss=4.0, y=0.7) -> NoteRow:
    row = NoteRow([list(c) for c in columns], staff_space=staff_space, spacing_ss=spacing_ss,
                  duration="whole", named=True)
    return row.place(0.0, y)


def side_bracket(low, high, x, text, color, size=26):
    """A thin bracket at x from one notehead's centre to another's, its
    label to the right (names an interval inside a chord column)."""
    a, b = low.get_center()[1], high.get_center()[1]
    mark = VGroup(
        Line(np.array([x, a, 0]), np.array([x, b, 0])),
        Line(np.array([x - 0.1, a, 0]), np.array([x, a, 0])),
        Line(np.array([x - 0.1, b, 0]), np.array([x, b, 0])),
    ).set_stroke(color, width=4)
    if not text:
        return mark
    label = words(text, size, color, weight="BOLD").next_to(mark, RIGHT, buff=0.12)
    return VGroup(mark, label)


# ---------------------------------------------------------------------------


class TriadOnEveryDegree(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the scale — seven tones, seven degrees
        self.title(tag=True)
        row = triad_row(TRIADS)
        numerals = row.labels_under(list(NUMERALS), size=40)
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)
        roots = VGroup(*(row.tones(i)[0] for i in range(7)))
        self.play(FadeIn(roots, lag_ratio=0.15), run_time=1.0)
        self.say("scale")
        add_sequence_sound(self, [t[0] for t in TRIADS], note_duration=0.5)
        for i in range(7):
            roots[i].set_color(HIGHLIGHT)
            self.wait(0.5)
            roots[i].set_color(INK)
        self.settle(0.3)

        # {[2]} Checkpoint: on the first degree — a third and a fifth stacked
        tones = row.tones(0)
        colors = (HIGHLIGHT, BLUE, GREEN)
        for k, tone in enumerate(tones):
            tone.set_color(colors[k])
        # the names stacked under the column (fifth on top, as in the chord),
        # below the staff: text never sits on staff lines
        names = VGroup(*(words(self.t(key), 28, colors[k], weight="BOLD")
                         for k, key in reversed(list(enumerate(("root", "third", "fifth"))))))
        names.arrange(DOWN, buff=0.12)
        names.next_to(row.notes[0], DOWN, buff=0.35).set_x(row.note_x(0))
        self.say("stack")
        for k in (1, 2):
            self.play(FadeIn(tones[k], shift=DOWN * 0.1), run_time=0.3)
            add_pitches_sound(self, [TRIADS[0][k]], duration=0.8)
            self.wait(0.8)
        self.settle(0.2)
        self.play(FadeIn(names), run_time=0.4)
        add_pitches_sound(self, list(TRIADS[0]), duration=1.8)
        self.caption("triad")

        # {[3]} Checkpoint: the same on every degree — scale tones only
        self.play(FadeOut(names), FadeIn(numerals[0]), run_time=0.4)
        row.notes[0].set_color(INK)
        self.say("every")
        for i in range(1, 7):
            self.play(FadeIn(VGroup(row.tones(i)[1], row.tones(i)[2]), shift=DOWN * 0.1), FadeIn(numerals[i]), run_time=0.3)
            row.notes[i].set_color(HIGHLIGHT)
            add_pitches_sound(self, list(TRIADS[i]), duration=0.9)
            self.wait(0.9)
            row.notes[i].set_color(INK)
        self.settle(0.3)

        # {[4]} Checkpoint: seven triads, numbered by the degree of the root
        for i in range(7):
            row.tones(i)[0].set_color(HIGHLIGHT)
        numerals.set_color(HIGHLIGHT)
        self.caption("seven", extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class ThreeKindsOfTriad(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; three sample triads — not all alike
        self.title(tag=True)
        picks = (0, 1, 6)
        row = triad_row([TRIADS[i] for i in picks], staff_space=0.42, spacing_ss=10.0, y=1.3)
        numerals = row.labels_under([NUMERALS[i] for i in picks], size=44)
        self.play(FadeIn(row), FadeIn(numerals), run_time=0.5)
        self.say("alike")
        for k, i in enumerate(picks):
            row.notes[k].set_color(HIGHLIGHT)
            add_pitches_sound(self, list(TRIADS[i]), duration=1.0)
            self.wait(1.1)
            row.notes[k].set_color(INK)
        self.settle(0.3)

        # {[2]} Checkpoint: I — major third below, minor third above
        def thirds(k, lower, upper, color, caption):
            tones = row.tones(k)
            x = tones[0][0].get_right()[0] + 0.25
            marks = VGroup(
                side_bracket(tones[0][0], tones[1][0], x, "", color),
                side_bracket(tones[1][0], tones[2][0], x + 0.12, "", color),
                # the names stacked like the thirds themselves: upper on top
                VGroup(words(self.t(upper), 28, color, weight="BOLD"), words(self.t(lower), 28, color, weight="BOLD"))
                .arrange(DOWN, buff=0.12).next_to(numerals[k], DOWN, buff=0.25),
            )
            row.notes[k].set_color(color)
            numerals[k].set_color(color)
            self.play(FadeIn(marks), run_time=0.4)
            self.say(caption)
            add_sequence_sound(self, list(TRIADS[picks[k]]), note_duration=0.6)
            self.wait(1.8)
            add_pitches_sound(self, list(TRIADS[picks[k]]), duration=1.6)
            self.wait(1.6)
            self.settle(0.4)

        thirds(0, "maj3", "min3", KIND_COLOR["major"], "major")

        # {[3]} Checkpoint: ii — minor third below, major third above
        thirds(1, "min3", "maj3", KIND_COLOR["minor"], "minor")

        # {[4]} Checkpoint: vii° — two minor thirds, a diminished fifth
        thirds(2, "min3", "min3", KIND_COLOR["diminished"], "dim")
        self.clear_stage()

        # {[5]} Checkpoint: all seven, coloured by kind, heard by group
        full = triad_row(TRIADS)
        labels = full.labels_under(list(NUMERALS), size=40)
        self.play(FadeIn(full), FadeIn(labels), run_time=0.5)
        self.say("groups")
        for kind in ("major", "minor", "diminished"):
            members = [i for i in range(7) if KIND[i] == kind]
            for i in members:
                full.notes[i].set_color(KIND_COLOR[kind])
                labels[i].set_color(KIND_COLOR[kind])
                add_pitches_sound(self, list(TRIADS[i]), duration=0.9)
                self.wait(0.9)
            self.wait(0.3)
        self.settle(0.4)

        # {[6]} Checkpoint: the case of the numeral shows the kind
        self.play(*(labels[i].animate.scale(1.25) for i in range(7)), run_time=0.4)
        self.caption("case", extra=0.5)

        # {[7]} Checkpoint: remember
        self.remember()


class CallThemByDegree(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I, IV and V are built alike
        self.title(tag=True)
        picks = (0, 3, 4)
        row = triad_row([TRIADS[i] for i in picks], staff_space=0.42, spacing_ss=10.0, y=0.9)
        numerals = row.labels_under([NUMERALS[i] for i in picks], size=44)
        names = VGroup(*(
            words(self.t(k), LABEL_SIZE, HIGHLIGHT).next_to(numerals[n], DOWN, buff=0.3)
            for n, k in enumerate(("tonic", "subdominant", "dominant"))
        ))
        self.play(FadeIn(row), FadeIn(numerals), run_time=0.5)
        self.say("alike")
        for k, i in enumerate(picks):
            row.notes[k].set_color(BLUE)
            add_pitches_sound(self, list(TRIADS[i]), duration=1.0)
            self.wait(1.1)
        self.settle(0.3)

        # {[2]} Checkpoint: not "F major" — that is the name of a key
        wrong = words(self.t("f-major"), LABEL_SIZE, RED).next_to(numerals[1], DOWN, buff=0.3)
        strike = Line(wrong.get_left() + np.array([-0.1, 0, 0]), wrong.get_right() + np.array([0.1, 0, 0])).set_stroke(RED, width=5)
        self.play(FadeIn(wrong), run_time=0.4)
        add_pitches_sound(self, list(TRIADS[3]), duration=1.5)
        self.say("not")
        self.wait(1.5)
        self.play(FadeIn(strike), run_time=0.3)
        self.settle(0.4)

        # {[3]} Checkpoint: call it by its degree — IV, the subdominant
        numerals[1].set_color(HIGHLIGHT)
        self.play(FadeOut(VGroup(wrong, strike)), FadeIn(names[1]), numerals[1].animate.scale(1.2), run_time=0.5)
        add_pitches_sound(self, list(TRIADS[3]), duration=1.5)
        self.caption("degree")

        # {[4]} Checkpoint: likewise V the dominant, I the tonic
        numerals[0].set_color(HIGHLIGHT)
        numerals[2].set_color(HIGHLIGHT)
        self.play(FadeIn(names[2]), FadeIn(names[0]), run_time=0.4)
        self.say("others")
        for i in (4, 0):
            add_pitches_sound(self, list(TRIADS[i]), duration=1.3)
            self.wait(1.4)
        self.settle(0.5)

        # {[5]} Checkpoint: remember
        self.remember()


class FourVoices(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; one chord, four voices
        self.title(tag=True)
        staff = ChordStaff([I_OPEN], width=8.0, center=(-1.8, 0.5))
        self.play(FadeIn(staff.frame), run_time=0.4)
        colors = {"soprano": HIGHLIGHT, "alto": BLUE, "tenor": GREEN, "bass": RED}
        self.say("voices")
        names = VGroup()
        for voice in ("soprano", "alto", "tenor", "bass"):
            mob = staff.voice(0, voice).set_color(colors[voice])
            # a legend right of the staves, level with its notehead: never on staff lines
            name = words(self.t(voice), LABEL_SIZE, colors[voice])
            name.move_to(np.array([staff.frame.get_right()[0] + 0.4 + name.get_width() / 2, mob[0].get_center()[1], 0.0]))
            names.add(name)
            self.play(FadeIn(mob, shift=DOWN * 0.1), FadeIn(name), run_time=0.35)
            add_pitches_sound(self, [I_OPEN[("bass", "tenor", "alto", "soprano").index(voice)]], duration=0.9)
            self.wait(0.8)
        self.settle(0.4)

        # {[2]} Checkpoint: two staves — S and A above, T and B below
        upper = VGroup(names[0], names[1], staff.voice(0, "soprano"), staff.voice(0, "alto"))
        lower = VGroup(names[2], names[3], staff.voice(0, "tenor"), staff.voice(0, "bass"))
        self.say("staves")
        for group in (upper, lower):
            self.play(group.animate.scale(1.12), run_time=0.3)
            self.wait(0.9)
            self.play(group.animate.scale(1 / 1.12), run_time=0.3)
        self.settle(0.4)

        # {[3]} Checkpoint: four voices, one chord
        self.say("sound")
        add_pitches_sound(self, list(I_OPEN), duration=2.5)
        self.wait(2.6)
        self.settle(0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class DoubleTheRoot(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; three tones, four voices
        self.title(tag=True)
        first = ChordStaff([I_OPEN])
        self.play(FadeIn(first), run_time=0.5)
        add_pitches_sound(self, list(I_OPEN), duration=1.8)
        self.caption("three")
        self.clear_stage()

        # {[2]} Checkpoint: the overtones of C — C four times, G twice, E once
        letter_colors = {"C": HIGHLIGHT, "G": BLUE, "E": GREEN}
        letters = VGroup(*(
            words(letter, 64, letter_colors.get(letter, MUTED), weight="BOLD") for letter in OVERTONE_LETTERS
        )).arrange(RIGHT, buff=0.75).move_to(np.array([0.0, 0.3, 0.0]))
        numbers = VGroup(*(
            words(str(n + 1), SMALL_SIZE, MUTED).next_to(letter, np.array([0, 1.0, 0]), buff=0.35)
            for n, letter in enumerate(letters)
        ))
        self.play(FadeIn(letters, lag_ratio=0.1), FadeIn(numbers, lag_ratio=0.1), run_time=1.0)
        self.say("series")
        sounding = [n for n, p in enumerate(OVERTONE_PITCHES) if p]
        add_sequence_sound(self, [OVERTONE_PITCHES[n] for n in sounding], note_duration=0.6)
        for n in sounding:
            self.play(letters[n].animate.scale(1.25), run_time=0.3)
            self.play(letters[n].animate.scale(1 / 1.25), run_time=0.3)
        self.settle(0.6)
        self.clear_stage()

        # {[3]} Checkpoint: double the root first, then the fifth, the third last
        staff = ChordStaff([I_OPEN, I_FIFTH_DOUBLED, I_THIRD_DOUBLED])
        self.play(FadeIn(staff.frame), run_time=0.4)
        verdicts = (("first", GREEN, ("bass", "soprano"), "root"),
                    ("second", BLUE, ("tenor", "soprano"), "fifth"),
                    ("last", ORANGE, ("alto", "soprano"), "third"))
        for i, (verdict, color, doubled, caption) in enumerate(verdicts):
            self.play(FadeIn(staff.chord(i)), run_time=0.4)
            for voice in doubled:
                staff.voice(i, voice).set_color(color)
            label = staff.above(i, self.t(verdict), color=color)
            self.play(FadeIn(label), run_time=0.3)
            add_pitches_sound(self, list(staff.chords[i]), duration=1.6)
            self.caption(caption)

        # {[4]} Checkpoint: for now — always the root
        self.say("for-now")
        play_chords(self, staff, order=[0], seconds=1.8, last=2.0, color=GREEN, keep=True)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class CloseAndOpen(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; close position — nothing fits between
        self.title(tag=True)
        staff = ChordStaff([I_CLOSE, I_OPEN, I_TOO_WIDE, I_BASS_FAR])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), run_time=0.5)
        marks = VGroup(
            staff.interval(0, "tenor", "alto", None, color=GREEN, side=-1),
            staff.interval(0, "alto", "soprano", None, color=GREEN),
        )
        self.play(FadeIn(marks), run_time=0.4)
        add_pitches_sound(self, list(I_CLOSE), duration=1.6)
        self.caption("close")
        self.caption("nothing-fits")

        # {[2]} Checkpoint: open position — a chord tone would fit
        self.play(FadeIn(staff.chord(1)), run_time=0.4)
        ghosts = VGroup(
            staff.note_between(1, "tenor", "C4", frac=0.3, color=MUTED, duration="whole"),
            staff.note_between(1, "alto", "G4", frac=0.3, color=MUTED, duration="whole"),
        )
        self.play(FadeIn(ghosts), run_time=0.4)
        add_pitches_sound(self, list(I_OPEN), duration=1.6)
        self.caption("open", extra=0.5)

        # {[3]} Checkpoint: too wide — alto and soprano more than an octave
        self.play(FadeIn(staff.chord(2)), run_time=0.4)
        staff.voice(2, "alto").set_color(RED)
        staff.voice(2, "soprano").set_color(RED)
        wide = staff.interval(2, "alto", "soprano", None, color=RED)
        label = staff.above(2, self.t("wide-label"), color=RED, size=28)
        self.play(FadeIn(wide), FadeIn(label), run_time=0.4)
        add_pitches_sound(self, list(I_TOO_WIDE), duration=1.6)
        self.caption("too-wide", extra=0.4)

        # {[4]} Checkpoint: the bass may stand farther off
        self.play(FadeIn(staff.chord(3)), run_time=0.4)
        far = staff.interval(3, "bass", "tenor", None, color=GREEN)
        self.play(FadeIn(far), run_time=0.4)
        add_pitches_sound(self, list(I_BASS_FAR), duration=1.6)
        self.caption("bass", extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class ThreePositions(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; octave, fifth and third position
        self.title(tag=True)
        staff = ChordStaff([I_OCTAVE_POS, I_FIFTH_POS, I_THIRD_POS])
        self.play(FadeIn(staff.frame), run_time=0.4)
        for i, (figure, key) in enumerate((("8", "octave"), ("5", "fifth"), ("3", "third"))):
            self.play(FadeIn(staff.chord(i)), run_time=0.4)
            staff.voice(i, "soprano").set_color(HIGHLIGHT)
            mark = staff.above(i, figure, size=48, color=HIGHLIGHT)
            self.play(FadeIn(mark, scale=1.3), run_time=0.3)
            add_pitches_sound(self, list(staff.chords[i]), duration=1.6)
            self.caption(key)

        # {[2]} Checkpoint: the same chord three times — only the top changes
        self.say("same")
        play_chords(self, staff, seconds=1.3, last=1.6)
        self.settle(0.3)

        # {[3]} Checkpoint: the soprano is the tune — C, G, E
        self.say("melody")
        play_voice(self, staff, "soprano", seconds=0.9)
        self.settle(0.5)

        # {[4]} Checkpoint: remember
        self.remember()
