"""Module 17 lessons: the so-called non-harmonic tones — suspension, the law
of its resolution, double and interrupted suspensions, passing tones and
the chords they make, neighbour tones, the anticipation — and a word on
ninth chords. After the 1922 Harmonielehre, chapter „Harmoniefremde" Töne
(pp. 372–416) and "Einiges über Nonen-Akkorde" (pp. 417–421).

Every decoration is WRITTEN OUT with its rhythm: a suspension is three
columns — preparation | the new chord struck with the old tone held (a
tie from the preparation) | the resolution (the other voices tied over,
muted); passing, neighbour and anticipating tones are small heads between
two chords (ChordStaff.note_between), held voices tied.

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against the
course's rules (theoria.rules.schoenberg) by tests/test_scene_examples.py.
A suspension example lists its PLAIN progression (the decoration must not
hide a fault, p. 405) plus the struck sonority on its own; the law of the
resolution tone (p. 404) and the five-tone ninth chord are checked in
tests/test_module17.py (SUSPENSIONS, NINTH_STACK).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/17-nonharmonic-tones/scenes.py TheSuspension -w -l
"""

import numpy as np
from manimlib import DOWN, FadeIn, FadeOut, VGroup

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.core.examples import snippet, token_events, token_spec
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.chords import VOICES, ChordStaff, play_chords
from theoria.notation.glyphs import Notehead
from theoria.notation.lesson import (
    STAGE_BOTTOM,
    STAGE_TOP_TAGGED,
    EngravedSnippet,
    LessonScene,
    note_cues,
    perform,
    words,
)
from theoria.notation.staff import STAFF_REFERENCE
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, RED

# --- every four-part chord the videos show (bass, tenor, alto, soprano) ---

# NoForeignTones: the tonic held, the soprano steps up to D and back
HELD_I = ("C3", "G3", "E4", "C5")
# TheSuspension (book ex. 239 a, transferred to IV-I): F, prepared in IV,
# held over the I chord, then falling to E — a 4–3
IV_PREP = ("F3", "C4", "A4", "F5")
I_43 = ("C3", "C4", "G4", "E5")
# NotWithItsResolution (ex. 240): E already in the tenor against the held F
I_STRUCK = ("C3", "E4", "G4", "E5")
# TheDoubleSuspension (ex. 243): ii prepares V7's seventh; D and F held
# over the tonic, 9–8 and 4–3 together
II_DBL = ("D3", "A3", "F4", "D5")
V7_DBL = ("G2", "B3", "F4", "D5")
I_DBL = ("C3", "G3", "E4", "C5")
# TheInterruptedResolution (ex. 245 a): B held over I, leaps to D, then C;
# TheAnticipation (ex. 265): the same V–I, C sounding early
V_RISE = ("G2", "D4", "G4", "B4")
I_RISE = ("C3", "E4", "G4", "C5")
# PassingTones (ex. 248/249): I to IV — the soprano's third C–A filled
# with B, the bass's fourth C–F with D and E
I_PASS = ("C3", "E4", "G4", "C5")
IV_PASS = ("F3", "C4", "F4", "A4")
# PassingChords (ex. 250): I to I6, bass and alto pass, the soprano steps
# to B and back — the three passing tones with the held G form V4/3
I_ROOT = ("C3", "G3", "E4", "C5")
V43_PASSING = ("D3", "G3", "F4", "B4")
I6_PASS = ("E3", "G3", "G4", "C5")
# NeighborTones: the tonic with E on top
I_ON_E = ("C3", "C4", "G4", "E5")
# TheNinthChord (ch. "Nonen-Akkorde"): V7, then V9 without its fifth
V7_STACK = ("G2", "B3", "D4", "F4")
V9 = ("G2", "B3", "F4", "A4")
I_NINTH = ("C3", "C4", "E4", "G4")
# WatchTheFifths: the fifth kept (the third left out) — D and A fall together
V9_FIFTH = ("G2", "D4", "F4", "A4")
# TheInversionThatDidNotExist (ex. 267, transferred to C): the ninth in the
# bass, resolving into the six-four chord, which goes on to V
V9_NINTH_BASS = ("A2", "G3", "B3", "F4")
I64_NINTH = ("G2", "G3", "C4", "E4")
V_AFTER = ("G2", "G3", "B3", "D4")

# the five tones of the full ninth chord (beyond four parts: checked in
# tests/test_module17.py as a stack of thirds over the dominant)
NINTH_STACK = ("G2", "B3", "D4", "F4", "A4")


def sounding(chord, voice, pitch):
    """`chord` with `voice` replaced by `pitch` (a held or decorating tone)."""
    v = VOICES.index(voice)
    return tuple(pitch if k == v else p for k, p in enumerate(chord))


def held_over(chord, voices, pitches):
    for voice, pitch in zip(voices, pitches):
        chord = sounding(chord, voice, pitch)
    return chord


SUS_43 = sounding(I_43, "soprano", "F5")
SUS_STRUCK = sounding(I_STRUCK, "soprano", "F5")
SUS_DOUBLE = held_over(I_DBL, ("alto", "soprano"), ("F4", "D5"))
SUS_RISING = sounding(I_RISE, "soprano", "B4")

# every suspension shown: (preparation, resolution chord, suspended
# voice(s), held pitch(es)) — tests/test_module17.py checks that each is
# prepared in its own voice, resolves by step, and keeps the law of p. 404
# (the tone of resolution must not sound in another voice above the bass;
# "struck-against" breaks it on purpose)
SUSPENSIONS = {
    "four-three": (IV_PREP, I_43, ("soprano",), ("F5",)),
    "struck-against": (IV_PREP, I_STRUCK, ("soprano",), ("F5",)),
    "double": (V7_DBL, I_DBL, ("alto", "soprano"), ("F4", "D5")),
    "rising": (V_RISE, I_RISE, ("soprano",), ("B4",)),
}

CHORD_EXAMPLES = {
    # NoForeignTones
    "held-tonic": {"key": "C", "chords": [("I", HELD_I), ("I", HELD_I)]},
    "neighbor-sonority": {"key": "C", "connect": False, "chords": [("I", sounding(HELD_I, "soprano", "D5"))]},
    # TheSuspension, NotWithItsResolution: the plain progressions, then the
    # struck sonorities (the wrong one breaks the law of p. 404 — not a
    # checker rule: tests/test_module17.py)
    "four-three": {"key": "C", "chords": [("IV", IV_PREP), ("I", I_43)]},
    "struck-against": {"key": "C", "chords": [("IV", IV_PREP), ("I", I_STRUCK)]},
    "suspension-sonorities": {"key": "C", "connect": False, "chords": [("I", SUS_43), ("I", SUS_STRUCK)]},
    # TheDoubleSuspension
    "double": {"key": "C", "chords": [("ii", II_DBL), ("V7", V7_DBL), ("I", I_DBL)]},
    "double-sonority": {"key": "C", "connect": False, "chords": [("I", SUS_DOUBLE)]},
    # TheInterruptedResolution, TheAnticipation
    "rising": {"key": "C", "chords": [("V", V_RISE), ("I", I_RISE)]},
    "rising-sonorities": {"key": "C", "connect": False,
                          "chords": [("I", SUS_RISING), ("V", sounding(V_RISE, "soprano", "C5"))]},
    # PassingTones (the passing tones themselves: ex. 251 — parallels are
    # judged as usual; none arise here)
    "passing": {"key": "C", "chords": [("I", I_PASS), ("IV", IV_PASS)]},
    # PassingChords: the passing V4/3's seventh rises with the bass — a
    # passing tone, not a prepared seventh: labelled as a passing sonority
    # so the beginner seventh rules (prepared, falling) are not applied
    "passing-chord": {"key": "C", "chords": [("I", I_ROOT), ("V4/3 passing", V43_PASSING), ("I6", I6_PASS)]},
    "passing-plain": {"key": "C", "chords": [("I", I_ROOT), ("I6", I6_PASS)]},
    # NeighborTones
    "neighbor": {"key": "C", "chords": [("I", I_ON_E), ("I", I_ON_E), ("I", I_ON_E)]},
    # TheNinthChord (V9 labels are not parsed by the roman checker: crossing,
    # doubled leading tone and the connection rules still apply)
    "seventh-stack": {"key": "C", "connect": False, "chords": [("V7", V7_STACK)]},
    "ninth": {"key": "C", "chords": [("V9", V9), ("I", I_NINTH)]},
    # WatchTheFifths: "Achtung, Quinten!" (p. 419)
    "ninth-with-fifth": {"key": "C", "chords": [("V9", V9_FIFTH), ("I", I_NINTH)], "expect": {"SCH-PAR-5"}},
    # TheInversionThatDidNotExist
    "ninth-in-bass": {"key": "C", "chords": [("V9", V9_NINTH_BASS), ("I6/4", I64_NINTH), ("V", V_AFTER)]},
}

BEAT = 1.1  # seconds per chord beat in the decorated figures
LABELLED = STAGE_TOP_TAGGED - 0.7  # system top when words stand above a tied soprano


# ---------------------------------------------------------------------------
# local helpers (kit gaps: a general "sound these parts and light each one
# while it sounds" for decorated figures; the three-column suspension; an
# extra notehead for a fifth voice)


def _snapshot(mob):
    return [(m, m.get_fill_color(), m.get_stroke_color()) for m in mob.family_members_with_points()]


def _put_back(saved):
    for m, fill, stroke in saved:
        m.set_fill(fill, recurse=False)
        m.set_stroke(stroke, recurse=False)


def sound_parts(scene, parts, color=HIGHLIGHT, tail: float = 0.4):
    """Sound `parts` — (start s, length s, pitches or None, mobject or
    None) — as one sound, lighting each mobject from its start for its
    length (its own colours come back afterwards). A part without pitches
    only lights; a part without a mobject only sounds (a tied tone)."""
    add_events_sound(scene, [(s, tuple(p), d * 0.97) for s, d, p, _ in parts if p])
    marks = []
    for s, d, _, mob in parts:
        if mob is not None:
            marks += [(s, 1, mob), (s + d, 0, mob)]
    marks.sort(key=lambda m: (m[0], m[1]))
    clock, saved = 0.0, {}
    for t, on, mob in marks:
        if t > clock + 1e-3:
            scene.wait(t - clock)
            clock = t
        if on:
            saved[id(mob)] = _snapshot(mob)
            mob.set_color(color)
        elif id(mob) in saved:
            _put_back(saved.pop(id(mob)))
    end = max(s + d for s, d, _, _ in parts)
    scene.wait(max(end - clock, 0.0) + tail)


def others(staff: ChordStaff, i: int, voices) -> VGroup:
    return VGroup(*(staff.voice(i, v) for v in VOICES if v not in voices and staff.voice(i, v) is not None))


FIGURE_ROW = 0.42  # one row of bass figures (a digit and its gap)


def numeral_buff(rows: int) -> float:
    """How far under the notes a numeral sits when `rows` of bass figures
    stand between them."""
    return 0.3 + FIGURE_ROW * rows


def system(chords, key: str = "C", top: float = STAGE_TOP_TAGGED - 0.35, rows: int = 0, **kwargs) -> ChordStaff:
    """A ChordStaff fitted between the title tag (room for a label above)
    and the caption band, with room below for `rows` of bass figures over
    the numerals — clear of a two-line caption."""
    staff = ChordStaff(chords, key=key, bounds=None, **kwargs)
    return staff.fit(top, STAGE_BOTTOM, numeral_room=1.0 + FIGURE_ROW * rows)


class Suspension:
    """Preparation | suspension | resolution on one ChordStaff (columns
    first, first+1, first+2 — `lead` chords may stand before). `prep` and
    `res` are the plain chords; `voices` are late with `pitches`."""

    def __init__(self, prep, res, voices, pitches, lead=(), rows: int = 1, **kwargs):
        self.voices, self.pitches = tuple(voices), tuple(pitches)
        self.prep, self.res = prep, res
        self.sus = held_over(res, self.voices, self.pitches)
        self.lead = list(lead)
        self.rows = rows
        self.staff = staff = system(self.lead + [prep, self.sus, res], rows=rows, **kwargs)
        self.p, self.s, self.r = len(self.lead), len(self.lead) + 1, len(self.lead) + 2
        self.ties = VGroup(*(staff.tie(self.p, v, color=HIGHLIGHT) for v in self.voices))
        rest = [v for v in VOICES if v not in self.voices]
        self.held = VGroup(*(staff.tie(self.s, v, color=MUTED) for v in rest))
        for v in rest:
            staff.voice(self.r, v).set_color(MUTED)

    def numerals(self, names) -> VGroup:
        """Numerals under the lead, preparation and suspension columns
        (a name is a numeral or (numeral, figures)), below the figure rows."""
        columns = list(range(self.p)) + [self.p, self.s]
        group = VGroup()
        for i, t in zip(columns, names):
            if t:
                text, figs = (t, None) if isinstance(t, str) else t
                group.add(self.staff.numeral(i, text, figures=figs, buff=numeral_buff(self.rows)))
        return group

    def figures(self, top: str, bottom: str, color=HIGHLIGHT) -> VGroup:
        return VGroup(self.staff.figures(self.s, top, color=color), self.staff.figures(self.r, bottom, color=color))

    def all(self) -> VGroup:
        return VGroup(self.staff, self.ties, self.held)

    def parts(self, beat: float = BEAT, detour=(), tail: float = 1.2):
        """Timed parts for sound_parts: lead chords, then the preparation,
        the struck chord with the held tone(s) tied over, the `detour`
        notes ((pitch, length, mob) in the late voice) and the resolution."""
        staff = self.staff
        n = len(self.lead)
        parts = [(k * beat, beat, staff.pitches(k), staff.chord(k)) for k in range(n)]
        t0 = n * beat
        late = [VOICES.index(v) for v in self.voices]
        prep_rest = tuple(p for k, p in enumerate(self.prep) if k not in late)
        res_rest = tuple(p for k, p in enumerate(self.res) if k not in late)
        t_res = t0 + 2 * beat + sum(d for _, d, _ in detour)
        end = t_res + beat + tail
        parts.append((t0, beat, prep_rest, others(staff, self.p, self.voices)))
        for v, pitch in zip(self.voices, self.pitches):
            parts.append((t0, 2 * beat, (pitch,), None))  # prepared and held: one tied tone
            parts.append((t0, beat, None, staff.voice(self.p, v)))
            parts.append((t0 + beat, beat, None, staff.voice(self.s, v)))
        parts.append((t0 + beat, end - t0 - beat, res_rest, None))
        parts.append((t0 + beat, beat, None, others(staff, self.s, self.voices)))
        t = t0 + 2 * beat
        for pitch, d, mob in detour:
            parts.append((t, d, (pitch,), mob))
            t += d
        for v in self.voices:
            parts.append((t_res, beat + tail, (self.res[VOICES.index(v)],), staff.voice(self.r, v)))
        return parts


def extra_head(staff: ChordStaff, i: int, pitch: str, clef: str = "treble", color=INK) -> VGroup:
    """A fifth voice: one more whole notehead (with ledger lines) in chord
    i's column — ChordStaff holds four voices."""
    stave = staff.staves[clef]
    step = diatonic_steps_from(pitch, STAFF_REFERENCE[clef])
    head = Notehead("whole", staff_space=staff.staff_space, color=color)
    stave.place(head, staff.xs_ss[i], step)
    return VGroup(head, stave.ledger_lines(staff.xs_ss[i], step, head_width_ss=1.4, color=color))


def label_above(staff: ChordStaff, mob, text: str, color, size: float = 30, lift: float = 0.35):
    """A short label above the system, centred over `mob` (a decorating
    note between two columns)."""
    label = words(text, size, color, weight="BOLD")
    top = max(staff.notes_top(), mob.get_top()[1])
    y = min(top + lift + label.get_height() / 2, 3.3 - label.get_height() / 2)
    return label.move_to(np.array([mob.get_center()[0], y, 0.0]))


# ---------------------------------------------------------------------------


class NoForeignTones(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the tonic held, the soprano steps up to D and back
        self.title(tag=True)
        staff = system([HELD_I, HELD_I], width=9.5)
        held = VGroup(*(staff.tie(0, v) for v in ("bass", "tenor", "alto")))
        step = staff.note_between(0, "soprano", "D5", color=INK)
        names = VGroup(staff.numeral(0, "I"), staff.numeral(1, "I"))
        self.play(FadeIn(staff), FadeIn(held), FadeIn(step), FadeIn(names), run_time=0.5)
        figure = [(0.0, BEAT, ("C5",), staff.voice(0, "soprano")), (BEAT, 0.7 * BEAT, ("D5",), step),
                  (1.7 * BEAT, 1.5 * BEAT, ("C5",), staff.voice(1, "soprano")),
                  (0.0, 3.2 * BEAT, HELD_I[:3], None)]
        self.say("figure")
        sound_parts(self, figure)
        self.settle()

        # {[2]} Checkpoint: the textbook name — a tone foreign to the harmony
        step.set_color(RED)
        foreign = label_above(staff, step, self.t("foreign-tag"), RED)
        self.play(FadeIn(foreign), run_time=0.3)
        self.say("foreign")
        sound_parts(self, figure, color=RED)
        step.set_color(RED)
        self.settle()

        # {[3]} Checkpoint: Schoenberg — what sounds together is a chord
        together = VGroup(others(staff, 0, ("soprano",)), step)
        together.set_color(HIGHLIGHT)
        self.play(FadeOut(foreign), run_time=0.3)
        self.say("verdict")
        add_pitches_sound(self, list(sounding(HELD_I, "soprano", "D5")), duration=2.4)
        self.wait(2.6)
        self.settle()

        # {[4]} Checkpoint: the names stay — for how a voice moves
        together.set_color(INK)
        step.set_color(BLUE)
        self.say("names")
        sound_parts(self, figure, color=BLUE)
        step.set_color(BLUE)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class TheSuspension(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the plain step — IV to I, F falls to E
        self.title(tag=True)
        plain = ChordStaff([IV_PREP, I_43], width=9.5)
        step = plain.arrow(0, 1, "soprano", color=HIGHLIGHT)
        self.play(FadeIn(plain), FadeIn(plain.numerals(["IV", "I"])), run_time=0.5)
        self.play(FadeIn(step), run_time=0.3)
        self.say("plain")
        play_chords(self, plain, seconds=1.3, last=2.0)
        self.settle()
        self.clear_stage()

        # {[2]} Checkpoint: the same step, late — F held over the I chord
        sus = Suspension(IV_PREP, I_43, ("soprano",), ("F5",))
        staff = sus.staff
        names = sus.numerals(["IV", "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(sus.p)), FadeIn(names[0]), run_time=0.5)
        self.play(FadeIn(staff.chord(sus.s)), FadeIn(sus.ties), FadeIn(names[1]), run_time=0.5)
        self.play(FadeIn(staff.chord(sus.r)), FadeIn(sus.held), run_time=0.4)
        self.say("late")
        sound_parts(self, sus.parts())
        self.settle()

        # {[3]} Checkpoint: prepared in the same voice, then resolved by step
        staff.voice(sus.p, "soprano").set_color(BLUE)
        sus.ties.set_color(BLUE)
        self.caption("prepared")
        staff.voice(sus.r, "soprano").set_color(GREEN)
        fall = staff.arrow(sus.s, sus.r, "soprano", color=GREEN)
        self.play(FadeIn(fall), run_time=0.3)
        self.caption("resolved")

        # {[4]} Checkpoint: over the root a fourth, then the third — 4–3
        figures = sus.figures("4", "3")
        self.play(FadeIn(figures), run_time=0.4)
        self.say("four-three")
        sound_parts(self, sus.parts())
        self.settle(0.5)

        # {[5]} Checkpoint: remember
        self.remember()


class NotWithItsResolution(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; wrong — E already sounds in the tenor against the held F
        self.title(tag=True)
        # the system sits lower: the verdict words go above the soprano's tie
        wrong = Suspension(IV_PREP, I_STRUCK, ("soprano",), ("F5",), top=LABELLED)
        staff = wrong.staff
        self.play(FadeIn(wrong.all()), FadeIn(wrong.numerals(["IV", "I"])), run_time=0.5)
        staff.voice(wrong.s, "tenor").set_color(RED)
        staff.voice(wrong.s, "soprano").set_color(RED)
        bad = staff.above(wrong.s, self.t("bad"), color=RED, buff=0.55)
        self.play(FadeIn(bad), run_time=0.3)
        self.say("wrong", color=RED)
        sound_parts(self, wrong.parts(), color=RED)
        self.settle()

        # {[2]} Checkpoint: the law — the resolution tone not against the suspension
        self.caption("law", extra=0.4)
        self.clear_stage()

        # {[3]} Checkpoint: right — E only after F has fallen
        right = Suspension(IV_PREP, I_43, ("soprano",), ("F5",), top=LABELLED)
        good = right.staff.above(right.s, self.t("good"), color=GREEN, buff=0.55)
        self.play(FadeIn(right.all()), FadeIn(right.numerals(["IV", "I"])), FadeIn(good), run_time=0.5)
        right.staff.voice(right.r, "soprano").set_color(GREEN)
        self.say("right")
        sound_parts(self, right.parts())
        self.settle()

        # {[4]} Checkpoint: Bach breaks it — the pupil keeps it
        self.caption("bach", extra=0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class TheDoubleSuspension(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; ii to V7 — D and F already in place
        self.title(tag=True)
        sus = Suspension(V7_DBL, I_DBL, ("alto", "soprano"), ("F4", "D5"), lead=[II_DBL], rows=2)
        staff = sus.staff
        names = sus.numerals(["ii", ("V", "7"), "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(1)), FadeIn(names[:2]), run_time=0.5)
        for i in (0, 1):
            staff.voice(i, "alto").set_color(BLUE)
            staff.voice(i, "soprano").set_color(BLUE)
        self.say("prep")
        play_chords(self, staff, order=[0, 1], seconds=1.2, last=1.4)
        self.settle()

        # {[2]} Checkpoint: both held into the I chord, then both fall
        self.play(FadeIn(staff.chord(sus.s)), FadeIn(sus.ties), FadeIn(names[2]), run_time=0.4)
        self.play(FadeIn(staff.chord(sus.r)), FadeIn(sus.held), run_time=0.4)
        self.say("two")
        sound_parts(self, sus.parts())
        self.settle()

        # {[3]} Checkpoint: the figures — 9–8 and 4–3 together
        figures = sus.figures("9 4", "8 3")
        for v in ("alto", "soprano"):
            staff.voice(sus.s, v).set_color(HIGHLIGHT)
            staff.voice(sus.r, v).set_color(GREEN)
        self.play(FadeIn(figures), run_time=0.4)
        self.say("figures")
        sound_parts(self, sus.parts())
        self.settle(0.5)

        # {[4]} Checkpoint: remember
        self.remember()


class TheInterruptedResolution(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V to I, B held over — a suspension rising to C
        self.title(tag=True)
        sus = Suspension(V_RISE, I_RISE, ("soprano",), ("B4",))
        staff = sus.staff
        self.play(FadeIn(sus.all()), FadeIn(sus.numerals(["V", "I"])), run_time=0.5)
        self.say("rising")
        sound_parts(self, sus.parts())
        self.settle()

        # {[2]} Checkpoint: interrupted — the voice leaps to D, then fetches C
        detour = staff.note_between(sus.s, "soprano", "D5", color=BLUE)
        tag = label_above(staff, detour, self.t("detour-tag"), BLUE)
        self.play(FadeIn(detour, scale=0.8), FadeIn(tag), run_time=0.4)
        self.say("detour")
        sound_parts(self, sus.parts(detour=[("D5", 0.7 * BEAT, detour)]), color=BLUE)
        self.settle()

        # {[3]} Checkpoint: the comedy — the ear knows how it ends
        staff.voice(sus.r, "soprano").set_color(GREEN)
        self.say("comedy")
        sound_parts(self, sus.parts(detour=[("D5", 0.7 * BEAT, detour)]))
        self.settle(0.6)

        # {[4]} Checkpoint: remember
        self.remember()


class PassingTones(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I to IV — the soprano leaps a third
        self.title(tag=True)
        staff = system([I_PASS, IV_PASS], width=10.0)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "IV"])), run_time=0.5)
        leap = staff.arrow(0, 1, "soprano", color=HIGHLIGHT)
        self.play(FadeIn(leap), run_time=0.3)
        self.say("leap")
        play_chords(self, staff, seconds=1.4, last=1.8)
        self.settle()

        # {[2]} Checkpoint: fill it with the tone between — B passes
        b = staff.note_between(0, "soprano", "B4", color=HIGHLIGHT)
        self.play(FadeOut(leap), FadeIn(b, scale=0.8), run_time=0.4)
        soprano = [(0.0, BEAT, ("C5",), staff.voice(0, "soprano")), (BEAT, BEAT, ("B4",), b),
                   (2 * BEAT, 1.6 * BEAT, ("A4",), staff.voice(1, "soprano")),
                   (0.0, 2 * BEAT, I_PASS[:3], None), (2 * BEAT, 1.6 * BEAT, IV_PASS[:3], staff.chord(1))]
        self.say("fill")
        sound_parts(self, soprano)
        self.settle()

        # {[3]} Checkpoint: the ends are chord tones, the middle passes
        staff.voice(0, "soprano").set_color(GREEN)
        staff.voice(1, "soprano").set_color(GREEN)
        self.say("ends")
        sound_parts(self, soprano)
        self.settle()
        staff.voice(0, "soprano").set_color(INK)
        staff.voice(1, "soprano").set_color(INK)

        # {[4]} Checkpoint: a fourth takes two — the bass walks C, D, E, F
        d = staff.note_between(0, "bass", "D3", frac=0.36, color=HIGHLIGHT)
        e = staff.note_between(0, "bass", "E3", frac=0.64, color=HIGHLIGHT)
        self.play(FadeOut(b), FadeIn(d, scale=0.8), FadeIn(e, scale=0.8), run_time=0.4)
        bass = [(0.0, 0.8 * BEAT, ("C3",), staff.voice(0, "bass")), (0.8 * BEAT, 0.8 * BEAT, ("D3",), d),
                (1.6 * BEAT, 0.8 * BEAT, ("E3",), e), (2.4 * BEAT, 1.6 * BEAT, ("F3",), staff.voice(1, "bass")),
                (0.0, 2.4 * BEAT, I_PASS[1:], None), (2.4 * BEAT, 1.6 * BEAT, IV_PASS[1:], None)]
        self.say("fourth")
        sound_parts(self, bass)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class PassingChords(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I to I6 — bass and alto each move a third
        self.title(tag=True)
        staff = system([I_ROOT, I6_PASS], width=10.0)
        held = staff.tie(0, "tenor", color=MUTED)
        self.play(FadeIn(staff), FadeIn(held), FadeIn(staff.numerals(["I", ("I", "6")])), run_time=0.5)
        self.say("two")
        play_chords(self, staff, seconds=1.4, last=1.8)
        self.settle()

        # {[2]} Checkpoint: fill both thirds; the soprano steps to B and back
        notes = VGroup(staff.note_between(0, "bass", "D3", color=HIGHLIGHT),
                       staff.note_between(0, "alto", "F4", color=HIGHLIGHT),
                       staff.note_between(0, "soprano", "B4", color=HIGHLIGHT))
        self.play(FadeIn(notes, scale=0.8), run_time=0.4)
        figure = [(0.0, BEAT, ("C3", "E4", "C5"), VGroup(*(staff.voice(0, v) for v in ("bass", "alto", "soprano")))),
                  (BEAT, BEAT, ("D3", "F4", "B4"), notes),
                  (2 * BEAT, 1.6 * BEAT, ("E3", "G4", "C5"), VGroup(*(staff.voice(1, v) for v in ("bass", "alto", "soprano")))),
                  (0.0, 3.6 * BEAT, ("G3",), None)]
        self.say("pass")
        sound_parts(self, figure)
        notes.set_color(HIGHLIGHT)
        self.settle()

        # {[3]} Checkpoint: together with the held G they form a chord — V4/3
        chord = VGroup(notes, staff.voice(0, "tenor"), held)
        chord.set_color(BLUE)
        name = staff.numeral(0, "V", figures="4 3", color=BLUE)
        name.set_x(notes[0].get_center()[0])
        self.play(FadeIn(name), run_time=0.3)
        self.say("chord")
        add_pitches_sound(self, list(V43_PASSING), duration=2.2)
        self.wait(2.4)
        self.settle()

        # {[4]} Checkpoint: the old theory says accidental — Schoenberg says chord
        self.say("theory")
        sound_parts(self, figure, color=BLUE)
        chord.set_color(BLUE)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class NeighborTones(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the tonic held — E steps up to F and back
        self.title(tag=True)
        staff = system([I_ON_E, I_ON_E, I_ON_E], width=12.0)
        held = VGroup(*(staff.tie(i, v, color=MUTED) for i in (0, 1) for v in ("bass", "tenor", "alto")))
        self.play(FadeIn(staff), FadeIn(held), FadeIn(staff.numerals(["I", "I", "I"])), run_time=0.5)
        upper = staff.note_between(0, "soprano", "F5", color=HIGHLIGHT)
        self.play(FadeIn(upper, scale=0.8), run_time=0.3)

        def wave(i, pitch, mob):
            return [(0.0, BEAT, ("E5",), staff.voice(i, "soprano")), (BEAT, 0.7 * BEAT, (pitch,), mob),
                    (1.7 * BEAT, 1.4 * BEAT, ("E5",), staff.voice(i + 1, "soprano")),
                    (0.0, 3.1 * BEAT, I_ON_E[:3], None)]

        self.say("upper")
        sound_parts(self, wave(0, "F5", upper))
        self.settle()

        # {[2]} Checkpoint: a chromatic lower neighbour — D sharp
        lower = staff.note_between(1, "soprano", "D#5", frac=0.62, color=BLUE)
        self.play(FadeIn(lower, scale=0.8), run_time=0.3)
        self.say("lower")
        sound_parts(self, wave(1, "D#5", lower), color=BLUE)
        lower.set_color(BLUE)
        self.settle()
        self.clear_stage()

        # {[3]} Checkpoint: the trill — neighbour tones in a chain, written out
        tokens = ["E5:16", "F5:16"] * 3 + ["D5:16", "E5:16", "E5:2"]
        trill = EngravedSnippet(snippet(token_spec("2/4", tokens)), staff_space=0.42, center=(0.0, 0.5))
        events, cues, _ = token_events(tokens, 0.9, velocity=72, length=0.95)
        self.play(FadeIn(trill), run_time=0.5)
        self.say("trill")
        perform(self, events, note_cues(trill, cues))
        self.wait(0.3)
        perform(self, events, note_cues(trill, cues))
        self.settle(0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class TheAnticipation(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; V to I — C sounds early, the chord follows
        self.title(tag=True)
        staff = system([V_RISE, I_RISE, V_RISE, SUS_RISING, I_RISE])
        early = staff.note_between(0, "soprano", "C5", frac=0.62, color=HIGHLIGHT)
        first = VGroup(staff.frame, staff.chord(0), staff.chord(1), early)
        self.play(FadeIn(first), FadeIn(staff.numeral(0, "V")), FadeIn(staff.numeral(1, "I")), run_time=0.5)
        tag_early = label_above(staff, early, self.t("early"), HIGHLIGHT)
        self.play(FadeIn(tag_early), run_time=0.3)
        # the V chord's lower voices sound on under the early C
        anticipation = [(0.0, 1.3 * BEAT, ("B4",), staff.voice(0, "soprano")),
                        (0.0, 2 * BEAT, V_RISE[:3], others(staff, 0, ("soprano",))),
                        (1.3 * BEAT, 0.7 * BEAT, ("C5",), early),
                        (2 * BEAT, 1.6 * BEAT, I_RISE, staff.chord(1))]
        self.say("anticipation")
        sound_parts(self, anticipation)
        self.settle()

        # {[2]} Checkpoint: the mirror — B held late over the I chord
        late_tie = staff.tie(2, "soprano", color=MUTED)
        held = VGroup(*(staff.tie(3, v, color=MUTED) for v in ("bass", "tenor", "alto")))
        for v in ("bass", "tenor", "alto"):
            staff.voice(4, v).set_color(MUTED)
        second = VGroup(staff.chord(2), staff.chord(3), staff.chord(4), late_tie, held)
        self.play(FadeIn(second), FadeIn(staff.numeral(2, "V")), FadeIn(staff.numeral(3, "I")), run_time=0.5)
        tag_late = staff.above(3, self.t("late"), color=BLUE, size=30)
        tag_late.set_y(tag_early.get_y())
        self.play(FadeIn(tag_late), run_time=0.3)
        suspension = [(0.0, BEAT, V_RISE[:3], others(staff, 2, ("soprano",))), (0.0, 2 * BEAT, ("B4",), None),
                      (0.0, BEAT, None, staff.voice(2, "soprano")), (BEAT, BEAT, None, staff.voice(3, "soprano")),
                      (BEAT, 2.6 * BEAT, I_RISE[:3], None), (BEAT, BEAT, None, others(staff, 3, ("soprano",))),
                      (2 * BEAT, 1.6 * BEAT, ("C5",), staff.voice(4, "soprano"))]
        self.say("mirror")
        sound_parts(self, suspension, color=BLUE)
        self.settle()

        # {[3]} Checkpoint: nothing more to say
        self.say("nothing")
        sound_parts(self, anticipation)
        self.wait(0.3)
        sound_parts(self, suspension, color=BLUE)
        self.settle(0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class TheNinthChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the dominant seventh — thirds stacked on G
        self.title(tag=True)
        staff = ChordStaff([V7_STACK, V9, I_NINTH], width=11.0)
        names = staff.numerals([("V", "7"), ("V", "9"), "I"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(names[0]), run_time=0.5)
        self.say("seventh")
        add_pitches_sound(self, list(V7_STACK), duration=2.0)
        self.wait(2.2)
        self.settle()

        # {[2]} Checkpoint: one third more — A, the ninth: five tones
        ninth = extra_head(staff, 0, "A4", color=HIGHLIGHT)
        self.play(FadeIn(ninth, shift=DOWN * 0.1), run_time=0.4)
        self.say("ninth")
        add_pitches_sound(self, list(NINTH_STACK), duration=2.4)
        self.wait(2.6)
        self.settle()

        # {[3]} Checkpoint: four voices — the fifth, D, is left out
        staff.voice(0, "alto").set_color(MUTED)
        staff.voice(1, "soprano").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.chord(1)), FadeIn(names[1]), run_time=0.4)
        self.say("four")
        add_pitches_sound(self, list(V9), duration=2.0)
        self.wait(2.2)
        self.settle()

        # {[4]} Checkpoint: resolution — dissonances fall, the third rises, the root leaps a fourth
        arrows = VGroup(staff.arrow(1, 2, "soprano", color=BLUE), staff.arrow(1, 2, "alto", color=BLUE),
                        staff.arrow(1, 2, "tenor", color=GREEN), staff.arrow(1, 2, "bass", color=GREEN))
        self.play(FadeIn(staff.chord(2)), FadeIn(names[2]), FadeIn(arrows), run_time=0.4)
        self.say("resolve")
        play_chords(self, staff, order=[1, 2], seconds=1.5, last=2.2)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class WatchTheFifths(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; wrong — the third left out, the fifth kept
        self.title(tag=True)
        staff = ChordStaff([V9_FIFTH, I_NINTH, V9, I_NINTH])
        names = staff.numerals([("V", "9"), "I", ("V", "9"), "I"])
        wrong = VGroup(staff.frame, staff.chord(0), staff.chord(1), names[0], names[1])
        self.play(FadeIn(wrong), run_time=0.5)
        self.say("keep")
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=1.8)
        self.settle()

        # {[2]} Checkpoint: D and A fall together — parallel fifths
        # brackets join D and A; the "5th" names sit above the system, off the staff lines
        fifths = VGroup(*(VGroup(staff.interval(i, "tenor", "soprano", None, color=RED),
                                 staff.above(i, self.t("fifth"), color=RED)) for i in (0, 1)))
        for i in (0, 1):
            staff.voice(i, "tenor").set_color(RED)
            staff.voice(i, "soprano").set_color(RED)
        self.play(FadeIn(fifths), run_time=0.4)
        self.say("fifths", color=RED)
        play_chords(self, staff, order=[0, 1], seconds=1.4, last=1.8, color=RED)
        self.settle()

        # {[3]} Checkpoint: right — the fifth left out, the ninth falls alone
        right = VGroup(staff.chord(2), staff.chord(3), names[2], names[3])
        for i in (2, 3):
            staff.voice(i, "soprano").set_color(GREEN)
        good = staff.above(2, self.t("good"), color=GREEN)
        self.play(FadeIn(right), FadeIn(good), run_time=0.4)
        self.say("omit")
        play_chords(self, staff, order=[2, 3], seconds=1.4, last=2.0)
        self.settle(0.4)

        # {[4]} Checkpoint: remember
        self.remember()


class TheInversionThatDidNotExist(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a ninth chord with its ninth in the bass
        self.title(tag=True)
        staff = ChordStaff([V9_NINTH_BASS, I64_NINTH, V_AFTER], width=11.0)
        staff.voice(0, "bass").set_color(HIGHLIGHT)
        tag = staff.above(0, self.t("bass-tag"), color=HIGHLIGHT)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(tag), run_time=0.5)
        self.say("bass")
        add_pitches_sound(self, list(V9_NINTH_BASS), duration=2.4)
        self.wait(2.6)
        self.settle()

        # {[2]} Checkpoint: theory's verdict — its plain resolution is a six-four chord
        names = staff.numerals([None, ("I", "6 4"), "V"])
        self.play(FadeIn(staff.chord(1)), FadeIn(staff.chord(2)), FadeIn(names), run_time=0.4)
        self.say("theory")
        play_chords(self, staff, seconds=1.4, last=1.8)
        staff.voice(0, "bass").set_color(HIGHLIGHT)
        self.settle()

        # {[3]} Checkpoint: the sextet refused — one cannot perform what does not exist
        staff.light(0, RED)
        self.caption("refused", color=RED)
        self.caption("exist", color=RED)

        # {[4]} Checkpoint: performed years later — nobody noticed
        staff.light(0, GREEN)
        self.say("noticed")
        play_chords(self, staff, seconds=1.4, last=2.0, color=GREEN)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()
