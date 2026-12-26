"""Module 16 lessons: the chorale (the melody comes first) and the closes —
after the 1922 Harmonielehre, sections "Choral-Harmonisierung" (pp.
342–366) and "Schlüsse" (pp. 366–371) of the chapter on modulation into
the farther circles of fifths.

The chorale lessons all work on ONE verse end of the book's own chorale
melody (ex. 214, p. 350, B-flat major): D – E-flat – C – B-flat under a
fermata. The closes lessons use C major.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against the
course's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/16-chorale/scenes.py TheMelodyIsGiven -w -l
"""

import numpy as np
from manimlib import DOWN, FadeIn, FadeOut, VGroup

from theoria.audio import add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.glyphs import SmuflGlyph
from theoria.notation.lesson import LessonScene
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part chord the videos show (bass, tenor, alto, soprano) ---

# B-flat major: the end of the first verse of ex. 214 — D, E-flat, C, B-flat
# (fermata). The book's candidates: D = I, vi or iii; E-flat = IV or ii;
# C = V; the close B-flat = I (or IV, vi).
VERSE_I = ("B-2", "B-3", "F4", "D5")
VERSE_VI = ("G3", "B-3", "G4", "D5")
VERSE_IV = ("E-3", "B-3", "G4", "E-5")
VERSE_V = ("F3", "A3", "F4", "C5")
VERSE_END = ("B-3", "D4", "F4", "B-4")
# one melody tone, D: third of I, fifth of vi, root of iii
D_AS_VI = ("G2", "B-3", "G4", "D5")
D_AS_III = ("D3", "A3", "F4", "D5")
# the close tone B-flat: root of I, fifth of IV, third of vi
CLOSE_I = ("B-2", "D4", "F4", "B-4")
CLOSE_IV = ("E-3", "E-4", "G4", "B-4")
CLOSE_VI = ("G3", "D4", "G4", "B-4")
# B-flat under the dominant's F-A-C: the clash the melody refuses
REFUSED_V = ("F3", "C4", "A4", "B-4")

# C major: the closes
I_C = ("C3", "E4", "G4", "C5")
IV_C = ("F3", "F4", "A4", "C5")
II_C = ("D3", "D4", "F4", "A4")
VI_C = ("A3", "C4", "E4", "A4")
V_C = ("G3", "D4", "G4", "B4")
V7_C = ("G3", "F4", "G4", "B4")  # the seventh F prepared in IV's tenor
II6_C = ("F3", "D4", "A4", "D5")
IV_MINOR_C = ("F3", "F4", "A-4", "C5")  # A-flat borrowed from C minor

CHORD_EXAMPLES = {
    # TheMelodyIsGiven, BackToFront (one hidden octave between the outer
    # voices, I to IV: a warning — Schoenberg allows hidden octaves, p. 87)
    "verse-end": {"key": "B-", "chords": [("I", VERSE_I), ("IV", VERSE_IV), ("V", VERSE_V), ("I", VERSE_END)]},
    "verse-end-vi": {"key": "B-", "chords": [("vi", VERSE_VI), ("IV", VERSE_IV), ("V", VERSE_V), ("I", VERSE_END)]},
    # OneToneThreeChords
    "one-tone": {"key": "B-", "connect": False, "chords": [("I", VERSE_I), ("vi", D_AS_VI), ("iii", D_AS_III)]},
    # ChooseTheClose
    "close-options": {"key": "B-", "connect": False, "chords": [("I", CLOSE_I), ("IV", CLOSE_IV), ("vi", CLOSE_VI)]},
    # ThePlagalClose: the clash is deliberate (B-flat is no tone of V); the
    # checker has no rule for a melody tone outside its chord
    "refused-v": {"key": "B-", "connect": False, "chords": [("V", REFUSED_V)]},
    "plagal": {"key": "B-", "chords": [("IV", CLOSE_IV), ("I", CLOSE_I)]},
    # TheAuthenticClose
    "authentic-iv": {"key": "C", "chords": [("IV", IV_C), ("V", V_C), ("I", I_C)]},
    "authentic-ii": {"key": "C", "chords": [("ii", II_C), ("V", V_C), ("I", I_C)]},
    "authentic-vi": {"key": "C", "chords": [("vi", VI_C), ("V", V_C), ("I", I_C)]},
    # OneCloseManyDresses
    "dress-seventh": {"key": "C", "chords": [("IV", IV_C), ("V7", V7_C), ("I", I_C)]},
    "dress-inversion": {"key": "C", "chords": [("ii6", II6_C), ("V", V_C), ("I", I_C)]},
    "dress-borrowed": {"key": "C", "chords": [("iv", IV_MINOR_C), ("V", V_C), ("I", I_C)]},
    # LighterCloses
    "half-close": {"key": "C", "chords": [("I", I_C), ("IV", IV_C), ("V", V_C)]},
    "deceptive-close": {"key": "C", "chords": [("IV", IV_C), ("V", V_C), ("vi", VI_C)]},
}

SECONDS = 1.3  # one chord


# ---------------------------------------------------------------------------
# local helpers


def lower(staff: ChordStaff, i: int) -> VGroup:
    """Bass, tenor and alto of chord i — the voices the pupil adds."""
    return VGroup(*(staff.voice(i, v) for v in ("bass", "tenor", "alto")))


def sopranos(staff: ChordStaff) -> VGroup:
    return VGroup(*(staff.voice(i, "soprano") for i in range(len(staff.chords))))


def fermata(staff: ChordStaff, i: int, color=INK) -> SmuflGlyph:
    """A fermata over chord i's soprano — the verse end (Haltung) — kept
    under the title-tag band."""
    glyph = SmuflGlyph("fermataAbove", staff_space=staff.staff_space * 1.2, color=color)
    head = staff.voice(i, "soprano")
    top = max(head.get_top()[1], staff.staves["treble"].get_top()[1])
    y = min(top + 0.2 + glyph.get_height() / 2, 3.3 - glyph.get_height() / 2)
    return glyph.move_to(np.array([staff.x(i), y, 0.0]))


def twin(staff: ChordStaff, chords, key: str) -> ChordStaff:
    """The same system with other chords, laid exactly over `staff` (fit()
    centres by the notes' range, so a twin is re-aligned by its frame) —
    for swapping one chord in place."""
    other = ChordStaff(chords, key=key)
    other.shift(staff.frame[0].get_center() - other.frame[0].get_center())
    return other


def swap(scene, old: ChordStaff, new: ChordStaff, changed, color=HIGHLIGHT, run_time: float = 0.5):
    """Replace `old` by its aligned twin `new`: the unchanged chords look
    identical, the `changed` ones fade over (lit in `color`)."""
    going = [old.chord(i) for i in changed]
    scene.remove(old)
    scene.add(new.frame, *(new.chord(i) for i in range(len(new.chords)) if i not in changed), *going)
    for i in changed:
        new.light(i, color)
    scene.play(*(FadeOut(g) for g in going), *(FadeIn(new.chord(i)) for i in changed), run_time=run_time)


def question_marks(staff: ChordStaff) -> VGroup:
    return VGroup(*(staff.numeral(i, "?", color=MUTED) for i in range(len(staff.chords))))


# ---------------------------------------------------------------------------


class TheMelodyIsGiven(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the given melody alone, with its fermata
        self.title(tag=True)
        staff = ChordStaff([VERSE_I, VERSE_IV, VERSE_V, VERSE_END], key="B-")
        hold = fermata(staff, 3)
        self.play(FadeIn(staff.frame), FadeIn(sopranos(staff)), FadeIn(hold), run_time=0.6)
        self.say("given")
        play_voice(self, staff, "soprano", seconds=0.9)
        self.settle()

        # {[2]} Checkpoint: the task — a chord under every melody note
        marks = question_marks(staff)
        self.play(FadeIn(marks), run_time=0.4)
        self.caption("task")

        # {[3]} Checkpoint: one setting, chord by chord, then heard whole
        numerals = staff.numerals(["I", "IV", "V", "I"])
        self.caption("setting", wait=False)
        for i in range(4):
            self.play(FadeIn(lower(staff, i), shift=DOWN * 0.1), FadeOut(marks[i]), FadeIn(numerals[i]), run_time=0.45)
            add_pitches_sound(self, staff.pitches(i), duration=0.9)
            self.wait(0.6)
        self.say("hear")
        play_chords(self, staff, seconds=SECONDS, last=2.2)
        self.settle()

        # {[4]} Checkpoint: Schoenberg — invent with the harmony
        sopranos(staff).set_color(BLUE)
        self.caption("invent", extra=0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class OneToneThreeChords(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; one melody tone, D, three times
        self.title(tag=True)
        staff = ChordStaff([VERSE_I, D_AS_VI, D_AS_III], key="B-", width=11.0)
        sopranos(staff).set_color(HIGHLIGHT)
        self.play(FadeIn(staff.frame), FadeIn(sopranos(staff)), run_time=0.5)
        self.caption("tone")

        # {[2]} Checkpoint: D as the third of I, the fifth of vi, the root of iii
        labels = VGroup()
        for i, (numeral, label, key) in enumerate((("I", "third", "as-third"), ("vi", "fifth", "as-fifth"),
                                                    ("iii", "root", "as-root"))):
            tag = staff.above(i, self.t(label), color=HIGHLIGHT)
            labels.add(tag)
            self.play(FadeIn(lower(staff, i), shift=DOWN * 0.1), FadeIn(staff.numeral(i, numeral)), FadeIn(tag),
                      run_time=0.45)
            self.say(key)
            add_pitches_sound(self, staff.pitches(i), duration=1.6)
            self.wait(1.8)
            self.settle(0.2)

        # {[3]} Checkpoint: chorale tones lean to root and fifth
        labels[0].set_color(MUTED)
        labels[1].set_color(GREEN)
        labels[2].set_color(GREEN)
        self.say("lean")
        play_chords(self, staff, order=[1, 2], seconds=1.4, last=1.8, color=GREEN)
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class ChooseTheClose(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the verse end under its fermata
        self.title(tag=True)
        verse = ChordStaff([VERSE_I, VERSE_IV, VERSE_V, VERSE_END], key="B-")
        hold = fermata(verse, 3, color=HIGHLIGHT)
        verse.voice(3, "soprano").set_color(HIGHLIGHT)
        self.play(FadeIn(verse.frame), FadeIn(sopranos(verse)), FadeIn(hold), run_time=0.5)
        self.say("fermata")
        play_voice(self, verse, "soprano", seconds=0.8)
        verse.voice(3, "soprano").set_color(HIGHLIGHT)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: three chords can carry the closing B-flat
        staff = ChordStaff([CLOSE_I, CLOSE_IV, CLOSE_VI], key="B-", width=11.0)
        sopranos(staff).set_color(HIGHLIGHT)
        numerals = staff.numerals(["I", "IV", "vi"])
        self.play(FadeIn(staff.frame), FadeIn(sopranos(staff)), run_time=0.4)
        self.say("options")
        for i in range(3):
            self.play(FadeIn(lower(staff, i), shift=DOWN * 0.1), FadeIn(numerals[i]), run_time=0.4)
            add_pitches_sound(self, staff.pitches(i), duration=1.3)
            self.wait(1.3)
        self.settle()

        # {[3]} Checkpoint: the order of preference — the tonic first
        staff.light(0, GREEN)
        numerals[0].set_color(GREEN)
        for i in (1, 2):
            staff.light(i, MUTED)
            numerals[i].set_color(MUTED)
        first = staff.above(0, self.t("first"), color=GREEN)
        self.play(FadeIn(first), run_time=0.3)
        self.say("prefer")
        add_pitches_sound(self, staff.pitches(0), duration=2.0)
        self.settle(0.4)
        self.caption("order", extra=0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class BackToFront(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the close is decided — I
        self.title(tag=True)
        staff = ChordStaff([VERSE_I, VERSE_IV, VERSE_V, VERSE_END], key="B-")
        hold = fermata(staff, 3)
        marks = question_marks(staff)
        self.play(FadeIn(staff.frame), FadeIn(sopranos(staff)), FadeIn(hold), FadeIn(marks), run_time=0.5)
        numerals = staff.numerals(["I", "IV", "V", "I"])

        def settle_chord(i, key, color=HIGHLIGHT):
            staff.light(i, color)
            self.play(FadeIn(lower(staff, i), shift=DOWN * 0.1), FadeOut(marks[i]), FadeIn(numerals[i]),
                      run_time=0.45)
            self.say(key)
            play_chords(self, staff, order=list(range(i, 4)), seconds=1.0, last=1.4, color=color)
            staff.restore(i)
            self.settle()

        settle_chord(3, "close", GREEN)

        # {[2]} Checkpoint: backwards — C takes V, the cadence's dominant
        settle_chord(2, "before")

        # {[3]} Checkpoint: E-flat takes IV, which leads into V
        settle_chord(1, "eflat")

        # {[4]} Checkpoint: D takes I — and the whole verse end is heard
        settle_chord(0, "first")

        # {[5]} Checkpoint: a second setting — vi instead of I
        other = twin(staff, [VERSE_VI, VERSE_IV, VERSE_V, VERSE_END], "B-")
        vi = other.numeral(0, "vi", color=BLUE)
        swap(self, staff, other, [0], color=BLUE)
        self.play(FadeOut(numerals[0]), FadeIn(vi), run_time=0.3)
        self.say("again")
        play_chords(self, other, seconds=SECONDS, last=2.0, color=BLUE)
        self.settle()

        # {[6]} Checkpoint: remember
        self.remember()


class ThePlagalClose(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a verse ending B-flat, B-flat — the close is I
        self.title(tag=True)
        staff = ChordStaff([CLOSE_IV, CLOSE_I], key="B-", width=9.5)
        hold = fermata(staff, 1)
        self.play(FadeIn(staff.frame), FadeIn(sopranos(staff)), FadeIn(hold), FadeIn(lower(staff, 1)),
                  FadeIn(staff.numeral(1, "I")), run_time=0.5)
        sopranos(staff).set_color(HIGHLIGHT)
        self.caption("verse")

        # {[2]} Checkpoint: wrong — V under B-flat clashes
        wrong = twin(staff, [REFUSED_V, CLOSE_I], "B-")
        # the clash is a second (A against B-flat): show the twin's soprano,
        # stepped aside as a second must be, instead of the plain one
        bad = VGroup(lower(wrong, 0).set_color(RED), wrong.voice(0, "soprano").set_color(HIGHLIGHT),
                     wrong.numeral(0, "V", color=RED))
        plain = staff.voice(0, "soprano")
        self.play(FadeOut(plain), FadeIn(bad), run_time=0.4)
        self.say("no-v", color=RED)
        add_pitches_sound(self, list(REFUSED_V), duration=2.0)
        self.wait(2.2)
        self.settle()

        # {[3]} Checkpoint: right — IV carries B-flat as its fifth
        good = VGroup(lower(staff, 0).set_color(GREEN), staff.numeral(0, "IV", color=GREEN))
        self.play(FadeOut(bad), FadeIn(plain), FadeIn(good), run_time=0.4)
        self.say("iv")
        play_chords(self, staff, seconds=1.5, last=2.2)
        self.settle()

        # {[4]} Checkpoint: the plagal close — often a necessity in chorales
        self.say("plagal")
        play_chords(self, staff, seconds=1.5, last=2.4, color=BLUE)
        self.settle(0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class TheAuthenticClose(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; IV, V, I — the authentic close
        self.title(tag=True)
        staff = ChordStaff([IV_C, V_C, I_C], width=10.5)
        names = staff.numerals(["IV", "V", "I"])
        self.play(FadeIn(staff), FadeIn(names), run_time=0.5)
        fall = staff.arrow(1, 2, "bass", color=BLUE)
        self.play(FadeIn(fall), run_time=0.3)
        self.say("a")
        play_chords(self, staff, seconds=SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: ii stands in for IV
        ii = twin(staff, [II_C, V_C, I_C], "C")
        label = ii.numeral(0, "ii", color=HIGHLIGHT)
        swap(self, staff, ii, [0])
        self.play(FadeOut(names[0]), FadeIn(label), run_time=0.3)
        self.say("ii")
        play_chords(self, ii, seconds=SECONDS, last=2.0)
        self.settle()

        # {[3]} Checkpoint: even vi–V–I counts here
        vi = twin(ii, [VI_C, V_C, I_C], "C")
        label_vi = vi.numeral(0, "vi", color=HIGHLIGHT)
        swap(self, ii, vi, [0])
        self.play(FadeOut(label), FadeIn(label_vi), run_time=0.3)
        self.say("vi")
        play_chords(self, vi, seconds=SECONDS, last=2.0)
        self.settle()

        # {[4]} Checkpoint: the most complete close — for real endings
        vi.light(2, GREEN)
        names[2].set_color(GREEN)
        self.caption("perfect", extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class OneCloseManyDresses(LessonScene):
    def dress(self, old, chords, changed, key, labels, mark_voice=None):
        """Swap the `changed` chords for their new dress, name them
        (a label is a numeral or (numeral, figures)) and play the close;
        `mark_voice` draws that voice's line through the changed chord
        (held in, then falling)."""
        new = twin(old, chords, "C")
        marks = VGroup()
        for i in changed:
            text, figures = (labels[i], None) if isinstance(labels[i], str) else labels[i]
            marks.add(new.numeral(i, text, figures=figures, color=HIGHLIGHT))
        if mark_voice is not None:
            i = changed[0]
            marks.add(new.connect(i - 1, i, mark_voice, color=BLUE), new.arrow(i, i + 1, mark_voice, color=BLUE))
        swap(self, old, new, changed)
        self.play(FadeIn(marks), run_time=0.3)
        self.say(key)
        play_chords(self, new, seconds=SECONDS, last=2.0)
        self.settle()
        return new, marks

    def construct(self):
        # {[1]} Checkpoint: title; the plain close IV, V, I
        self.title(tag=True)
        staff = ChordStaff([IV_C, V_C, I_C], width=10.5)
        names = staff.numerals(["IV", "V", "I"])
        self.play(FadeIn(staff), FadeIn(names), run_time=0.5)
        self.say("plain")
        play_chords(self, staff, seconds=SECONDS, last=2.0)
        self.settle()

        # {[2]} Checkpoint: a seventh on V — F prepared in IV, falling to E
        self.play(FadeOut(names[1]), run_time=0.2)
        seventh, marks = self.dress(staff, [IV_C, V7_C, I_C], [1], "seventh", ["IV", ("V", "7"), "I"],
                                    mark_voice="tenor")
        self.play(FadeOut(marks), FadeIn(names[1]), run_time=0.3)
        back = twin(seventh, [IV_C, V_C, I_C], "C")
        swap(self, seventh, back, [1], color=INK, run_time=0.3)

        # {[3]} Checkpoint: an inversion — ii6 for IV, the bass still on F
        self.play(FadeOut(names[0]), run_time=0.2)
        inverted, marks = self.dress(back, [II6_C, V_C, I_C], [0], "inversion", [("ii", "6"), "V", "I"])
        self.play(FadeOut(marks), run_time=0.2)

        # {[4]} Checkpoint: a borrowed tone — iv, A-flat from C minor
        borrowed, marks = self.dress(inverted, [IV_MINOR_C, V_C, I_C], [0], "borrowed", ["iv", "V", "I"])

        # {[5]} Checkpoint: new colour, same job
        self.caption("same", extra=0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class LighterCloses(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I, IV, V — the half close stops on V
        self.title(tag=True)
        staff = ChordStaff([I_C, IV_C, V_C], width=10.5)
        names = staff.numerals(["I", "IV", "V"])
        self.play(FadeIn(staff), FadeIn(names), run_time=0.5)
        staff.light(2, BLUE)
        names[2].set_color(BLUE)
        self.say("half")
        play_chords(self, staff, seconds=SECONDS, last=2.4, color=BLUE)
        self.settle()
        self.caption("comma")
        self.clear_stage()

        # {[2]} Checkpoint: IV, V, vi — the deceptive close
        staff = ChordStaff([IV_C, V_C, VI_C], width=10.5)
        names = staff.numerals(["IV", "V", "vi"])
        names[2].set_color(HIGHLIGHT)
        self.play(FadeIn(staff), FadeIn(names), run_time=0.5)
        staff.light(2, HIGHLIGHT)
        self.say("deceptive")
        play_chords(self, staff, seconds=SECONDS, last=2.4)
        self.settle()

        # {[3]} Checkpoint: few full stops — lighter closes in the middle
        self.caption("few", extra=0.4)

        # {[4]} Checkpoint: remember
        self.remember()
