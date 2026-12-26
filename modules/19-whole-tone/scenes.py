"""Module 19 lessons — the course's finale (Harmonielehre ch. XX–XXII):
the whole-tone scale and where it comes from, the five- and six-part
whole-tone chords and their resolutions, the fourth chords, many-tone
chords spread wide, and the book's last word (Klangfarbenmelodie).

One idea per video; every word on screen comes from content/<lang>/.
Four-part chords shown are listed in CHORD_EXAMPLES (checked against
theoria.rules.schoenberg by tests/test_scene_examples.py). Most chords
here have five, six or twelve tones, which the four-part checker cannot
take: their module-level constants are checked instead by
tests/test_module19.py (whole-tone sets, perfect-fourth stacks, strict
resolutions by half step or hold).

Kit gap worked around here: `ManyStaff` — ChordStaff's grand staff with
columns of any size (ChordStaff places exactly four voices); and
`add_colour_sound` — the audio kit plays piano only, the last lesson
needs a few orchestral colours (GM programs via mido + FluidSynth).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/19-whole-tone/scenes.py TheWholeToneScale -w -l
"""

import hashlib
from pathlib import Path

import numpy as np
from manimlib import RIGHT, UP, Arrow, FadeIn, FadeOut, Line, ReplacementTransform, VGroup

from theoria.audio import add_events_sound
from theoria.core.examples import load_example
from theoria.core.pitches import diatonic_steps_from
from theoria.core.spelling import midi_number
from theoria.notation.chords import _ACCIDENTAL, ChordStaff, _parse, key_alterations
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.lesson import (
    STAGE_BOTTOM,
    STAGE_TOP_TAGGED,
    Keyboard,
    LessonScene,
    NoteRow,
    bold,
    bracket,
    engraved,
    note_top,
    light,
    lit_play,
    play_row,
    step_marks,
    words,
)
from theoria.notation.staff import STAFF_REFERENCE
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, ORANGE, RED

EXAMPLES = Path(__file__).parent / "examples"

# --- the material (pitch names, music21 spelling) --------------------------

# ex. 317: the scale on C (the book spells G sharp / A sharp, with A flat
# and B flat in brackets)
WHOLE_TONE_C = ["C4", "D4", "E4", "F#4", "G#4", "A#4", "C5"]

# ex. 318: over a held augmented triad the melody halves each major third
AUG_TRIAD = ("C3", "E3", "G#3")
AUG_MELODY = ["C4", "D4", "E4", "F#4", "G#4", "A#4", "C5"]
PASSING = (1, 3, 5)  # melody indices that are passing tones

# ex. 325: the scales on D, E flat and E — the third repeats the first
SCALE_ON_D = ["D4", "E4", "F#4", "G#4", "A#4", "C5"]
SCALE_ON_EB = ["E-4", "F4", "G4", "A4", "B4", "C#5"]
SCALE_ON_E = ["E4", "F#4", "G#4", "B-4", "C5", "D5"]

# ex. 319-320: augmented triad + seventh (V7 with raised fifth) + ninth
AUG_TRIAD_G = ("G2", "B3", "D#4")
V7_SHARP5 = ("G2", "B3", "D#4", "F4")
FIVE_PART = ("G2", "B3", "D#4", "F4", "A4")
WHOLE_TONE_G = ["G4", "A4", "B4", "C#5", "D#5", "F5"]
MISSING = 3  # C sharp: the one tone the five-part chord lacks

# ex. 318 a-d -> 321: three figures far apart, then side by side, then at once
FIGURES = ["C4", "D4", "E4", None, "E4", "F#4", "G#4", None, "G#4", "A#4", "C5"]
CLOSE_SCALE = ["C4", "D4", "E4", "F#4", "G#4", "A#4", "C5"]
CLUSTER = ["C4", "D4", "E4", "F#4", "G#4", "A#4"]

# ex. 321-323: the ninth chord on G, fifth doubled; one D lowered, one
# raised -> all six tones; resolved like any dominant (every voice by step
# or half step, the bass a fifth down)
NINTH_DOUBLED = ("G3", "D4", "F4", "B4", "D5", "A5")
SIX_PART = ("G3", "D-4", "F4", "B4", "D#5", "A5")
SIX_RESOLUTION = ("C3", "C4", "E4", "C5", "E5", "G5")

# ex. 326: each of the six tones as a dominant root -> six major triads.
# The same six tones (spelled G A B C# D# F) voiced over each root; the
# root E-flat is the D sharp, respelled for its leap to A flat.
SIX_DOORS = (
    ("G", ("G3", "C#4", "F4", "B4", "D#5", "A5"), ("C3", "C4", "E4", "C5", "E5", "G5"), "c"),
    ("A", ("A2", "D#3", "G3", "C#4", "F4", "B4"), ("D2", "D3", "F#3", "D4", "F#4", "A4"), "d"),
    ("B", ("B2", "F3", "A3", "D#4", "G4", "C#5"), ("E2", "E3", "G#3", "E4", "G#4", "B4"), "e"),
    ("C#", ("C#3", "G3", "B3", "F4", "A4", "D#5"), ("F#2", "F#3", "A#3", "F#4", "A#4", "C#5"), "fs"),
    ("D#", ("E-3", "A3", "C#4", "G4", "B4", "F5"), ("A-2", "A-3", "C4", "A-4", "C5", "E-5"), "ab"),
    ("F", ("F3", "B3", "D#4", "A4", "C#5", "G5"), ("B-2", "B-3", "D4", "B-4", "D5", "F5"), "bb"),
)

# ex. 332 / 336: fourth over fourth, three to six tones (the six-tone form
# of ex. 336, B-E-A-D-G-C, with its minor ninth B-C)
QUARTAL = ("B2", "E3", "A3", "D4", "G4", "C5")
QUARTAL_STACKS = [QUARTAL[:n] for n in (3, 4, 5, 6)]

# p. 487: eleven fourths reach all twelve tones (one enharmonic seam, A flat
# to C sharp, where the stack crosses into the treble); p. 502: spread wide
# they sound soft — packed together, harsh
TWELVE_FOURTHS = ("C2", "F2", "B-2", "E-3", "A-3", "C#4", "F#4", "B4", "E5", "A5", "D6", "G6")
CHROMATIC_CLUSTER = ("C4", "C#4", "D4", "D#4", "E4", "F4", "F#4", "G4", "G#4", "A4", "A#4", "B4")

# ex. 328: Beethoven, Pastoral Symphony, finale — the horn over F-C-G
PASTORAL_XML = "ex328-pastoral.musicxml"
PASTORAL_SPQ = 0.6  # seconds per quarter
# (start q, pitches, length q): horn line, then the held bass (tied over)
PASTORAL_MELODY = [
    (0, "G4", 1.5), (1.5, "C4", 1.0), (2.5, "C5", 0.5),
    (3, "G4", 1.5), (4.5, "C4", 1.0), (5.5, "C5", 0.5),
    (6, "G4", 0.5), (6.5, "C4", 0.5), (7, "C5", 0.5), (7.5, "G4", 0.5), (8, "C4", 0.5), (8.5, "C5", 0.5),
    (9, "G4", 0.5), (9.5, "C4", 0.5), (10, "C5", 0.5), (10.5, ("F4", "A4"), 0.5), (11, "C4", 0.5), (11.5, "C5", 1.0),
]
PASTORAL_BASS = [(0, ("F2", "C3", "G3"), 10.5), (10.5, ("F2", "C3", "A3"), 2.0)]

# the last lesson: a melody of pitches, then one pitch in changing colours
PITCH_MELODY = ["E4", "G4", "A4", "C5"]
COLOUR_PITCH = "G4"
COLOURS = (("flute", 73), ("clarinet", 71), ("horn", 60), ("oboe", 68), ("cello", 42))

CHORD_EXAMPLES = {
    # TheFivePartChord: the dominant seventh with raised fifth, alone
    # (label unparsable by design: no seventh-preparation check applies)
    "seventh-raised-fifth": {"key": "C", "connect": False, "chords": [("V7♯5", V7_SHARP5)]},
    # FourthChords: the four-tone stack is the one four-part sound there
    "four-tone-fourths": {"key": "C", "connect": False, "chords": [("Q4", QUARTAL[:4])]},
}


# ---------------------------------------------------------------------------
# local helpers (kit gaps)


class ManyStaff(ChordStaff):
    """ChordStaff's grand staff (brace, clefs, signatures, fitting) holding
    columns of ANY size — five, six or twelve tones. Tones from middle C up
    go to the treble staff, lower ones to the bass; seconds and unisons step
    aside and accidentals stack in columns by ChordStaff's rules.
    `tones[i]` lists column i's tone groups in the order given."""

    def __init__(self, columns, key="C", bounds=(STAGE_TOP_TAGGED, STAGE_BOTTOM), numeral_room=0.75, **kwargs):
        super().__init__([None] * len(columns), key=key, bounds=None, **kwargs)
        self.columns = [list(c) for c in columns]
        alterations = key_alterations(key)
        self.tones = []
        for i, column in enumerate(self.columns):
            groups = self._place_tones(column, self.xs_ss[i], alterations)
            self.tones.append(groups)
            self.voices[i] = groups
            for group in groups:
                self.add(group)
        if bounds is not None:
            self.fit(*bounds, numeral_room=numeral_room)

    def _place_tones(self, pitches, x_ss, alterations):
        ss, head_w = self.staff_space, 1.7
        placed = [None] * len(pitches)
        for name in ("treble", "bass"):
            staff, reference = self.staves[name], STAFF_REFERENCE[name]
            members = [(k, p) for k, p in enumerate(pitches) if (midi_number(p) >= 60) == (name == "treble")]
            members.sort(key=lambda kp: (diatonic_steps_from(kp[1], reference), midi_number(kp[1])))
            accidentals, previous, shifted = [], None, False
            for k, pitch in members:
                step = diatonic_steps_from(pitch, reference)
                dx = 0.0
                if previous is not None and step - previous <= 1 and not shifted:
                    dx, shifted = head_w * 0.95, True
                else:
                    shifted = False
                previous = step
                head = Notehead("whole", staff_space=ss, color=INK)
                staff.place(head, x_ss + dx, step)
                group = VGroup(head, staff.ledger_lines(x_ss + dx, step, head_width_ss=head_w * 0.8))
                letter, alter = _parse(pitch)
                if alter != alterations.get(letter, 0):
                    accidentals.append((step, alter, group))
                placed[k] = group
            columns: list[list[int]] = []
            for step, alter, group in sorted(accidentals, key=lambda a: -a[0]):
                column = 0
                while column < len(columns) and any(abs(step - s) < 6 for s in columns[column]):
                    column += 1
                if column == len(columns):
                    columns.append([])
                columns[column].append(step)
                glyph = SmuflGlyph(_ACCIDENTAL[alter], staff_space=ss, color=INK)
                staff.place(glyph, x_ss - 1.5 - 1.25 * column, step)
                group.add(glyph)
        return placed

    def column(self, i: int) -> VGroup:
        return VGroup(*(g for g in self.tones[i] if g is not None))

    def tone(self, i: int, pitch: str) -> VGroup:
        return self.tones[i][self.columns[i].index(pitch)]

    def pitches(self, i: int) -> list[str]:
        return list(self.columns[i])


def sound_columns(scene, staff: ManyStaff, order, seconds=1.4, last=2.2, color=HIGHLIGHT, velocity=None):
    """Sound columns back to back, each lit while it sounds; afterwards every
    tone gets its own colour back."""
    durations = [seconds] * (len(order) - 1) + [last]
    events, t = [], 0.0
    for i, d in zip(order, durations):
        event = (t, tuple(staff.columns[i]), d * 0.97)
        events.append(event + ((velocity,) if velocity else ()))
        t += d
    add_events_sound(scene, events)
    for i, d in zip(order, durations):
        before = [g[0].get_fill_color() for g in staff.tones[i]]
        staff.column(i).set_color(color)
        scene.wait(d)
        for group, c in zip(staff.tones[i], before):
            group.set_color(c)


def tone_arrow(start: VGroup, end: VGroup, color=HIGHLIGHT) -> Arrow:
    """A motion arrow from one tone's head to another's, stopping before the
    target's accidental (fill-coloured: manimgl arrows ignore stroke)."""
    a, b = start[0].get_center(), end[0].get_center()
    b = np.array([min(b[0], end.get_left()[0] - 0.02), b[1], 0.0])
    return Arrow(a, b, buff=0.22, fill_color=color, thickness=4)


def beside(group: VGroup, text: str, color=HIGHLIGHT, size=30, side=1.0):
    mob = bold(text, size, color)
    edge = group[0].get_right() if side > 0 else group.get_left()
    return mob.move_to(edge + np.array([side * (0.22 + mob.get_width() / 2), 0.0, 0.0]))


def span_bracket(low: VGroup, high: VGroup, text: str, color=RED, x=None):
    """A vertical bracket joining two tones (to name the interval)."""
    a, b = low[0].get_center(), high[0].get_center()
    x = (max(low.get_right()[0], high.get_right()[0]) + 0.25) if x is None else x
    lines = VGroup(
        Line(np.array([x, a[1], 0]), np.array([x, b[1], 0])),
        Line(np.array([x - 0.12, a[1], 0]), np.array([x, a[1], 0])),
        Line(np.array([x - 0.12, b[1], 0]), np.array([x, b[1], 0])),
    ).set_stroke(color, width=4)
    label = bold(text, 30, color).next_to(lines, RIGHT, buff=0.15)
    return VGroup(lines, label)


def add_colour_sound(scene, events, gain=0.8):
    """Events (start s, pitch, length s, GM program) — each its own colour
    on its own MIDI channel — rendered through FluidSynth and anchored at
    the scene's current time (the kit's audio is piano only)."""
    import mido

    from theoria.audio.render import _fluidsynth
    from theoria.paths import DEFAULT_SOUNDFONT, MEDIA_DIR

    digest = hashlib.md5(repr(("colour-v1", events, gain)).encode()).hexdigest()[:16]
    wav = MEDIA_DIR / "audio" / f"colour-{digest}.wav"
    if not wav.exists():
        wav.parent.mkdir(parents=True, exist_ok=True)
        ticks = 960  # one beat = one second
        timeline = []
        programs = {}
        for start, pitch, length, program in events:
            channel = programs.setdefault(program, len(programs))
            on, off = round(start * ticks), round((start + length) * ticks)
            timeline.append((on, 1, mido.Message("note_on", channel=channel, note=midi_number(pitch), velocity=84)))
            timeline.append((off, 0, mido.Message("note_off", channel=channel, note=midi_number(pitch), velocity=0)))
        timeline.sort(key=lambda item: (item[0], item[1]))
        midi = mido.MidiFile(ticks_per_beat=ticks)
        track = mido.MidiTrack()
        midi.tracks.append(track)
        track.append(mido.MetaMessage("set_tempo", tempo=1_000_000))
        for program, channel in programs.items():
            track.append(mido.Message("program_change", channel=channel, program=program))
        now = 0
        for tick, _, message in timeline:
            track.append(message.copy(time=tick - now))
            now = tick
        midi_path = wav.with_suffix(".mid")
        midi.save(str(midi_path))
        _fluidsynth(midi_path, wav, DEFAULT_SOUNDFONT, gain)
    scene.add_sound(str(wav))


# ---------------------------------------------------------------------------


class TheWholeToneScale(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; six tones, one staff, one keyboard
        self.title(tag=True)
        row = NoteRow(WHOLE_TONE_C, staff_space=0.38, spacing_ss=4.0, duration="whole")
        row.place(0.0, 1.45)
        keys = Keyboard("C4", "C5", white_width=0.95, height=2.0)
        keys.move_to(np.array([0.0, -1.3, 0.0]))
        self.play(FadeIn(row.staff), FadeIn(row.clef), FadeIn(keys), run_time=0.5)
        self.caption("six", wait=False)
        self.play(FadeIn(VGroup(*row.notes), lag_ratio=0.15), run_time=1.0)
        play_row(self, row, WHOLE_TONE_C, keyboard=keys, seconds=0.6)
        self.wait(0.8)

        # {[2]} Checkpoint: every step a whole step — two keys
        marks = step_marks(row, WHOLE_TONE_C, labels={2: self.t("whole")})
        dots = VGroup(*(keys.dot(p, BLUE) for p in WHOLE_TONE_C))
        self.caption("steps", wait=False)
        self.play(FadeIn(marks, lag_ratio=0.1), FadeIn(dots, lag_ratio=0.1), run_time=0.8)
        play_row(self, row, WHOLE_TONE_C, keyboard=keys, seconds=0.55)
        self.wait(1.2)

        # {[3]} Checkpoint: no half step, so no leading tone
        self.caption("no-leading", wait=False)
        down = list(reversed(range(len(WHOLE_TONE_C))))
        play_row(self, row, WHOLE_TONE_C, keyboard=keys, seconds=0.55, order=down)
        self.wait(2.2)

        # {[4]} Checkpoint: it grew by itself
        self.caption("grown", extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class FromTheAugmentedTriad(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the augmented triad, held
        self.title(tag=True)
        columns = [list(AUG_TRIAD) + [AUG_MELODY[0]]] + [[p] for p in AUG_MELODY[1:]]
        staff = ManyStaff(columns)
        triad = VGroup(*staff.tones[0][:3]).set_color(ORANGE)
        hold = bracket(staff.x(0) - 0.4, staff.x(len(columns) - 1) + 0.4,
                       staff.staves["bass"].get_bottom()[1] - 0.3, self.t("held"), color=ORANGE, size=28)
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.play(FadeIn(triad), FadeIn(hold), run_time=0.5)
        self.caption("triad", wait=False)
        add_events_sound(self, [(0.0, AUG_TRIAD, 2.4)])
        self.wait(2.6)
        self.wait(1.0)

        # {[2]} Checkpoint: the melody walks chord tone to chord tone
        chord_tones = [i for i in range(len(AUG_MELODY)) if i not in PASSING]
        melody = [staff.tones[i][-1] for i in range(len(AUG_MELODY))]
        for i in chord_tones:
            melody[i].set_color(ORANGE)
        self.caption("walk", wait=False)
        self.play(FadeIn(VGroup(*(melody[i] for i in chord_tones))), run_time=0.5)
        self.wait(2.5)

        # {[3]} Checkpoint: a passing tone halves each major third
        passing = VGroup(*(melody[i].set_color(BLUE) for i in PASSING))
        labels = VGroup(*(staff.above(i, self.t("passing"), size=28, color=BLUE) for i in PASSING))
        self.caption("halve", wait=False)
        self.play(FadeIn(passing), FadeIn(labels), run_time=0.5)
        seconds = 0.7
        add_events_sound(self, [(0.0, AUG_TRIAD, seconds * 7)] + [
            (k * seconds, (p,), seconds * 0.95) for k, p in enumerate(AUG_MELODY)
        ])
        for k, mob in enumerate(melody):
            before = mob[0].get_fill_color()
            mob.set_color(HIGHLIGHT)
            self.wait(seconds)
            mob.set_color(before)
        self.wait(1.4)

        # {[4]} Checkpoint: the whole-tone scale, complete
        self.caption("scale", wait=False)
        add_events_sound(self, [(0.0, AUG_TRIAD, seconds * 7)] + [
            (k * seconds, (p,), seconds * 0.95) for k, p in enumerate(AUG_MELODY)
        ])
        self.wait(seconds * 7 + 1.4)

        # {[5]} Checkpoint: remember
        self.remember()


class OnlyTwoScales(LessonScene):
    def scale(self, pitches, color, caption, keys, dots):
        row = NoteRow(pitches, staff_space=0.38, spacing_ss=3.6, duration="whole")
        row.place(0.0, 1.55)
        for note in row.notes:
            note.set_color(color)
        self.play(FadeIn(row), run_time=0.4)
        self.caption(caption, wait=False)
        play_row(self, row, pitches, keyboard=keys, seconds=0.55, keep=True, color=HIGHLIGHT)
        new = VGroup(*(keys.dot(p, color) for p in pitches))
        self.play(FadeIn(new), run_time=0.3)
        dots.add(new)
        return row

    def construct(self):
        # {[1]} Checkpoint: title; the scale on D
        self.title(tag=True)
        keys = Keyboard("C4", "E5", white_width=0.82, height=2.1)
        keys.move_to(np.array([0.0, -1.15, 0.0]))
        self.play(FadeIn(keys), run_time=0.4)
        dots = VGroup()
        row = self.scale(SCALE_ON_D, BLUE, "first", keys, dots)
        self.wait(1.6)

        # {[2]} Checkpoint: a half step higher — six new tones
        self.play(FadeOut(row), run_time=0.3)
        row = self.scale(SCALE_ON_EB, ORANGE, "second", keys, dots)
        self.wait(1.6)

        # {[3]} Checkpoint: one step higher still — the first scale again
        self.play(FadeOut(row), run_time=0.3)
        row = NoteRow(SCALE_ON_E, staff_space=0.38, spacing_ss=3.6, duration="whole")
        row.place(0.0, 1.55)
        for note in row.notes:
            note.set_color(BLUE)
        self.play(FadeIn(row), run_time=0.4)
        self.caption("third", wait=False)
        play_row(self, row, SCALE_ON_E, keyboard=keys, seconds=0.55, keep=True)
        again = VGroup(*(keys.dot(p, BLUE, radius=0.2) for p in SCALE_ON_E))
        self.play(FadeIn(again, scale=1.4), run_time=0.4)
        self.wait(2.0)

        # {[4]} Checkpoint: twelve keys, two scales
        self.play(FadeOut(again), run_time=0.3)
        self.caption("two", extra=1.0)

        # {[5]} Checkpoint: remember
        self.remember()


class TheFivePartChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the augmented triad on G
        self.title(tag=True)
        staff = ManyStaff([AUG_TRIAD_G, V7_SHARP5, FIVE_PART], width=10.5)
        self.play(FadeIn(staff.frame), run_time=0.4)
        staff.column(0).set_color(ORANGE)
        self.play(FadeIn(staff.column(0)), run_time=0.4)
        self.caption("triad", wait=False)
        sound_columns(self, staff, [0], last=2.0, color=HIGHLIGHT)
        staff.column(0).set_color(ORANGE)
        self.wait(1.4)

        # {[2]} Checkpoint: add a seventh
        for p in AUG_TRIAD_G:
            staff.tone(1, p).set_color(ORANGE)
        seventh = staff.tone(1, "F4").set_color(BLUE)
        tag7 = beside(seventh, self.t("seventh"), BLUE)
        self.play(FadeIn(staff.column(1)), FadeIn(tag7), run_time=0.5)
        self.caption("add-seventh", wait=False)
        sound_columns(self, staff, [1], last=2.0)
        self.wait(1.6)

        # {[3]} Checkpoint: add the ninth — five tones
        for p in AUG_TRIAD_G:
            staff.tone(2, p).set_color(ORANGE)
        staff.tone(2, "F4").set_color(BLUE)
        ninth = staff.tone(2, "A4").set_color(GREEN)
        tag9 = beside(ninth, self.t("ninth"), GREEN)
        self.play(FadeIn(staff.column(2)), FadeIn(tag9), run_time=0.5)
        self.caption("add-ninth", wait=False)
        sound_columns(self, staff, [2], last=2.4)
        self.wait(1.2)
        self.clear_stage()

        # {[4]} Checkpoint: five of the scale's six tones; C sharp missing
        row = NoteRow(WHOLE_TONE_G, staff_space=0.42, spacing_ss=4.2, duration="whole")
        row.place(0.0, 0.9)
        for i, note in enumerate(row.notes):
            note.set_color(MUTED if i == MISSING else GREEN)
        missing = row.label_under(MISSING, self.t("missing"), color=MUTED)
        self.play(FadeIn(row), run_time=0.5)
        self.caption("five", wait=False)
        add_events_sound(self, [(0.0, FIVE_PART, 2.2)])
        self.wait(2.4)
        self.play(FadeIn(missing), run_time=0.3)
        play_row(self, row, WHOLE_TONE_G, seconds=0.55, keep=True)
        self.wait(1.4)

        # {[5]} Checkpoint: remember
        self.remember()


class LikeToLike(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; three small figures, far apart
        self.title(tag=True)
        apart = NoteRow(FIGURES, staff_space=0.36, spacing_ss=2.8, duration="whole", left_margin_ss=4.5,
                        right_margin_ss=1.5).place(0.0, 0.8)
        groups = ((0, 1, 2), (4, 5, 6), (8, 9, 10))
        for g, color in zip(groups, (ORANGE, BLUE, GREEN)):
            for i in g:
                apart.notes[i].set_color(color)
        self.play(FadeIn(apart.staff), FadeIn(apart.clef), run_time=0.4)
        self.play(FadeIn(VGroup(*(n for n in apart.notes if n is not None)), lag_ratio=0.1), run_time=0.8)
        self.caption("apart", wait=False)
        seconds, gap = 0.45, 0.9
        events, t, order = [], 0.0, []
        for g in groups:
            for i in g:
                events.append((t, (FIGURES[i],), seconds * 0.95))
                order.append((t, i))
                t += seconds
            t += gap
        add_events_sound(self, events)
        clock = 0.0
        for start, i in order:
            self.wait(start - clock)
            clock = start
            before = apart.notes[i][0].get_fill_color()
            apart.notes[i].set_color(HIGHLIGHT)
            self.wait(seconds)
            clock += seconds
            apart.notes[i].set_color(before)
        self.wait(1.5)

        # {[2]} Checkpoint: the ear moves them close — one scale
        close = NoteRow(CLOSE_SCALE, staff_space=0.36, spacing_ss=3.4, duration="whole").place(0.0, 0.8)
        for i, color in ((0, ORANGE), (1, ORANGE), (2, ORANGE), (3, BLUE), (4, BLUE), (5, GREEN), (6, GREEN)):
            close.notes[i].set_color(color)
        sources = [apart.notes[i] for i in (0, 1, 2, 5, 6, 9, 10)]
        doubled = VGroup(apart.notes[4], apart.notes[8])
        self.caption("closer", wait=False)
        self.play(
            *(ReplacementTransform(s, close.notes[k]) for k, s in enumerate(sources)),
            FadeOut(doubled), ReplacementTransform(apart.staff, close.staff), ReplacementTransform(apart.clef, close.clef),
            run_time=1.2,
        )
        light_order = list(range(len(CLOSE_SCALE)))
        add_events_sound(self, [(k * 0.4, (p,), 0.38) for k, p in enumerate(CLOSE_SCALE)])
        light(self, close, light_order, 0.4, keep=True)
        self.wait(2.2)

        # {[3]} Checkpoint: and side by side becomes one chord
        stack = NoteRow([CLUSTER], staff_space=0.42, duration="whole", chord=True, left_margin_ss=9.0,
                        right_margin_ss=4.0).place(0.0, 0.8)
        for tone, color in zip(stack.tones(0), (ORANGE, ORANGE, ORANGE, BLUE, BLUE, GREEN)):
            tone.set_color(color)
        self.caption("stacked", wait=False)
        self.play(
            ReplacementTransform(VGroup(*close.notes), stack.notes[0]),
            ReplacementTransform(close.staff, stack.staff), ReplacementTransform(close.clef, stack.clef),
            run_time=1.2,
        )
        add_events_sound(self, [(0.0, tuple(CLUSTER), 2.4)])
        self.wait(3.0)

        # {[4]} Checkpoint: the law of concentration
        self.caption("law", extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class TheSixPartChord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a ninth chord on G, its fifth written twice
        self.title(tag=True)
        staff = ManyStaff([NINTH_DOUBLED, SIX_PART, SIX_RESOLUTION], width=11.0)
        self.play(FadeIn(staff.frame), FadeIn(staff.column(0)), run_time=0.5)
        self.caption("ninth", wait=False)
        sound_columns(self, staff, [0], last=2.2)
        staff.tone(0, "D4").set_color(BLUE)
        staff.tone(0, "D5").set_color(ORANGE)
        self.wait(1.6)

        # {[2]} Checkpoint: lower one D, raise the other
        staff.tone(1, "D-4").set_color(BLUE)
        staff.tone(1, "D#5").set_color(ORANGE)
        moves = VGroup(
            tone_arrow(staff.tone(0, "D4"), staff.tone(1, "D-4"), BLUE),
            tone_arrow(staff.tone(0, "D5"), staff.tone(1, "D#5"), ORANGE),
        )
        self.caption("split", wait=False)
        self.play(FadeIn(staff.column(1)), FadeIn(moves), run_time=0.6)
        sound_columns(self, staff, [0, 1], seconds=1.4, last=2.0)
        self.wait(1.4)

        # {[3]} Checkpoint: all six tones at once
        self.caption("six", wait=False)
        sound_columns(self, staff, [1], last=2.6, color=GREEN)
        self.wait(1.4)

        # {[4]} Checkpoint: it resolves like any dominant
        resolution = VGroup(*(  # the bass and the two altered tones
            tone_arrow(staff.tones[1][k], staff.tones[2][k], color) for k, color in ((0, GREEN), (1, BLUE), (4, ORANGE))
        ))
        self.play(FadeOut(moves), run_time=0.3)
        self.caption("resolve", wait=False)
        self.play(FadeIn(staff.column(2)), FadeIn(resolution), run_time=0.6)
        sound_columns(self, staff, [1, 2], seconds=1.6, last=2.6)
        self.wait(1.0)

        # {[5]} Checkpoint: remember
        self.remember()


class SixDoors(LessonScene):
    def doors(self):
        """One ManyStaff per door, all fitted alike so the frames coincide
        and only the columns change."""
        staffs = [ManyStaff([chord, target], width=11.0, spacing_ss=13.0, bounds=None) for _, chord, target, _ in SIX_DOORS]
        top = max(s.notes_top() for s in staffs)
        bottom = min(s.notes_bottom() for s in staffs) - 0.95
        shift = (STAGE_TOP_TAGGED + STAGE_BOTTOM) / 2 - (top + bottom) / 2
        for staff, (root, _, _, key) in zip(staffs, SIX_DOORS):
            staff.shift(UP * shift)
            staff.tones[0][0].set_color(HIGHLIGHT)
            staff.column(1).set_color(GREEN)
            staff.names = VGroup(
                bold(self.t(f"root-{root.lower().replace('#', 's')}"), 30, HIGHLIGHT),
                bold(self.t(f"to-{key}"), 30, GREEN),
            )
            for i, name in enumerate(staff.names):
                name.move_to(np.array([staff.x(i), bottom + shift + 0.45, 0.0]))
        return staffs

    def construct(self):
        # {[1]} Checkpoint: title; the six-tone chord over G
        self.title(tag=True)
        staffs = self.doors()
        staff = staffs[0]
        self.play(FadeIn(staff.frame), FadeIn(staff.column(0)), FadeIn(staff.names[0]), run_time=0.5)
        self.caption("chord", wait=False)
        sound_columns(self, staff, [0], last=2.0, color=BLUE)
        self.wait(1.2)

        # {[2]} Checkpoint: G as the root — it resolves to C
        self.caption("g", wait=False)
        self.play(FadeIn(staff.column(1)), FadeIn(staff.names[1]), run_time=0.4)
        sound_columns(self, staff, [0, 1], seconds=1.3, last=1.8, color=BLUE)
        self.wait(1.0)

        # {[3]} Checkpoint: any of its six tones can be the root
        self.caption("each", wait=False)
        for new in staffs[1:]:
            old = VGroup(staff.column(0), staff.column(1), staff.names)
            self.play(FadeOut(old), FadeIn(VGroup(new.column(0), new.column(1), new.names)), run_time=0.4)
            staff = new
            sound_columns(self, staff, [0, 1], seconds=1.1, last=1.4, color=BLUE)
        self.wait(0.6)

        # {[4]} Checkpoint: six doors, over sixty resolutions
        self.caption("sixty", extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class FourthChords(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; three tones, fourth over fourth
        self.title(tag=True)
        staff = ManyStaff(QUARTAL_STACKS, width=11.5, right_margin_ss=8.0)
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.caption("fourths", wait=False)
        for k, group in enumerate(staff.tones[0]):
            self.play(FadeIn(group, shift=UP * 0.1), run_time=0.3)
            add_events_sound(self, [(0.0, (QUARTAL[k],), 0.7)])
            self.wait(0.5)
        sound_columns(self, staff, [0], last=1.8)
        self.wait(0.6)

        # {[2]} Checkpoint: four, five, six tones
        self.caption("more", wait=False)
        for i in (1, 2, 3):
            self.play(FadeIn(staff.column(i)), run_time=0.4)
            staff.tones[i][-1].set_color(BLUE)
            sound_columns(self, staff, [i], last=1.6)
            staff.tones[i][-1].set_color(BLUE)
        self.wait(1.0)

        # {[3]} Checkpoint: the six-tone stack: a minor ninth, B against C
        low, high = staff.tone(3, "B2"), staff.tone(3, "C5")
        low.set_color(RED)
        high.set_color(RED)
        ninth = span_bracket(low, high, self.t("minor-ninth"))
        self.caption("ninth", wait=False)
        self.play(FadeIn(ninth), run_time=0.4)
        add_events_sound(self, [(0.0, ("B2", "C5"), 1.2), (1.4, QUARTAL, 2.2)])
        self.wait(3.8)
        self.wait(0.8)

        # {[4]} Checkpoint: no new system — chords like all others
        self.caption("no-system", extra=0.6)

        # {[5]} Checkpoint: remember
        self.remember()


class TheHornCall(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; Beethoven's horn call, engraved
        self.title(tag=True)
        score = engraved(load_example(EXAMPLES / PASTORAL_XML), width=13.4, max_height=5.2, y=0.45)
        self.play(FadeIn(score), run_time=0.6)
        self.caption("pastoral", wait=False)
        events = [(s * PASTORAL_SPQ, (p,) if isinstance(p, str) else p, d * PASTORAL_SPQ * 0.95)
                  for s, p, d in PASTORAL_MELODY]
        events += [(s * PASTORAL_SPQ, p, d * PASTORAL_SPQ) for s, p, d in PASTORAL_BASS]
        lit_play(self, score, events, seconds_per_quarter=PASTORAL_SPQ)
        self.wait(0.6)

        # {[2]} Checkpoint: no third — fourths and fifths over the held F, C, G
        onsets = dict(score.onset_note_ids())
        first = sorted(onsets[0], key=lambda i: note_top(score, i))  # bass chord, then the horn's G
        bass, horn = first[:-1], [first[-1]] + onsets[1.5] + onsets[2.5]
        for i in bass:
            score.note(i).set_color(ORANGE)
        for i in horn:
            score.note(i).set_color(BLUE)
        self.caption("no-third", wait=False)
        add_events_sound(self, [(0.0, ("F2", "C3", "G3"), 3.2), (0.0, ("G4",), 0.9), (0.9, ("C4",), 0.6), (1.5, ("C5",), 1.7)])
        self.wait(3.8)
        for i in bass + horn:
            score.note(i).set_color(INK)

        # {[3]} Checkpoint: the sound of untouched nature
        self.caption("nature", wait=False)
        lit_play(self, score, events, seconds_per_quarter=PASTORAL_SPQ)
        self.wait(0.4)

        # {[4]} Checkpoint: from here, the moderns' fourth chords
        self.caption("moderns", extra=0.8)

        # {[5]} Checkpoint: remember
        self.remember()


class SpreadWide(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; keep stacking fourths
        self.title(tag=True)
        staff = ManyStaff([TWELVE_FOURTHS], width=7.0, numeral_room=0.1)
        self.play(FadeIn(staff.frame), run_time=0.4)
        self.caption("stack", wait=False)
        for k, group in enumerate(staff.tones[0]):
            self.play(FadeIn(group, shift=UP * 0.08), run_time=0.22)
            add_events_sound(self, [(0.0, TWELVE_FOURTHS[: k + 1], 0.5, 60)])
            self.wait(0.3)

        # {[2]} Checkpoint: all twelve tones, spread wide — soft
        count = bold("12", 72, GREEN)
        count.move_to(np.array([staff.staves["treble"].get_right()[0] + 1.0, 0.4, 0.0]))
        self.caption("twelve", wait=False)
        self.play(FadeIn(count, scale=1.3), run_time=0.4)
        sound_columns(self, staff, [0], last=3.0, color=GREEN, velocity=58)
        self.wait(1.0)
        self.clear_stage()

        # {[3]} Checkpoint: the same twelve packed together — harsh
        keys = Keyboard("C4", "B4", white_width=1.0, height=2.6)
        keys.move_to(np.array([0.0, 0.5, 0.0]))
        self.play(FadeIn(keys), run_time=0.4)
        cluster = VGroup(*(keys.dot(p, RED, radius=0.2) for p in CHROMATIC_CLUSTER))
        self.play(FadeIn(cluster), run_time=0.3)
        self.caption("close", wait=False)
        add_events_sound(self, [(0.0, CHROMATIC_CLUSTER, 2.4, 70)])
        self.wait(3.4)
        self.clear_stage()

        # {[4]} Checkpoint: spread wide again — like distant overtones
        staff = ManyStaff([TWELVE_FOURTHS], width=7.0, numeral_room=0.1)
        staff.column(0).set_color(GREEN)
        self.play(FadeIn(staff), run_time=0.5)
        self.caption("wide", wait=False)
        add_events_sound(self, [(0.0, TWELVE_FOURTHS, 3.0, 58)])
        self.wait(3.6)

        # {[5]} Checkpoint: laws nobody knows yet
        self.caption("laws", extra=0.6)

        # {[6]} Checkpoint: remember
        self.remember()


class TheLastWord(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; a melody of pitches
        self.title(tag=True)
        row = NoteRow(PITCH_MELODY, staff_space=0.42, spacing_ss=5.0, duration="whole").place(0.0, 0.9)
        self.play(FadeIn(row), run_time=0.5)
        self.caption("pitch", wait=False)
        play_row(self, row, PITCH_MELODY, seconds=0.8)
        self.wait(1.6)
        self.clear_stage()

        # {[2]} Checkpoint: one pitch, changing colours
        tone = NoteRow([COLOUR_PITCH], staff_space=0.6, duration="whole", left_margin_ss=7.0, right_margin_ss=5.0).place(0.0, 1.1)
        palette = (BLUE, ORANGE, GREEN, HIGHLIGHT, RED)
        self.play(FadeIn(tone), run_time=0.4)
        self.caption("colour", wait=False)
        seconds = 1.5
        add_colour_sound(self, [(k * seconds, COLOUR_PITCH, seconds * 0.96, program)
                                for k, (_, program) in enumerate(COLOURS)])
        name = None
        for (key, _), color in zip(COLOURS, palette):
            new = words(self.t(key), 48, color, weight="BOLD").move_to(np.array([0.0, -1.1, 0.0]))
            tone.notes[0].set_color(color)
            if name is None:
                self.add(new)
            else:
                self.remove(name)
                self.add(new)
            name = new
            self.wait(seconds)
        tone.notes[0].set_color(INK)
        self.play(FadeOut(name), run_time=0.3)

        # {[3]} Checkpoint: Klangfarbenmelodie
        self.caption("klang", wait=False)
        add_colour_sound(self, [(k * 1.1, COLOUR_PITCH, 1.05, program) for k, (_, program) in enumerate(COLOURS)])
        for color in palette:
            tone.notes[0].set_color(color)
            self.wait(1.1)
        tone.notes[0].set_color(INK)
        self.wait(1.2)

        # {[4]} Checkpoint: the book's last line
        self.caption("theory", extra=1.0)

        # {[5]} Checkpoint: remember
        self.remember()
