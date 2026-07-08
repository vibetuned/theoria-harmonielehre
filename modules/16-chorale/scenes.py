"""Module 16 lessons: chorale harmonization (the melody comes first) and
the closes (Schlüsse — one function, many dresses).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/16-chorale/scenes.py TheChorale -w -l
"""

from manimlib import (
    DOWN,
    UP,
    FadeIn,
    FadeOut,
    Scene,
    Text,
    Transform,
    VGroup,
    Write,
)

from theoria.audio import (
    add_chord_sequence_sound,
    add_pitches_sound,
    add_sequence_sound,
)
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.staff import (
    STAFF_REFERENCE,
    grand_staff_for,
    place_satb,
)
from theoria.theme import BLUE, HIGHLIGHT, MUTED, ORANGE


def _grand(scene, n_slots):
    """Grand staff sized for n chord slots; returns (staves, xs)."""
    staves, xs = grand_staff_for(n_slots)
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(
        Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
    )
    return staves, xs


def _melody_note(staves, pitch, x):
    """A soprano notehead alone on the treble staff (the given melody)."""
    staff = staves["treble"]
    step = diatonic_steps_from(pitch, STAFF_REFERENCE["treble"])
    head = Notehead("half", staff_space=staff.staff_space)
    staff.place(head, x, step)
    return VGroup(staff.ledger_lines(x, step), head)


def _label(staves, text, x, **kwargs):
    label = Text(text, font_size=24, **kwargs)
    label.move_to(staves["bass"].point_for(x + 0.7, -6))
    return label


def _chord(scene, staves, pitches, x, label_text, sound=True, duration=1.2):
    heads, extras = place_satb(staves, pitches, x)
    label = _label(staves, label_text, x)
    if sound:
        add_pitches_sound(scene, list(pitches), duration=duration)
    scene.play(
        FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
        FadeIn(label),
        run_time=0.8,
    )
    return heads, VGroup(extras, label)


def _phrase(scene, staves, phrase, xs, duration=0.9):
    extras = VGroup()
    for (label_text, pitches), x in zip(phrase, xs):
        heads, extra = _chord(scene, staves, pitches, x, label_text, duration=duration)
        extras.add(extra)
        extras.add(VGroup(*heads.values()))
    return extras


# harmonize_melody(['C5','C5','F5','G5','G5','G5','F5','E5'], 'C') —
# verified against the rules; the melody row is the fixed soprano.
CHORALE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("ii", ("D3", "F4", "A4", "F5")),
    ("V", ("G2", "D4", "B4", "G5")),
    ("I", ("C3", "E4", "C5", "G5")),
    ("iii", ("E3", "E4", "B4", "G5")),
    ("IV", ("F3", "C4", "A4", "F5")),
    ("I", ("C3", "C4", "G4", "E5")),
)


class TheChorale(Scene):
    def construct(self):
        # {[1]} Checkpoint: the given melody, one harmony per half note
        title = Text("The chorale: the melody comes first", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 8)
        melody = [pitches[3] for _, pitches in CHORALE]
        add_sequence_sound(self, melody, note_duration=0.6)
        melody_heads = VGroup()
        for pitch, x in zip(melody, xs):
            head = _melody_note(staves, pitch, x)
            melody_heads.add(head)
            self.play(FadeIn(head, scale=0.8), run_time=0.55)
        fermata = SmuflGlyph("fermataAbove", staff_space=staves["treble"].staff_space)
        staves["treble"].place(fermata, xs[-1], 12)
        self.play(FadeIn(fermata))

        # {[2]} Checkpoint: every half note an open question; the fermata marks the close
        questions = {x: _label(staves, "?", x, color=MUTED) for x in xs}
        caption = Text("one harmony per half note — all still open", font_size=26)
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(VGroup(*questions.values())), FadeIn(caption))
        self.wait(1.2)

        # {[3]} Checkpoint: the close first — what can the last tone carry?
        cands = Text("E: third of I · root of iii · fifth of vi", font_size=26,
                     color=HIGHLIGHT)
        cands.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(Transform(caption, cands))
        closing_label = _label(staves, "I", xs[-1], color=HIGHLIGHT)
        self.play(Transform(questions[xs[-1]], closing_label))
        label_text, pitches = CHORALE[-1]
        add_pitches_sound(self, list(pitches), duration=1.4)
        heads, extras = place_satb(staves, pitches[:3], xs[-1])
        self.play(FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8))
        self.wait(0.8)

        # {[4]} Checkpoint: back to front — F forces a plagal close, IV to I
        plagal = Text("F belongs to no dominant chord — the close is plagal: IV–I",
                      font_size=26, color=ORANGE)
        plagal.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(Transform(caption, plagal))
        label_text, pitches = CHORALE[-2]
        add_pitches_sound(self, list(pitches), duration=1.2)
        heads, extras = place_satb(staves, pitches[:3], xs[-2])
        self.play(
            FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
            Transform(questions[xs[-2]], _label(staves, label_text, xs[-2],
                                                color=ORANGE)),
        )
        self.wait(0.8)

        # {[5]} Checkpoint: the remaining slots settle, still working backwards
        backwards = Text("backwards, tone by tone: root or fifth more often than third",
                         font_size=26)
        backwards.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(Transform(caption, backwards))
        for i in range(len(CHORALE) - 3, -1, -1):
            label_text, pitches = CHORALE[i]
            add_pitches_sound(self, list(pitches), duration=0.9)
            heads, extras = place_satb(staves, pitches[:3], xs[i])
            self.play(
                FadeIn(VGroup(extras, *heads.values()), lag_ratio=0.15, scale=0.8),
                Transform(questions[xs[i]], _label(staves, label_text, xs[i])),
                run_time=0.7,
            )
        self.wait(0.6)

        # {[6]} Checkpoint: hear it whole — verse-ends form one large cadence
        whole = Text("in a full chorale, the verse-ends form one large cadence",
                     font_size=26, color=BLUE)
        whole.next_to(staves["bass"].lines, DOWN, buff=1.2)
        add_chord_sequence_sound(self, [list(p) for _, p in CHORALE],
                                 chord_duration=1.0)
        self.play(Transform(caption, whole))
        self.wait(8.5)


# realize_phrase — all verified against the rules
A_IV = (
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
A_II = (
    ("ii", ("D3", "F4", "A4", "D5")),
    ("V", ("G3", "G4", "B4", "D5")),
    ("I", ("C4", "G4", "C5", "E5")),
)
A_VI = (
    ("vi", ("A2", "E4", "A4", "C5")),
    ("V", ("G2", "G4", "B4", "D5")),
    ("I", ("C3", "G4", "C5", "E5")),
)
VAR_II6 = (
    ("ii6", ("F3", "D4", "A4", "D5")),
    ("V", ("G3", "B3", "G4", "D5")),
    ("I", ("C3", "C4", "G4", "E5")),
)
VAR_V7 = (
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V7", ("G3", "F4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
VAR_BORROWED = (
    ("iv", ("F3", "F4", "A-4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
FULL64 = (
    ("IV", ("F3", "F4", "A4", "C5")),
    ("I6/4", ("G3", "E4", "G4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
PLAGAL = (
    ("V", ("G2", "D4", "G4", "B4")),
    ("I", ("C3", "C4", "G4", "E5")),
    ("IV", ("F2", "C4", "A4", "F5")),
    ("I", ("C3", "C4", "G4", "E5")),
)


class TheCloses(Scene):
    def construct(self):
        # {[1]} Checkpoint: title — few periods, much lighter punctuation
        title = Text("The closes: one function, many dresses", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 9)

        # {[2]} Checkpoint: group A — the authentic closes, through IV, ii, vi
        caption = Text("group A, the authentic closes: IV–V–I, ii–V–I, vi–V–I",
                       font_size=26)
        caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(FadeIn(caption))
        a_rows = VGroup()
        for phrase, sl in ((A_IV, xs[0:3]), (A_II, xs[3:6]), (A_VI, xs[6:9])):
            a_rows.add(_phrase(self, staves, phrase, sl))
        self.wait(0.8)
        self.play(FadeOut(a_rows))

        # {[3]} Checkpoint: variation — inversion, seventh, borrowed tone
        dress = Text("same function, new dress: ii6 · V7 · iv from minor",
                     font_size=26, color=HIGHLIGHT)
        dress.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(Transform(caption, dress))
        var_rows = VGroup()
        for phrase, sl in ((VAR_II6, xs[0:3]), (VAR_V7, xs[3:6]),
                           (VAR_BORROWED, xs[6:9])):
            var_rows.add(_phrase(self, staves, phrase, sl))
        self.wait(0.8)
        self.play(FadeOut(var_rows))

        # {[4]} Checkpoint: the fullest dress — the cadential six-four
        full = Text("the fullest form: IV — I6/4 announces V — I", font_size=26,
                    color=BLUE)
        full.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(Transform(caption, full))
        full_row = _phrase(self, staves, FULL64, xs[2:6], duration=1.1)
        self.wait(1.0)
        self.play(FadeOut(full_row))

        # {[5]} Checkpoint: the plagal close — often a necessity in chorales
        plagal = Text("when the melody refuses V: the plagal close, IV–I",
                      font_size=26, color=ORANGE)
        plagal.next_to(staves["bass"].lines, DOWN, buff=1.2)
        self.play(Transform(caption, plagal))
        plagal_row = _phrase(self, staves, PLAGAL, xs[2:6], duration=1.1)
        self.wait(1.0)
        self.play(FadeOut(plagal_row))

        # {[6]} Checkpoint: the names matter less than the job
        closing = Text("separate phrases without sealing them —\n"
                       "the cadence is for the end", font_size=28)
        closing.next_to(staves["bass"].lines, DOWN, buff=1.0)
        self.play(Transform(caption, closing))
        self.wait(2.0)
