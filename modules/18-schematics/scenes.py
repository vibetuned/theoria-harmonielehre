"""Module 18 lessons (Harmonielehre ch. XIX, "Einige Nachträge und
schematische Darstellungen", pp. 422–466): one short lesson per idea, in
the order of the chapter's eight sections — alterations and the altered
tone's drive, shortening, the connection table, one diminished seventh
over four basses, the turning chord, the freed six-four, fluctuating
tonality, and the chromatic scale as basis.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules by tests/test_scene_examples.py. Book examples
(examples/*.musicxml, OMR from the PD 1922 scan) are engraved one slice
at a time, big; they are five-part or schematic and are not run through
the four-part checker.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/18-schematics/scenes.py TheAlterations -w -l
"""

import re
from pathlib import Path

import numpy as np
from manimlib import UP, Arrow, FadeIn, FadeOut, Line, RoundedRectangle, VGroup

from theoria.audio import add_events_sound, add_pitches_sound, add_sequence_sound
from theoria.core.examples import example_events, example_measures, load_example
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import (
    STAGE_BOTTOM,
    STAGE_TOP_TAGGED,
    Keyboard,
    LessonScene,
    NoteRow,
    bold,
    visible_parts,
    words,
)
from theoria.notation.score import EngravedScore
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, ORANGE

EXAMPLES = Path(__file__).parent / "examples"

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---

# AlteredTonesLead: the altered-dominant generator's prototypes (ex. 287/288
# doctrine) — the raised fifth rises into a doubled third, the lowered falls
V7_SHARP5 = ("G2", "B3", "F4", "D#5")
I_AFTER_SHARP5 = ("C3", "C4", "E4", "E5")
V7_FLAT5 = ("G2", "B3", "F4", "D-5")
I_AFTER_FLAT5 = ("C3", "C4", "E4", "C5")

# TheShortcut: the full road IV-ii-V-I and the shortened IV-V-I (realizer
# voicings; the short road needs its own V — the full road's V would move
# in parallels with IV), and the plagal close as IV-(V)-I
IV_ROAD = ("F3", "F4", "A4", "C5")
II_ROAD = ("D3", "F4", "A4", "D5")
V_ROAD = ("G3", "G4", "B4", "D5")
I_ROAD = ("C4", "G4", "C5", "E5")
V_SHORT = ("G3", "D4", "G4", "B4")
I_SHORT = ("C3", "E4", "G4", "C5")

# TheTurningChord: G-B-D-F home in C, and the same keys spelled G-B-D-E#
# as the German sixth of B minor (the turning-chord drill, ex. 310)
I_TURN = ("C3", "G3", "E4", "C5")
IV_TURN = ("F3", "A3", "F4", "C5")
V7_TURN = ("G3", "D4", "F4", "B4")
I_HOME = ("C3", "C4", "E4", "C5")
GER_B = ("G3", "D4", "E#4", "B4")
I64_B = ("F#3", "D4", "F#4", "B4")
V_B = ("F#3", "C#4", "F#4", "A#4")
I_B = ("B2", "D4", "F#4", "B4")

# TheFreeSixFour: the school six-four (bass held into V) and the free one
# (the bass walks through the triad and leaps out to the root)
IV_SCHOOL = ("F3", "F4", "A4", "C5")
I64_SCHOOL = ("G3", "E4", "G4", "C5")
V_SCHOOL = ("G3", "D4", "G4", "B4")
I_SCHOOL = ("C3", "E4", "G4", "C5")
I_ROOT = ("C3", "E4", "G4", "C5")
I_SIXTH = ("E3", "E4", "G4", "C5")
I_SIXFOUR = ("G3", "E4", "G4", "C5")

# FluctuatingTonality: D-flat-F-A-flat, the Neapolitan sixth of C and the
# tonic (first inversion) of D-flat
I_C = ("C3", "E4", "G4", "C5")
HINGE = ("F3", "F4", "A-4", "D-5")
V_C = ("G3", "D4", "G4", "B4")
V_DFLAT = ("A-3", "E-4", "A-4", "C5")
I_DFLAT = ("D-3", "F4", "A-4", "D-5")

CHORD_EXAMPLES = {
    # AlteredTonesLead ("V7♯5" is not parsed as a seventh label: crossing,
    # parallels, leading-tone doubling and leaps are still checked)
    "raised-fifth": {"key": "C", "chords": [("V7♯5", V7_SHARP5), ("I", I_AFTER_SHARP5)]},
    "lowered-fifth": {"key": "C", "chords": [("V7♭5", V7_FLAT5), ("I", I_AFTER_FLAT5)]},
    # TheShortcut
    "full-road": {"key": "C", "chords": [("IV", IV_ROAD), ("ii", II_ROAD), ("V", V_ROAD), ("I", I_ROAD)]},
    "short-road": {"key": "C", "chords": [("IV", IV_ROAD), ("V", V_SHORT), ("I", I_SHORT)]},
    "plagal": {"key": "C", "chords": [("IV", IV_ROAD), ("I", I_SHORT)]},
    # TheTurningChord: home in C; the turned road in B minor from the
    # German sixth on (SCH-AUG6 rules); the seam IV -> German in C ("Ger" is
    # unparsed, so only the voice leading is checked there)
    "home-road": {"key": "C", "chords": [("I", I_TURN), ("IV", IV_TURN), ("V7", V7_TURN), ("I", I_HOME)]},
    "turned-road": {"key": "b", "chords": [("aug6/5", GER_B), ("i6/4", I64_B), ("V", V_B), ("i", I_B)]},
    "turning-seam": {"key": "C", "chords": [("I", I_TURN), ("IV", IV_TURN), ("Ger", GER_B)]},
    # TheFreeSixFour: the school form is clean; the free form exists to break
    # the pupil's six-four conventions (approached by leap, left by leap) —
    # the licence the book reads in Brahms's "Botschaft" (p. 458)
    "school-six-four": {"key": "C", "chords": [
        ("IV", IV_SCHOOL), ("I6/4", I64_SCHOOL), ("V", V_SCHOOL), ("I", I_SCHOOL)]},
    "free-six-four": {"key": "C", "chords": [
        ("I", I_ROOT), ("I6", I_SIXTH), ("I6/4", I_SIXFOUR), ("I", I_ROOT)],
        "expect": {"SCH-64-PREP", "SCH-64-NEXT"}},
    # FluctuatingTonality
    "neapolitan-in-c": {"key": "C", "chords": [("I", I_C), ("♭II6", HINGE), ("V", V_C), ("I", I_C)]},
    "tonic-in-d-flat": {"key": "D-", "chords": [("I6", HINGE), ("V", V_DFLAT), ("I", I_DFLAT)]},
}

SECONDS = 1.3  # one chord




# ---------------------------------------------------------------------------
# local helpers (kit gaps: book examples need the OMR part name hidden and
# sliced measures renumbered, and must be sized by what is drawn — engraved()
# sizes Verovio's whole page, margins included, so a short grand-staff slice
# came out tiny; five-part engravings need their bass notes addressed; a
# system with two analysis rows needs room below)


def book_example(name: str, first: int | None = None, last: int | None = None) -> str:
    """A book example's MusicXML (a measure slice), ready to engrave: no
    'Piano' part name, measures renumbered from 1 (no stray bar numbers)."""
    xml = load_example(EXAMPLES / f"{name}.musicxml")
    if first is not None:
        xml = example_measures(xml, first, last)
    xml = re.sub(r"<part-name[^>]*>[^<]*</part-name>", '<part-name print-object="no"></part-name>', xml)
    xml = re.sub(r"<part-abbreviation[^>]*>[^<]*</part-abbreviation>", "", xml)
    numbers = iter(range(1, 1000))
    return re.sub(r'(<measure\b[^>]*?\bnumber=")[^"]*(")', lambda m: f"{m.group(1)}{next(numbers)}{m.group(2)}", xml)


def drawn_box(score) -> tuple[float, float, float, float]:
    """(left, right, bottom, top) of what an engraving actually draws."""
    w, h = score.get_width(), score.get_height()
    parts = [m for m in visible_parts(score) if m.get_height() < h * 0.9 and m.get_width() < w * 0.9]
    return (min(m.get_left()[0] for m in parts), max(m.get_right()[0] for m in parts),
            min(m.get_bottom()[1] for m in parts), max(m.get_top()[1] for m in parts))


def staged(xml: str, width: float, height: float, y: float = 0.45, spacing=None) -> EngravedScore:
    """An engraved example as big as its DRAWN content allows within
    width x height, centred at (0, y). `spacing` = (spacingLinear,
    spacingNonLinear) tightens Verovio's note spacing (whole-note tables)."""
    options = None if spacing is None else {"spacingLinear": spacing[0], "spacingNonLinear": spacing[1]}
    score = EngravedScore(xml, options=options)
    score.set_width(12.0)
    left, right, bottom, top = drawn_box(score)
    centre = np.array([(left + right) / 2, (bottom + top) / 2, 0.0])
    score.scale(min(width / (right - left), height / (top - bottom)), about_point=centre)
    score.shift(np.array([0.0, y, 0.0]) - centre)
    return score


def onsets_low_to_high(score) -> list[list[str]]:
    """Note ids of each onset of an engraved score, lowest note first."""
    heads = score.geometry.heads
    return [sorted(ids, key=lambda i: -heads[i][1]) for _, ids in score.onset_note_ids()]


def system(chords, key="C", rows=1, **kwargs) -> ChordStaff:
    """A ChordStaff fitted under the title tag with room for `rows` rows
    of numerals (an analysis in two keys needs two, and its pivot box)."""
    staff = ChordStaff(chords, key=key, bounds=None, **kwargs)
    staff.fit(STAGE_TOP_TAGGED, STAGE_BOTTOM, numeral_room=0.75 + (rows - 1) * 0.85)
    return staff


def ghost(staff: ChordStaff, i: int, text: str):
    """A numeral in parentheses under an empty slot: the chord that is
    thought but not sounded."""
    return staff.numeral(i, f"({text})", color=MUTED)


# ---------------------------------------------------------------------------


class TheAlterations(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the C major triad
        self.title(tag=True)
        columns = [["C4", "E4", "G4"], ["C4", "E-4", "G4"], ["C4", "E4", "G#4"], ["C4", "E-4", "G#4"]]
        respelled = [*columns[:3], ["C4", "E-4", "A-4"]]
        row = NoteRow(columns, duration="whole", staff_space=0.48, spacing_ss=5.6).place(0.0, 0.7)
        row2 = NoteRow(respelled, duration="whole", staff_space=0.48, spacing_ss=5.6).place(0.0, 0.7)
        labels = row.labels_under([self.t("major"), self.t("minor"), self.t("augmented"), self.t("aflat")], size=34)
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(row.notes[0]), run_time=0.5)
        self.say("start")
        add_pitches_sound(self, columns[0], duration=1.6)
        self.play(FadeIn(labels[0]), run_time=0.3)
        self.settle(0.6)

        # {[2]} Checkpoint: the other tone — lower the third
        self.caption("other")
        self.play(FadeIn(row.notes[1]), run_time=0.4)
        row.tones(1)[1].set_color(BLUE)
        self.say("third")
        add_events_sound(self, [(0.0, tuple(columns[0]), 1.0), (1.1, tuple(columns[1]), 1.6)])
        self.wait(1.1)
        self.play(FadeIn(labels[1]), run_time=0.3)
        self.settle(0.8)

        # {[3]} Checkpoint: raise the fifth
        self.play(FadeIn(row.notes[2]), run_time=0.4)
        row.tones(2)[2].set_color(ORANGE)
        self.say("fifth")
        add_events_sound(self, [(0.0, tuple(columns[0]), 1.0), (1.1, tuple(columns[2]), 1.6)])
        self.wait(1.1)
        self.play(FadeIn(labels[2]), run_time=0.3)
        self.settle(0.8)

        # {[4]} Checkpoint: both — then respelled to a known chord
        self.play(FadeIn(row.notes[3]), run_time=0.4)
        row.tones(3)[1].set_color(BLUE)
        row.tones(3)[2].set_color(ORANGE)
        self.say("both")
        add_pitches_sound(self, columns[3], duration=1.6)
        self.settle(0.6)
        for tone in row2.tones(3)[1:]:
            tone.set_color(HIGHLIGHT)
        self.play(FadeOut(row.notes[3]), FadeIn(row2.notes[3]), run_time=0.6)
        self.say("respell")
        add_pitches_sound(self, respelled[3], duration=1.6)
        self.play(FadeIn(labels[3].set_color(HIGHLIGHT)), run_time=0.3)
        self.settle(1.0)

        # {[5]} Checkpoint: the root stays
        for i in range(3):
            row.tones(i)[0].set_color(GREEN)
        row2.tones(3)[0].set_color(GREEN)
        self.say("root")
        add_events_sound(self, [(1.1 * k, tuple(chord), 1.05) for k, chord in enumerate(respelled)])
        self.wait(4.4)
        self.settle(0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class AlteredTonesLead(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the dominant seventh with a raised fifth
        self.title(tag=True)
        staff = ChordStaff([V7_SHARP5, I_AFTER_SHARP5, V7_FLAT5, I_AFTER_FLAT5])
        numerals = staff.numerals([("V", "7 ♯5"), "I", ("V", "7 ♭5"), "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(numerals[0]), run_time=0.5)
        staff.voice(0, "soprano").set_color(BLUE)
        self.say("raised")
        add_pitches_sound(self, list(V7_SHARP5), duration=1.8)
        self.settle(0.6)

        # {[2]} Checkpoint: the raised tone rises
        rise = staff.arrow(0, 1, "soprano", color=BLUE)
        up = staff.above(0, self.t("rises"), color=BLUE)
        self.play(FadeIn(staff.chord(1)), FadeIn(numerals[1]), FadeIn(rise), FadeIn(up), run_time=0.5)
        staff.voice(1, "soprano").set_color(BLUE)
        self.say("up")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=2.0)
        self.settle(0.8)

        # {[3]} Checkpoint: the dominant seventh with a lowered fifth
        self.play(FadeIn(staff.chord(2)), FadeIn(numerals[2]), run_time=0.5)
        staff.voice(2, "soprano").set_color(ORANGE)
        self.say("lowered")
        add_pitches_sound(self, list(V7_FLAT5), duration=1.8)
        self.settle(0.6)

        # {[4]} Checkpoint: the lowered tone falls
        fall = staff.arrow(2, 3, "soprano", color=ORANGE)
        down = staff.above(2, self.t("falls"), color=ORANGE)
        self.play(FadeIn(staff.chord(3)), FadeIn(numerals[3]), FadeIn(fall), FadeIn(down), run_time=0.5)
        staff.voice(3, "soprano").set_color(ORANGE)
        self.say("down")
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=2.0)
        self.settle(0.8)

        # {[5]} Checkpoint: the rest is the old law
        old = VGroup(*(staff.arrow(i, i + 1, v, color=MUTED) for i in (0, 2) for v in ("bass", "tenor", "alto")))
        self.play(FadeIn(old), run_time=0.4)
        self.say("law")
        play_chords(self, staff, seconds=1.2, last=2.0)
        self.settle(1.0)

        # {[6]} Checkpoint: remember
        self.remember()


class TheShortcut(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the full road IV-ii-V-I
        self.title(tag=True)
        full = ChordStaff([IV_ROAD, II_ROAD, V_ROAD, I_ROAD])
        names = full.numerals(["IV", "ii", "V", "I"])
        full.light(1, BLUE)
        names[1].set_color(BLUE)
        self.play(FadeIn(full), FadeIn(names), run_time=0.5)
        self.say("full")
        play_chords(self, full, seconds=SECONDS, last=2.0)
        self.settle(0.6)

        # {[2]} Checkpoint: the formula promises its end
        self.say("formula")
        play_chords(self, full, seconds=SECONDS, last=2.0)
        self.settle(0.6)
        self.clear_stage()

        # {[3]} Checkpoint: the middle left out — IV straight to V
        short = ChordStaff([IV_ROAD, None, V_SHORT, I_SHORT])
        names = short.numerals(["IV", None, "V", "I"])
        left_out = ghost(short, 1, "ii").set_color(BLUE)
        self.play(FadeIn(short), FadeIn(names), run_time=0.5)
        self.say("short")
        play_chords(self, short, order=[0, 2, 3], seconds=SECONDS, last=2.0)
        self.settle(0.8)

        # {[4]} Checkpoint: the ii is thought, not sounded
        self.play(FadeIn(left_out, scale=1.2), run_time=0.4)
        self.say("thought")
        play_chords(self, short, order=[0, 2, 3], seconds=SECONDS, last=2.0)
        self.settle(0.4)
        self.clear_stage()

        # {[5]} Checkpoint: the plagal close as a shortening
        plagal = ChordStaff([IV_ROAD, None, I_SHORT], width=10.5)
        names = plagal.numerals(["IV", None, "I"])
        missing = ghost(plagal, 1, "V").set_color(ORANGE)
        held = plagal.connect(0, 2, "soprano", color=GREEN, width=6)
        self.play(FadeIn(plagal), FadeIn(names), FadeIn(held), run_time=0.5)
        self.say("plagal")
        self.play(FadeIn(missing, scale=1.2), run_time=0.4)
        play_chords(self, plagal, order=[0, 2], seconds=1.6, last=2.4)
        self.settle(0.6)
        self.say("softer")
        play_chords(self, plagal, order=[0, 2], seconds=1.6, last=2.4)
        self.settle(0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class AllConnections(LessonScene):
    def slice(self, first, last, keys):
        """Measures first..last of the table (ex. 297), engraved big, with
        the kind of each second triad named under it."""
        xml = book_example("table-triads", first, last)
        score = staged(xml, width=11.4, height=3.9, y=0.75, spacing=(0.2, 0.55))
        bottom = drawn_box(score)[2]
        onsets = score.onset_note_ids()
        names = VGroup()
        for k, key in enumerate(keys):
            ids = onsets[2 * k + 1][1]
            x = sum(score.head_x(i) for i in ids) / len(ids)
            names.add(words(self.t(key), 36, BLUE).move_to(np.array([x, bottom - 0.45, 0.0])))
        return xml, score, names

    def play_slice(self, score, xml, names=None, spq=0.32):
        """Sound the slice; each chord lit as it sounds, a measure's name
        lit with its second chord."""
        add_events_sound(self, example_events(xml, seconds_per_quarter=spq))
        for k, (_, ids) in enumerate(score.onset_note_ids()):
            for note_id in ids:
                score.note(note_id).set_color(HIGHLIGHT)
            if names is not None and k % 2 == 1:
                names[k // 2].set_color(HIGHLIGHT)
            self.wait(4 * spq)
            for note_id in ids:
                score.note(note_id).set_color(INK)
            if names is not None and k % 2 == 1:
                names[k // 2].set_color(BLUE)
        self.wait(0.3)

    def construct(self):
        # {[1]} Checkpoint: title; the book's table (ex. 297), first slice
        self.title(tag=True)
        xml, score, names = self.slice(1, 3, ("major", "minor", "diminished"))
        self.play(FadeIn(score), run_time=0.6)
        self.say("table")
        self.play_slice(score, xml)
        self.settle(0.4)

        # {[2]} Checkpoint: on G — major, minor, diminished
        self.play(FadeIn(names), run_time=0.4)
        self.say("on-g")
        self.play_slice(score, xml, names)
        self.settle()
        self.play(FadeOut(score), FadeOut(names), run_time=0.4)

        # {[3]} Checkpoint: on D — the same three, root after root
        xml, score, names = self.slice(4, 6, ("major", "minor", "diminished"))
        self.play(FadeIn(score), FadeIn(names), run_time=0.5)
        self.say("on-d")
        self.play_slice(score, xml, names)
        self.settle()

        # {[4]} Checkpoint: most are familiar; the unusual ones need their place
        self.caption("known")
        self.say("place")
        self.play_slice(score, xml, names, spq=0.38)
        self.settle(0.2)
        self.caption("decide", extra=0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class FourBasses(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; ex. 304 a — one diminished seventh
        self.title(tag=True)
        xml = book_example("ex304", 1, 2)
        score = staged(xml, width=8.0, height=4.4, y=0.75)
        onsets = onsets_low_to_high(score)
        basses = [ids[0] for ids in onsets]
        upper = [i for ids in onsets for i in ids[1:]]
        bottom = drawn_box(score)[2]
        names = VGroup(*(
            words(name, 44, HIGHLIGHT, weight="BOLD").move_to(np.array([score.head_x(b), bottom - 0.45, 0.0]))
            for name, b in zip(("D", "F", "A♭", "B"), basses)
        ))
        self.play(FadeIn(score), run_time=0.6)
        for note_id in upper:
            score.note(note_id).set_color(BLUE)
        self.say("chord")
        add_pitches_sound(self, ["F#4", "A4", "C5", "E-5"], duration=2.2)
        self.settle(0.8)

        # {[2]} Checkpoint: four basses under it, each lit as it sounds
        events = example_events(xml, seconds_per_quarter=0.9)
        starts = [e[0] for e in events] + [events[-1][0] + events[-1][2]]
        self.say("basses")
        add_events_sound(self, events)
        for k, b in enumerate(basses):
            score.note(b).set_color(HIGHLIGHT)
            self.play(FadeIn(names[k]), run_time=0.2)
            self.wait(max(starts[k + 1] - starts[k] - 0.2, 0.1))
        self.settle(0.6)

        # {[3]} Checkpoint: four ninth chords
        self.say("ninth")
        add_events_sound(self, events)
        for k in range(4):
            names[k].scale(1.3)
            self.wait(starts[k + 1] - starts[k])
            names[k].scale(1 / 1.3)
        self.settle(0.6)

        # {[4]} Checkpoint: why — a ninth chord without its root, read four ways
        self.caption("why", extra=0.6)

        # {[5]} Checkpoint: not for sensitive ears
        self.say("ears")
        add_events_sound(self, events)
        self.wait(starts[-1])
        self.settle(0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class TheTurningChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the home road — V7 to I in C
        self.title(tag=True)
        home = ChordStaff([I_TURN, IV_TURN, V7_TURN, I_HOME])
        names = home.analysis([("C:", ["I", "IV", ("V", "7"), "I"])])
        home.light(2, BLUE)
        self.play(FadeIn(home), FadeIn(names), run_time=0.5)
        self.say("home")
        play_chords(self, home, seconds=SECONDS, last=2.2)
        self.settle(0.6)
        self.clear_stage()

        # {[2]} Checkpoint: the same start, the same sound
        road = system([I_TURN, IV_TURN, GER_B, I64_B, V_B, I_B], rows=2)
        rows = road.analysis([
            ("C:", ["I", "IV", ("V", "7"), None, None, None]),
            ("b:", [None, None, (self.t("ger"), "6 5"), ("i", "6 4"), "V", "i"]),
        ])
        road.light(2, BLUE)
        start = VGroup(road.frame, road.chord(0), road.chord(1), road.chord(2))
        self.play(FadeIn(start), FadeIn(rows[0]), run_time=0.5)
        self.say("same")
        play_chords(self, road, order=[0, 1, 2], seconds=SECONDS, last=2.0)
        self.settle(0.4)

        # {[3]} Checkpoint: heard as the German sixth of B minor
        pivot = road.pivot_box(2, rows)
        b_row = rows[1]
        self.play(FadeIn(b_row[0]), FadeIn(b_row[-1]), FadeIn(pivot), run_time=0.5)
        self.say("turn")
        add_pitches_sound(self, list(GER_B), duration=2.0)
        self.settle(0.4)
        road.voice(2, "alto").set_color(HIGHLIGHT)
        self.say("spelled")
        add_pitches_sound(self, list(GER_B), duration=2.0)
        self.settle(0.6)

        # {[4]} Checkpoint: the augmented sixth opens outward
        moves = VGroup(road.arrow(2, 3, "bass", color=ORANGE), road.arrow(2, 3, "alto", color=ORANGE))
        self.play(FadeIn(road.chord(3)), FadeIn(b_row[1]), FadeIn(moves), run_time=0.5)
        road.voice(3, "bass").set_color(ORANGE)
        road.voice(3, "alto").set_color(ORANGE)
        self.say("out")
        play_chords(self, road, order=[2, 3], seconds=1.6, last=2.2)
        self.settle(0.6)

        # {[5]} Checkpoint: through the six-four to V and i of B minor
        self.play(FadeIn(road.chord(4)), FadeIn(road.chord(5)), FadeIn(b_row[2]), FadeIn(b_row[3]), run_time=0.5)
        self.say("arrive")
        play_chords(self, road, seconds=1.1, last=2.4)
        self.settle(0.4)
        self.caption("any", extra=0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class TheFreeSixFour(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the school six-four, bass held into V
        self.title(tag=True)
        school = ChordStaff([IV_SCHOOL, I64_SCHOOL, V_SCHOOL, I_SCHOOL])
        names = school.numerals(["IV", ("I", "6 4"), "V", "I"])
        held = school.connect(1, 2, "bass", color=GREEN, width=7)
        school.voice(1, "bass").set_color(GREEN)
        school.voice(2, "bass").set_color(GREEN)
        verdict = school.above(1, self.t("rule"), color=GREEN)
        self.play(FadeIn(school), FadeIn(names), FadeIn(held), FadeIn(verdict), run_time=0.5)
        self.say("school")
        play_chords(self, school, seconds=SECONDS, last=2.0)
        self.settle(0.6)

        # {[2]} Checkpoint: the bass stays on G
        self.say("strict")
        play_voice(self, school, "bass", seconds=0.9)
        self.settle(0.8)
        self.clear_stage()

        # {[3]} Checkpoint: freer — just another position of the triad
        free = ChordStaff([I_ROOT, I_SIXTH, I_SIXFOUR, I_ROOT])
        names = free.numerals(["I", ("I", "6"), ("I", "6 4"), "I"])
        for i in range(4):
            free.voice(i, "bass").set_color(BLUE)
        verdict = free.above(2, self.t("freer"), color=BLUE)
        self.play(FadeIn(free), FadeIn(names), FadeIn(verdict), run_time=0.5)
        self.say("free")
        play_chords(self, free, seconds=SECONDS, last=2.0)
        self.settle(0.6)

        # {[4]} Checkpoint: root, sixth chord, six-four — the bass walks
        walk = VGroup(free.arrow(0, 1, "bass", color=BLUE), free.arrow(1, 2, "bass", color=BLUE))
        self.play(FadeIn(walk), run_time=0.4)
        self.say("positions")
        play_voice(self, free, "bass", order=[0, 1, 2], seconds=0.9)
        play_chords(self, free, order=[0, 1, 2], seconds=1.0, last=1.6)
        self.settle(0.6)

        # {[5]} Checkpoint: out of the six-four by leap
        leap = free.arrow(2, 3, "bass", color=ORANGE)
        free.voice(3, "bass").set_color(ORANGE)
        self.play(FadeIn(leap), run_time=0.4)
        self.say("leap")
        play_chords(self, free, order=[2, 3], seconds=1.4, last=2.2)
        self.settle(0.6)
        self.say("known")
        play_chords(self, free, seconds=1.1, last=2.0)
        self.settle(0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class FluctuatingTonality(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the hinge chord D-flat, F, A-flat
        self.title(tag=True)
        in_c = ChordStaff([I_C, HINGE, V_C, I_C])
        c_row = in_c.analysis([("C:", ["I", ("♭II", "6"), "V", "I"])])
        in_c.light(1, HIGHLIGHT)
        self.play(FadeIn(in_c.frame), FadeIn(in_c.chord(1)), run_time=0.5)
        self.say("hinge")
        add_pitches_sound(self, list(HINGE), duration=2.0)
        self.settle(0.6)

        # {[2]} Checkpoint: in C, the Neapolitan sixth leaning to V
        rest = VGroup(*(in_c.chord(i) for i in (0, 2, 3)))
        self.play(FadeIn(rest), FadeIn(c_row), run_time=0.5)
        c_row[0][1].set_color(HIGHLIGHT)
        self.say("in-c")
        add_pitches_sound(self, list(HINGE), duration=2.0)
        self.settle(0.4)
        self.say("lean")
        play_chords(self, in_c, seconds=SECONDS, last=2.2)
        in_c.light(1, HIGHLIGHT)
        self.settle(0.6)
        self.clear_stage()

        # {[3]} Checkpoint: in D-flat, the very same chord is the tonic
        in_d = ChordStaff([HINGE, V_DFLAT, I_DFLAT], key="D-", width=11.0)
        d_row = in_d.analysis([("D♭:", [("I", "6"), "V", "I"])])
        in_d.light(0, HIGHLIGHT)
        d_row[0][0].set_color(HIGHLIGHT)
        self.play(FadeIn(in_d), FadeIn(d_row), run_time=0.5)
        self.say("in-dflat")
        play_chords(self, in_d, seconds=SECONDS, last=2.2)
        in_d.light(0, HIGHLIGHT)
        self.settle(0.6)
        self.clear_stage()

        # {[4]} Checkpoint: one chord, two keys — the music can lean either way
        hinge = system([HINGE], rows=2, width=7.0)
        rows = hinge.analysis([("C:", [("♭II", "6")]), ("D♭:", [("I", "6")])], size=46, colors=[INK, BLUE])
        box = hinge.pivot_box(0, rows)
        hinge.light(0, HIGHLIGHT)
        self.play(FadeIn(hinge), FadeIn(rows), FadeIn(box), run_time=0.5)
        self.say("share")
        for row, rest_color, chords in ((rows[0], INK, [HINGE, V_C, I_C]), (rows[1], BLUE, [HINGE, V_DFLAT, I_DFLAT])):
            row.set_color(HIGHLIGHT)
            add_events_sound(self, [(k * SECONDS, chord, SECONDS * 0.97) for k, chord in enumerate(chords)])
            self.wait(3 * SECONDS + 0.4)
            row.set_color(rest_color)
        self.settle(0.4)

        # {[5]} Checkpoint: fastened, but loosely
        self.say("loose")
        rows[0].set_color(HIGHLIGHT)
        add_events_sound(self, [(0.0, HINGE, 1.2), (1.3, V_C, 1.2), (2.6, HINGE, 1.2), (3.9, V_DFLAT, 1.2),
                                (5.2, I_DFLAT, 2.0)])
        self.wait(2.6)
        rows[0].set_color(INK)
        rows[1].set_color(HIGHLIGHT)
        self.wait(4.6)
        rows[1].set_color(BLUE)
        self.settle(0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class TheChromaticBasis(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; seven tones of C major on the keys
        self.title(tag=True)
        keyboard = Keyboard("C4", "C5", white_width=0.95, height=2.8)
        keyboard.move_to(np.array([0.0, 0.5, 0.0]))
        self.play(FadeIn(keyboard), run_time=0.5)
        whites = ["C4", "D4", "E4", "F4", "G4", "A4", "B4"]
        self.say("seven")
        add_sequence_sound(self, whites, note_duration=0.45)
        for pitch in whites:
            keyboard.press(pitch, HIGHLIGHT)
            self.wait(0.45)
        self.settle(0.4)

        # {[2]} Checkpoint: all twelve under the theory
        chromatic = ["C4", "C#4", "D4", "D#4", "E4", "F4", "F#4", "G4", "G#4", "A4", "A#4", "B4"]
        self.say("twelve")
        add_sequence_sound(self, chromatic, note_duration=0.4)
        for pitch in chromatic:
            if keyboard.is_black(pitch):
                keyboard.press(pitch, BLUE)
            self.wait(0.4)
        self.settle(0.4)

        # {[3]} Checkpoint: twelve keys, twenty-one names
        for pitch in chromatic:
            keyboard.release(pitch)
        key = keyboard.key("C#4")
        keyboard.press("C#4", BLUE)
        pair = VGroup(words("C♯", 50, BLUE, weight="BOLD"), words("=", 50, INK), words("D♭", 50, BLUE, weight="BOLD"))
        pair.arrange(np.array([1.0, 0.0, 0.0]), buff=0.3).next_to(keyboard, UP, buff=0.3)
        pair.shift(np.array([key.get_center()[0] - pair[1].get_center()[0], 0.0, 0.0]))
        self.play(FadeIn(pair, shift=UP * 0.1), run_time=0.4)
        self.say("names")
        add_pitches_sound(self, ["C#4"], duration=1.4)
        self.settle(0.6)
        self.say("fault")
        add_pitches_sound(self, ["C#4"], duration=1.4)
        self.settle(0.4)
        self.clear_stage()

        # {[4]} Checkpoint: the ladder from twelve tones
        rungs = VGroup()
        for k, key_name in enumerate(("rung-modes", "rung-keys", "rung-chromatic", "rung-one")):
            text = words(self.t(key_name), 42, INK, weight="BOLD")
            box = RoundedRectangle(width=text.get_width() + 0.9, height=text.get_height() + 0.5,
                                   corner_radius=0.15, stroke_color=INK, stroke_width=3)
            rungs.add(VGroup(box, text.move_to(box.get_center())).move_to(np.array([-1.0, -1.6 + 1.35 * k, 0.0])))
        steps = VGroup(*(
            Arrow(rungs[k].get_top(), rungs[k + 1].get_bottom(), buff=0.06, fill_color=MUTED, thickness=5)
            for k in range(3)
        ))
        self.say("ladder")
        for k in range(4):
            anims = [FadeIn(rungs[k], shift=UP * 0.1)] + ([FadeIn(steps[k - 1])] if k else [])
            self.play(*anims, run_time=0.45)
            self.wait(0.5)
        self.settle(0.4)

        # {[5]} Checkpoint: the book walks to the 24 keys
        right = max(r.get_right()[0] for r in rungs) + 0.35
        top, bottom = rungs[1].get_top()[1], rungs[0].get_bottom()[1]
        mark = VGroup(
            Line(np.array([right - 0.15, top, 0]), np.array([right, top, 0])),
            Line(np.array([right, top, 0]), np.array([right, bottom, 0])),
            Line(np.array([right - 0.15, bottom, 0]), np.array([right, bottom, 0])),
        ).set_stroke(BLUE, width=5)
        label = bold(self.t("book-label"), 38, BLUE).next_to(mark, np.array([1.0, 0.0, 0.0]), buff=0.2)
        for r in rungs[:2]:
            r[0].set_stroke(BLUE)
        self.play(FadeIn(mark), FadeIn(label), run_time=0.4)
        self.caption("book", extra=0.4)

        # {[6]} Checkpoint: the step beyond — Wagner
        steps[1].set_fill(ORANGE)
        wagner = bold(self.t("wagner-label"), 38, ORANGE)
        wagner.move_to(np.array([label.get_center()[0], steps[1].get_center()[1], 0.0]))
        wagner.align_to(label, np.array([-1.0, 0.0, 0.0]))
        self.play(FadeIn(wagner), run_time=0.4)
        self.caption("wagner", extra=0.4)
        for r in rungs[2:]:
            r[0].set_stroke(MUTED)
            r[1].set_color(MUTED)
        self.caption("stops", extra=0.6)

        # {[7]} Checkpoint: remember
        self.remember()
