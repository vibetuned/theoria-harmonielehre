"""Module 19 lessons — the course's finale: the whole-tone scale, its
five- and six-part chords, and the fourth chords, closing with the book's
last word (Klangfarbenmelodien).

Book examples engraved from examples/*.musicxml (PD 1922 scan, OMR).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/19-whole-tone/scenes.py TheWholeToneScale -w -l
"""

from pathlib import Path

from manimlib import (
    DOWN,
    ORIGIN,
    UP,
    FadeIn,
    FadeOut,
    Scene,
    Text,
    Transform,
    VGroup,
    Write,
)

from theoria.audio import add_events_sound, add_pitches_sound, add_sequence_sound
from theoria.core.examples import example_events, load_example
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.score import EngravedScore
from theoria.notation.staff import (
    ACCIDENTAL_GLYPHS,
    STAFF_REFERENCE,
    grand_staff_for,
)
from theoria.theme import BLUE, HIGHLIGHT, ORANGE

EXAMPLES = Path(__file__).parent / "examples"


def _grand(scene, n_slots):
    staves, xs = grand_staff_for(n_slots)
    treble_clef = staves["treble"].clef("gClef")
    bass_clef = staves["bass"].clef("fClef")
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(Write(treble_clef), Write(bass_clef))
    board = VGroup(
        staves["treble"].lines, staves["bass"].lines, treble_clef, bass_clef
    )
    return staves, xs, board


def _head(staves, pitch, x, staff_name=None, color=None):
    """One notehead (ledgers + accidental); staff picked by register."""
    if staff_name is None:
        staff_name = "bass" if int(pitch[-1]) <= 3 else "treble"
    staff = staves[staff_name]
    step = diatonic_steps_from(pitch, STAFF_REFERENCE[staff_name])
    group = VGroup(staff.ledger_lines(x, step))
    accidental = ACCIDENTAL_GLYPHS.get(pitch[1] if len(pitch) > 2 else "")
    if accidental:
        glyph = SmuflGlyph(accidental, staff_space=staff.staff_space)
        staff.place(glyph, x - 1.3, step)
        group.add(glyph)
    head = Notehead("half", staff_space=staff.staff_space)
    staff.place(head, x, step)
    group.add(head)
    if color is not None:
        group.set_color(color)
    return group


def _spread(scene, staves, pitches, x, label_text=None, color=None,
            sound=True, duration=1.4):
    """A many-voice chord placed by register (for 5- and 6-part sounds)."""
    group = VGroup(*[_head(staves, p, x, color=color) for p in pitches])
    label = None
    if label_text is not None:
        label = Text(label_text, font_size=24, color=color or "#FFFFFF")
        label.move_to(staves["bass"].point_for(x + 0.7, -6))
        group.add(label)
    if sound:
        add_pitches_sound(scene, list(pitches), duration=duration)
    scene.play(FadeIn(group, lag_ratio=0.1, scale=0.9), run_time=0.8)
    return group


def _bottom_caption(scene, old, text, **kwargs):
    caption = Text(text, font_size=26, **kwargs)
    caption.to_edge(DOWN, buff=0.6)
    if old is None:
        scene.play(FadeIn(caption))
        return caption
    scene.play(Transform(old, caption))
    return old


def _engraved(scene, filename, width=12.0, max_height=4.6, y_shift=0.4,
              seconds_per_quarter=0.5, wait_after=0.5):
    xml = load_example(EXAMPLES / filename)
    score = EngravedScore(xml)
    score.set_width(width)
    if score.get_height() > max_height:
        score.set_height(max_height)
    score.move_to(ORIGIN + y_shift * UP)
    events = example_events(xml, seconds_per_quarter=seconds_per_quarter)
    if events:
        add_events_sound(scene, events)
    scene.play(FadeIn(score), run_time=0.8)
    if events:
        total = max(start + dur for start, _, dur in events)
        scene.wait(max(total - 0.8 + wait_after, 0.5))
    return score


WHOLE_TONE = ["C4", "D4", "E4", "F#4", "G#4", "A#4", "C5"]
# reconstructed from the prose (ex. 321/322/323 images not in the OMR set):
# the ninth chord's fifth altered both ways gives all six tones; resolution
# to F with every voice a semitone step, a hold, or the bass's fourth
SIX_PART = ("C3", "F#3", "B-3", "E4", "G#4", "D5")
SIX_PART_RESOLUTION = ("F2", "F3", "A3", "F4", "A4", "C5")
# eleven fourths reach all twelve tones
TWELVE_QUARTAL = ["C2", "F2", "B-2", "E-3", "A-3", "D-4", "G-4", "B4",
                  "E5", "A5", "D6", "G6"]


class TheWholeToneScale(Scene):
    def construct(self):
        # {[1]} Checkpoint: nobody imported it — it grew in every head at once
        title = Text("The whole-tone scale", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(
            self, None,
            "six tones at equal distance — grown, not imported",
        )

        # {[2]} Checkpoint: the scale itself, every step alike
        caption = _bottom_caption(self, caption,
                                  "no half steps, no leading tone, every step alike",
                                  color=HIGHLIGHT)
        staves, xs, board = _grand(self, 8)
        add_sequence_sound(self, WHOLE_TONE, note_duration=0.55)
        heads = VGroup()
        for pitch, x in zip(WHOLE_TONE, xs[0:7]):
            head = _head(staves, pitch, x, staff_name="treble", color=HIGHLIGHT)
            heads.add(head)
            self.play(FadeIn(head, scale=0.8), run_time=0.5)
        self.wait(0.8)
        self.play(FadeOut(heads), FadeOut(board))

        # {[3]} Checkpoint: first ancestry — the augmented triad, halved (ex. 318)
        caption = _bottom_caption(self, caption,
                                  "over the augmented triad, a passing tone halves each third — ex. 318",
                                  color=BLUE)
        walk = _engraved(self, "ex318.musicxml", width=10.0,
                         seconds_per_quarter=0.55)
        self.play(FadeOut(walk))

        # {[4]} Checkpoint: second ancestry — V7 with augmented or omitted fifth
        caption = _bottom_caption(
            self, caption,
            "the seventh chord with augmented fifth: the same triad, wearing a seventh",
            color=BLUE,
        )
        add_events_sound(self, [
            (0.0, ("C4", "E4", "G#4"), 1.3),
            (1.3, ("C4", "E4", "G#4", "B-4"), 1.7),
        ])
        self.wait(3.4)

        # {[5]} Checkpoint: only two such scales exist (ex. 325)
        caption = _bottom_caption(self, caption,
                                  "only two such scales exist — the third repeats the first",
                                  color=ORANGE)
        both = _engraved(self, "ex325.musicxml", width=11.0,
                         seconds_per_quarter=0.5)
        self.play(FadeOut(both))

        # {[6]} Checkpoint: color for Debussy, chords for the book — one warning
        _bottom_caption(self, caption,
                        "Debussy hears color; the book treats chords as chords —\n"
                        "use nothing else and every characteristic softens. Invent, do not calculate.")
        self.wait(2.6)


class FivePartChords(Scene):
    def construct(self):
        # {[1]} Checkpoint: the chords grow by concentration
        title = Text("Five-part whole-tone chords", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(self, None,
                                  "the chords grow as the scale did — by concentration")
        staves, xs, board = _grand(self, 8)

        # {[2]} Checkpoint: aug triad + seventh, then the ninth — five of six tones
        caption = _bottom_caption(self, caption,
                                  "the augmented seventh chord grows a ninth: five of the six tones",
                                  color=HIGHLIGHT)
        _spread(self, staves, ("C3", "E4", "G#4", "B-4"), xs[1],
                label_text="V7♯5", duration=1.3)
        _spread(self, staves, ("C3", "E4", "G#4", "B-4", "D5"), xs[3],
                label_text="+9", color=HIGHLIGHT, duration=1.6)
        self.wait(0.8)

        # {[3]} Checkpoint: what sounded in succession soon sounds at once
        caption = _bottom_caption(
            self, caption,
            "the ear joins like to like: heard in succession, soon heard at once",
            color=BLUE,
        )
        melody = ["C4", "D4", "E4", "F#4", "G#4", "A#4"]
        add_events_sound(
            self,
            [(i * 0.45, (p,), 0.45) for i, p in enumerate(melody)]
            + [(3.0, ("C3", "E4", "G#4", "B-4", "D5"), 1.8)],
        )
        self.wait(5.2)

        # {[4]} Checkpoint: Pelleas — augmented triads in contrary motion
        caption = _bottom_caption(
            self, caption,
            "Pelleas: augmented triads advance in contrary motion —\n"
            "every other sonority is a whole-tone chord",
            color=ORANGE,
        )
        add_events_sound(self, [
            (0.0, ("C3", "E3", "G#3", "C5", "E5", "G#5"), 1.4),
            (1.4, ("B-2", "D3", "F#3", "D5", "F#5", "A#5"), 1.4),
            (2.8, ("A-2", "C3", "E3", "E5", "G#5", "C6"), 1.8),
        ])
        self.wait(5.0)

        # {[5]} Checkpoint: resolution is inherited
        _bottom_caption(self, caption,
                        "resolution is inherited: altered tones continue, the seventh falls, the root leaps")
        add_events_sound(self, [
            (0.0, ("G2", "B3", "F4", "A4", "D#5"), 1.4),
            (1.4, ("C3", "C4", "E4", "G4", "E5"), 1.8),
        ])
        self.wait(3.6)


class SixPartChords(Scene):
    def construct(self):
        # {[1]} Checkpoint: the scale sounded at once
        title = Text("Six-part whole-tone chords", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(self, None,
                                  "one chord with all six tones — the scale at once")
        staves, xs, board = _grand(self, 8)

        # {[2]} Checkpoint: the origin — the ninth chord's fifth, split both ways
        caption = _bottom_caption(self, caption,
                                  "alter the ninth chord's fifth upward AND downward: six tones",
                                  color=HIGHLIGHT)
        ninth = _spread(self, staves, ("C3", "E4", "B-4", "D5"), xs[1],
                        label_text="V9", duration=1.3)
        fifth = _head(staves, "G4", xs[1], staff_name="treble")
        self.play(FadeIn(fifth))
        self.wait(0.6)
        split = VGroup(
            _head(staves, "F#4", xs[1], staff_name="treble", color=HIGHLIGHT),
            _head(staves, "G#4", xs[1], staff_name="treble", color=HIGHLIGHT),
        )
        add_pitches_sound(self, ["C3", "E4", "F#4", "G#4", "B-4", "D5"],
                          duration=1.8)
        self.play(Transform(fifth, split))
        self.wait(1.2)

        # {[3]} Checkpoint: it resolves like any dominant
        caption = _bottom_caption(self, caption,
                                  "and it resolves like any dominant: semitone steps, the bass's fourth",
                                  color=BLUE)
        add_events_sound(self, [
            (0.0, SIX_PART, 1.5),
            (1.5, SIX_PART_RESOLUTION, 1.9),
        ])
        all_six = _spread(self, staves, SIX_PART, xs[4], label_text="all six",
                          color=BLUE, sound=False)
        resolution = _spread(self, staves, SIX_PART_RESOLUTION, xs[6],
                             label_text="F", sound=False)
        self.wait(1.6)
        self.play(FadeOut(board), FadeOut(ninth), FadeOut(fifth),
                  FadeOut(all_six), FadeOut(resolution))

        # {[4]} Checkpoint: six doors — resolutions into major triads (ex. 326)
        caption = _bottom_caption(self, caption,
                                  "every tone can be a dominant root: six resolutions into major triads",
                                  color=ORANGE)
        doors = _engraved(self, "ex326.musicxml", width=11.5,
                          seconds_per_quarter=0.5)
        self.play(FadeOut(doors))

        # {[5]} Checkpoint: the catalogue — over sixty resolutions (ex. 327)
        caption = _bottom_caption(self, caption,
                                  "and six of every other kind — over sixty resolutions, strictly treated",
                                  color=ORANGE)
        catalogue = _engraved(self, "ex327.musicxml", width=12.5,
                              seconds_per_quarter=0.45)
        self.play(FadeOut(catalogue))

        # {[6]} Checkpoint: wait until you know your gift
        _bottom_caption(self, caption,
                        "phrases the book refuses to write: melodies here need motivic power —\n"
                        "let the pupil wait until he knows his gift")
        self.wait(2.6)


class QuartalChords(Scene):
    def construct(self):
        # {[1]} Checkpoint: a new sound, not a new system
        title = Text("Fourth chords", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(
            self, None,
            "fourths stack as naturally as thirds — the book names a sound, not a system",
        )

        # {[2]} Checkpoint: the two springs — Pastoral horn and Tristan horns
        caption = _bottom_caption(self, caption,
                                  "two calls from untouched nature: Beethoven's Pastoral, Tristan's horns",
                                  color=HIGHLIGHT)
        springs = _engraved(self, "horns.musicxml", width=11.5,
                            seconds_per_quarter=0.45)
        self.play(FadeOut(springs))

        # {[3]} Checkpoint: Pelleas hesitates, the Kammersymphonie jubilates
        caption = _bottom_caption(self, caption,
                                  "Pelleas: one hesitant chord — Kammersymphonie: a theme of stormy jubilation",
                                  color=BLUE)
        pelleas = _engraved(self, "ex330-pelleas.musicxml", width=6.0,
                            y_shift=1.6, seconds_per_quarter=0.7)
        theme = _engraved(self, "ex331-kammersymphonie.musicxml", width=9.0,
                          y_shift=-0.9, seconds_per_quarter=0.45)
        self.play(FadeOut(pelleas), FadeOut(theme))

        # {[4]} Checkpoint: stack them — three to six tones
        caption = _bottom_caption(self, caption,
                                  "fourth over fourth: three, four, five, six tones",
                                  color=HIGHLIGHT)
        staves, xs, board = _grand(self, 8)
        stack_tones = ["C3", "F3", "B-3", "E-4", "A-4", "D-5"]
        add_events_sound(self, [
            (i * 0.7, tuple(stack_tones[: i + 1]), 0.7) for i in range(6)
        ])
        stack = VGroup()
        for pitch in stack_tones:
            head = _head(staves, pitch, xs[2])
            stack.add(head)
            self.play(FadeIn(head, scale=0.8), run_time=0.55)
        self.wait(0.9)
        self.play(FadeOut(stack), FadeOut(board))

        # {[5]} Checkpoint: the old system can derive them (ex. 333)
        caption = _bottom_caption(self, caption,
                                  "derivable by alteration — substitutes for a dominant (ex. 333)",
                                  color=BLUE)
        derived = _engraved(self, "ex333.musicxml", width=11.0,
                            seconds_per_quarter=0.5)
        self.play(FadeOut(derived))

        # {[6]} Checkpoint: eleven fourths reach all twelve tones
        caption = _bottom_caption(
            self, caption,
            "eleven fourths reach all twelve tones — the door to the many-tone chords;\n"
            "spread wide, even eleven tones sound gentle",
            color=ORANGE,
        )
        staves2, xs2, board2 = _grand(self, 8)
        add_events_sound(
            self,
            [(i * 0.5, tuple(TWELVE_QUARTAL[: i + 1]), 0.5) for i in range(12)]
            + [(6.5, tuple(TWELVE_QUARTAL), 3.5)],
        )
        tower = VGroup()
        for pitch in TWELVE_QUARTAL:
            head = _head(staves2, pitch, xs2[3], color=ORANGE)
            tower.add(head)
            self.play(FadeIn(head, scale=0.8), run_time=0.42)
        self.wait(4.5)

        # {[7]} Checkpoint: the book's last word — Klangfarbenmelodien
        _bottom_caption(
            self, caption,
            "past pitch itself: melodies of tone color — Klangfarbenmelodien!\n"
            "Who would dare demand a theory here!",
        )
        self.play(FadeOut(tower), FadeOut(board2))
        farewell = Text("Ende der Harmonielehre — end of Harmony I",
                        font_size=30, color=HIGHLIGHT)
        farewell.move_to(ORIGIN + UP * 0.5)
        add_pitches_sound(self, ["C2", "G3", "E4", "B-4", "D5", "F#5", "A5"],
                          duration=4.0)
        self.play(FadeIn(farewell))
        self.wait(4.0)
