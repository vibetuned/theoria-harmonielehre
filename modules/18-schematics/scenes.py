"""Module 18 lessons: the eight sections of ch. XIX — alterations,
shortenings, the connection tables, curiosities, modulation schemata,
trifles, fluctuating/suspended tonality, and the chromatic scale as basis.

Book examples are engraved from examples/*.musicxml (PD 1922 scan, OMR).

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/18-schematics/scenes.py TheAlterations -w -l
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

from theoria.audio import (
    add_chord_sequence_sound,
    add_events_sound,
    add_pitches_sound,
    add_sequence_sound,
)
from theoria.core.examples import example_events, example_measures, load_example
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.score import EngravedScore
from theoria.notation.staff import (
    ACCIDENTAL_GLYPHS,
    STAFF_REFERENCE,
    grand_staff_for,
    place_satb,
)
from theoria.theme import BLUE, HIGHLIGHT, ORANGE

EXAMPLES = Path(__file__).parent / "examples"


def _grand(scene, n_slots):
    """Grand staff sized for n chord slots; returns (staves, xs, board)."""
    staves, xs = grand_staff_for(n_slots)
    treble_clef = staves["treble"].clef("gClef")
    bass_clef = staves["bass"].clef("fClef")
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(Write(treble_clef), Write(bass_clef))
    board = VGroup(
        staves["treble"].lines, staves["bass"].lines, treble_clef, bass_clef
    )
    return staves, xs, board


def _head(staves, pitch, x, staff_name="treble", color=None):
    """One notehead (with ledger lines and accidental) on the named staff."""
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


def _label(staves, text, x, **kwargs):
    label = Text(text, font_size=24, **kwargs)
    label.move_to(staves["bass"].point_for(x + 0.7, -6))
    return label


def _bottom_caption(scene, old, text, **kwargs):
    caption = Text(text, font_size=26, **kwargs)
    caption.to_edge(DOWN, buff=0.6)
    if old is None:
        scene.play(FadeIn(caption))
        return caption
    scene.play(Transform(old, caption))
    return old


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


def _engraved(scene, filename, measures=None, width=12.0, max_height=4.6,
              y_shift=0.4, seconds_per_quarter=0.5, wait_after=0.5):
    """Engrave a book example, play it, and wait it out. Returns the score."""
    xml = load_example(EXAMPLES / filename)
    if measures is not None:
        xml = example_measures(xml, *measures)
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


# realizer-verified voicings for the Tier-1 segments
FULL_ROAD = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("ii", ("D3", "F4", "A4", "D5")),
    ("V", ("G3", "G4", "B4", "D5")),
    ("I", ("C4", "G4", "C5", "E5")),
)
SHORT_ROAD = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
NEAP_FULL = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("♭II6", ("F3", "F4", "A-4", "D-5")),
    ("I6/4", ("G3", "E4", "G4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
NEAP_SHORT = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("♭II6", ("F3", "F4", "A-4", "D-5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
PLAGAL = (
    ("V", ("G2", "D4", "G4", "B4")),
    ("I", ("C3", "C4", "G4", "E5")),
    ("IV", ("F2", "C4", "A4", "F5")),
    ("I", ("C3", "C4", "G4", "E5")),
)
DECEPTIVE_A = (
    ("i", ("A2", "E4", "A4", "C5")),
    ("iv", ("D3", "D4", "A4", "F5")),
    ("V", ("E3", "B3", "G#4", "E5")),
    ("VI", ("F3", "A3", "A4", "C5")),
)
TURN_HOME = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V7", ("G3", "F4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V", ("G3", "D4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)
TURN_AWAY = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("=Ger65", ("G3", "D4", "E#4", "B4")),
    ("i6/4", ("F#3", "D4", "F#4", "B4")),
    ("V", ("F#3", "C#4", "F#4", "A#4")),
    ("i", ("B2", "D4", "F#4", "B4")),
)
# altered-dominant prototypes (ex. 287 doctrine), realizer conventions
ALTERED_SHARP5 = (("V7♯5", ("G2", "B3", "F4", "D#5")), ("I", ("C3", "C4", "E4", "E5")))
ALTERED_FLAT5 = (("V7♭5", ("G2", "B3", "F4", "D-5")), ("I", ("C3", "C4", "E4", "C5")))


class TheAlterations(Scene):
    def construct(self):
        # {[1]} Checkpoint: the other tone instead of the scale's own
        title = Text("Alterations: the other tone", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(
            self, None,
            "any chord tone can be exchanged for its chromatic neighbor — except the root",
        )
        staves, xs, board = _grand(self, 8)

        # {[2]} Checkpoint: single alterations lead to known chords
        caption = _bottom_caption(self, caption,
                                  "lower the third: minor — raise the fifth: augmented",
                                  color=HIGHLIGHT)
        add_pitches_sound(self, ["C4", "E4", "G4"], duration=1.2)
        root = _head(staves, "C4", xs[1])
        third = _head(staves, "E4", xs[1])
        fifth = _head(staves, "G4", xs[1])
        major_label = _label(staves, "C", xs[1])
        self.play(FadeIn(VGroup(root, third, fifth)), FadeIn(major_label))
        self.wait(0.6)
        add_pitches_sound(self, ["C4", "E-4", "G4"], duration=1.2)
        self.play(Transform(third, _head(staves, "E-4", xs[1], color=HIGHLIGHT)),
                  Transform(major_label, _label(staves, "c", xs[1], color=HIGHLIGHT)))
        self.wait(0.8)
        add_pitches_sound(self, ["C4", "E4", "G#4"], duration=1.2)
        self.play(Transform(third, _head(staves, "E4", xs[1])),
                  Transform(fifth, _head(staves, "G#4", xs[1], color=HIGHLIGHT)),
                  Transform(major_label, _label(staves, "C+", xs[1], color=HIGHLIGHT)))
        self.wait(0.8)

        # {[3]} Checkpoint: combinations give the vagrants back
        caption = _bottom_caption(
            self, caption,
            "combine them and the vagrants return — respell to the known chord",
            color=ORANGE,
        )
        add_pitches_sound(self, ["C4", "E-4", "G#4"], duration=1.4)
        self.play(Transform(third, _head(staves, "E-4", xs[1], color=ORANGE)),
                  Transform(major_label, _label(staves, "?", xs[1], color=ORANGE)))
        self.wait(0.7)
        add_pitches_sound(self, ["C4", "E-4", "A-4"], duration=1.4)
        self.play(Transform(fifth, _head(staves, "A-4", xs[1], color=ORANGE)),
                  Transform(major_label,
                            _label(staves, "= A♭ 6", xs[1], color=ORANGE)))
        self.wait(1.0)

        # {[4]} Checkpoint: the book's table — alterations of the V7 (ex. 287)
        caption = _bottom_caption(self, caption,
                                  "the dominant seventh altered — example 287")
        self.play(FadeOut(VGroup(board, root, third, fifth, major_label)))
        table = _engraved(self, "ex287.musicxml", width=12.5,
                          seconds_per_quarter=0.45)

        # {[5]} Checkpoint: the altered tone continues in its direction
        caption = _bottom_caption(
            self, caption,
            "artificial leading tones: the raised fifth rises, the lowered falls",
            color=HIGHLIGHT,
        )
        add_events_sound(self, [
            (0.0, ALTERED_SHARP5[0][1], 1.2), (1.2, ALTERED_SHARP5[1][1], 1.4),
            (3.0, ALTERED_FLAT5[0][1], 1.2), (4.2, ALTERED_FLAT5[1][1], 1.4),
        ])
        self.wait(6.0)

        # {[6]} Checkpoint: the ninths take the same treatment — these are chords
        _bottom_caption(
            self, caption,
            "the ninth chords take the same alterations — chords, not accidents",
        )
        self.wait(2.0)
        self.play(FadeOut(table))


class TheShortcut(Scene):
    def construct(self):
        # {[1]} Checkpoint: the formula compels, so the middle can go
        title = Text("Shortening: leaving out the road", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(
            self, None, "a formula the ear knows leads compulsorily to its end"
        )
        staves, xs, board = _grand(self, 9)

        # {[2]} Checkpoint: IV–V stands for IV–II–V
        caption = _bottom_caption(self, caption,
                                  "IV–V is the shortening of IV–II–V",
                                  color=HIGHLIGHT)
        full = _phrase(self, staves, FULL_ROAD, xs[0:5])
        short = _phrase(self, staves, SHORT_ROAD, xs[5:9])
        self.wait(0.8)
        self.play(FadeOut(full), FadeOut(short))

        # {[3]} Checkpoint: the Neapolitan straight to V
        caption = _bottom_caption(self, caption,
                                  "the Neapolitan may skip the six-four: the ear supplies the road",
                                  color=BLUE)
        neap_full = _phrase(self, staves, NEAP_FULL, xs[0:5])
        neap_short = _phrase(self, staves, NEAP_SHORT, xs[5:9])
        self.wait(0.8)
        self.play(FadeOut(neap_full), FadeOut(neap_short))

        # {[4]} Checkpoint: the plagal close as a shortening
        caption = _bottom_caption(self, caption,
                                  "even IV–I may be a shortening: the V left out",
                                  color=ORANGE)
        plagal = _phrase(self, staves, PLAGAL, xs[2:6], duration=1.1)
        self.wait(1.0)
        self.play(FadeOut(plagal))

        # {[5]} Checkpoint: shortenings live where function is fixed
        _bottom_caption(self, caption,
                        "shortenings live where the function is beyond doubt — the cadence")
        self.wait(2.0)


class AllConnections(Scene):
    def construct(self):
        # {[1]} Checkpoint: the claim, drawn as a table
        title = Text("A triad connects with every other", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(
            self, None, "the chapter's schematic: C major through all the triads"
        )

        # {[2]} Checkpoint: the table itself
        table = _engraved(self, "table-triads.musicxml", measures=(1, 8),
                          width=12.5, seconds_per_quarter=0.4)
        self.play(FadeOut(table))

        # {[3]} Checkpoint: the seventh chords take the same table
        caption = _bottom_caption(self, caption,
                                  "the same with the sevenths — and the sevenths among themselves",
                                  color=HIGHLIGHT)
        sevenths = _engraved(self, "ex299.musicxml", measures=(1, 8),
                             width=12.5, seconds_per_quarter=0.4)
        self.play(FadeOut(sevenths))

        # {[4]} Checkpoint: the unusual pairs, worked out (ex. 301)
        caption = _bottom_caption(self, caption,
                                  "the unusual pairs become good in little phrases — example 301",
                                  color=BLUE)
        worked = _engraved(self, "ex301.musicxml", measures=(1, 12),
                           width=12.5, seconds_per_quarter=0.4)
        self.play(FadeOut(worked))

        # {[5]} Checkpoint: everything can be good in the right place
        _bottom_caption(self, caption,
                        "everything can be good in the right place —\n"
                        "soprano, bass and rhythm decide, not the pair alone")
        self.wait(2.4)


class TheCuriosities(Scene):
    def construct(self):
        # {[1]} Checkpoint: four doors in the chapter's margins
        title = Text("Some other details", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(self, None,
                                  "four curiosities — each one a door")

        # {[2]} Checkpoint: the rising seventh unlocks minor's i7 (ex. 303)
        caption = _bottom_caption(self, caption,
                                  "let the seventh rise: minor's own seventh chord on I becomes usable",
                                  color=HIGHLIGHT)
        rising = _engraved(self, "ex303.musicxml", seconds_per_quarter=0.55)
        self.play(FadeOut(rising))

        # {[3]} Checkpoint: one diminished seventh, four basses (ex. 304)
        caption = _bottom_caption(self, caption,
                                  "one diminished seventh, four basses: four ninth chords",
                                  color=BLUE)
        xml = load_example(EXAMPLES / "ex304.musicxml")
        score = EngravedScore(xml)
        score.set_width(12.0)
        if score.get_height() > 4.6:
            score.set_height(4.6)
        score.move_to(ORIGIN + 0.4 * UP)
        events = example_events(xml, seconds_per_quarter=0.55)
        add_events_sound(self, events)
        self.play(FadeIn(score), run_time=0.8)
        total = max(start + dur for start, _, dur in events)
        self.wait(total * 0.5)

        # {[4]} Checkpoint: in the end all twelve tones can sound against it
        caption = _bottom_caption(
            self, caption,
            "any melody could be harmonized over one diminished seventh —\n"
            "nothing for sensitive ears, only for good ones",
            color=BLUE,
        )
        self.wait(total * 0.5 + 0.5)
        self.play(FadeOut(score))

        # {[5]} Checkpoint: a chord of Mozart's, taken slowly (ex. 305)
        caption = _bottom_caption(self, caption,
                                  "a chord of Mozart's makes a pretty sequence — it is by Mozart!",
                                  color=ORANGE)
        mozart = _engraved(self, "ex305.musicxml", width=10.0,
                           seconds_per_quarter=0.6)
        self.play(FadeOut(mozart))

        # {[6]} Checkpoint: the eight-tone chord (ex. 306)
        _bottom_caption(self, caption,
                        "ordinary figures, together over an organ point: eight different tones —\n"
                        "if Bach had written twelve-voice chorales...")
        eight = _engraved(self, "ex306.musicxml", width=10.5,
                          seconds_per_quarter=0.55)
        self.wait(0.8)
        self.play(FadeOut(eight))


class ModulationSchemata(Scene):
    def construct(self):
        # {[1]} Checkpoint: the fast roads open, with warnings on the doorpost
        title = Text("A few more modulation schemata", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(
            self, None,
            "the strong chords served the key — now the fast roads open",
        )

        # {[2]} Checkpoint: major into parallel minor by simple means (ex. 307)
        caption = _bottom_caption(self, caption,
                                  "major turns into its parallel minor: Neapolitan and augmented 6/5 — ex. 307",
                                  color=HIGHLIGHT)
        schema = _engraved(self, "ex307.musicxml", measures=(1, 11),
                           width=12.5, seconds_per_quarter=0.4)
        self.play(FadeOut(schema))

        # {[3]} Checkpoint: aim at the vagrant chord
        caption = _bottom_caption(
            self, caption,
            "every major triad can be caught as a Neapolitan,\n"
            "every dominant seventh as a German sixth",
            color=BLUE,
        )
        self.wait(2.0)

        # {[4]} Checkpoint: one start, two roads (the turning chord)
        caption = _bottom_caption(self, caption,
                                  "the same start: home through V7 — or turned, as the German of B minor",
                                  color=BLUE)
        staves, xs, board = _grand(self, 13)
        home = _phrase(self, staves, TURN_HOME, xs[0:7], duration=0.8)
        away = _phrase(self, staves, TURN_AWAY, xs[7:13], duration=0.8)
        self.wait(1.0)
        self.play(FadeOut(home), FadeOut(away), FadeOut(board))

        # {[5]} Checkpoint: the book's own drill (ex. 310)
        caption = _bottom_caption(self, caption,
                                  "one start, many continuations — trying the turning power (ex. 310)",
                                  color=ORANGE)
        drill = _engraved(self, "ex310.musicxml", measures=(1, 12),
                          width=12.5, seconds_per_quarter=0.4)
        self.play(FadeOut(drill))

        # {[6]} Checkpoint: the warnings
        _bottom_caption(self, caption,
                        "wealth is richness in degrees, not in keys —\n"
                        "and after a rapid turn, the long cadence restores the balance")
        self.wait(2.4)


class TheTrifles(Scene):
    def construct(self):
        # {[1]} Checkpoint: three trifles, none trifling
        title = Text("A few more trifles", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(self, None,
                                  "three trifles from the chapter's end")

        # {[2]} Checkpoint: one melody over the four readings of the dim-7 (ex. 314)
        caption = _bottom_caption(self, caption,
                                  "one melody over all four readings of the diminished seventh — harmonic variation",
                                  color=HIGHLIGHT)
        variation = _engraved(self, "ex314.musicxml", width=12.0,
                              seconds_per_quarter=0.5)
        self.play(FadeOut(variation))

        # {[3]} Checkpoint: the family of imitations (ex. 315)
        caption = _bottom_caption(self, caption,
                                  "connections that imitate the dim-7's resolution — helpers of modulation",
                                  color=BLUE)
        family = _engraved(self, "ex315.musicxml", width=11.0,
                           seconds_per_quarter=0.55)
        self.play(FadeOut(family))

        # {[4]} Checkpoint: Brahms leaps into the six-four (Botschaft)
        caption = _bottom_caption(self, caption,
                                  "Brahms, Botschaft: the six-four entered freely — just another position",
                                  color=ORANGE)
        brahms = _engraved(self, "brahms-botschaft.musicxml", width=9.0,
                           seconds_per_quarter=0.5)
        self.wait(0.6)
        self.play(FadeOut(brahms))

        # {[5]} Checkpoint: the principle confirmed
        _bottom_caption(self, caption,
                        "what the ear knows well needs less ceremony")
        self.wait(2.0)


class FluctuatingTonality(Scene):
    def construct(self):
        # {[1]} Checkpoint: fastened loosely
        title = Text("Fluctuating and suspended tonality", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(
            self, None,
            "firm enough to hold, loose enough to swing: fluctuating tonality",
        )
        staves, xs, board = _grand(self, 9)

        # {[2]} Checkpoint: the hinge — one chord, two keys
        caption = _bottom_caption(self, caption,
                                  "one sound, two names: I of D-flat — Neapolitan sixth of C",
                                  color=HIGHLIGHT)
        add_pitches_sound(self, ["D-3", "F4", "A-4", "D-5"], duration=1.6)
        hinge_heads, hinge_extra = place_satb(staves, ("D-3", "F4", "A-4", "D-5"),
                                              xs[1])
        hinge_label = _label(staves, "D♭: I", xs[1], color=HIGHLIGHT)
        self.play(FadeIn(VGroup(hinge_extra, *hinge_heads.values())),
                  FadeIn(hinge_label))
        self.wait(0.8)
        self.play(Transform(hinge_label,
                            _label(staves, "C: ♭II", xs[1], color=HIGHLIGHT)))
        lean = _phrase(self, staves,
                       (("V", ("G3", "D4", "G4", "B4")),
                        ("I", ("C3", "E4", "G4", "C5"))),
                       xs[2:4])
        self.wait(0.8)

        # {[3]} Checkpoint: the classical models — Tristan avoids its tonic
        caption = _bottom_caption(
            self, caption,
            "Tristan sounds A minor out of every turn and never strikes it —\n"
            "always avoided, deceptively",
            color=BLUE,
        )
        deceptive = _phrase(self, staves, DECEPTIVE_A, xs[5:9])
        self.wait(1.0)

        # {[4]} Checkpoint: loosen further — suspended tonality
        caption = _bottom_caption(
            self, caption,
            "suspended tonality: vagrant chords only — every triad a key for a moment",
            color=ORANGE,
        )
        add_chord_sequence_sound(self, [
            ["B3", "D4", "F4", "A-4"],
            ["C4", "E-4", "G-4", "A4"],
            ["C#4", "E4", "G4", "B-4"],
        ], chord_duration=1.3)
        self.wait(4.2)

        # {[5]} Checkpoint: no recipe — the theme must give the occasion
        _bottom_caption(self, caption,
                        "no recipe: the theme must give the occasion —\n"
                        "it cannot be made by the dry road")
        self.wait(2.2)
        self.play(FadeOut(VGroup(hinge_extra, *hinge_heads.values())),
                  FadeOut(hinge_label), FadeOut(lean), FadeOut(deceptive))


class TheChromaticBasis(Scene):
    def construct(self):
        # {[1]} Checkpoint: written after the book was done
        title = Text("The chromatic scale as basis", font_size=40).to_edge(UP)
        self.play(Write(title))
        caption = _bottom_caption(
            self, None,
            "written after the book was finished: the theory's furthest look",
        )

        # {[2]} Checkpoint: the principle, said connectedly at last
        caption = _bottom_caption(
            self, caption,
            "everything grows by imitation of a model — the model of models is the tone",
            color=HIGHLIGHT,
        )
        self.wait(2.2)

        # {[3]} Checkpoint: the gap — five minor chords without kinship
        caption = _bottom_caption(
            self, caption,
            "the gap in C major: the minor chords on these five roots had no kinship",
            color=ORANGE,
        )
        gap = Text("d♭ · e♭ · f♯ · a♭ · b", font_size=40, color=ORANGE)
        gap.move_to(ORIGIN + UP * 0.8)
        self.play(FadeIn(gap))
        self.wait(2.0)

        # {[4]} Checkpoint: twelve tones, twenty-one names
        caption = _bottom_caption(
            self, caption,
            "lay twelve tones under the theory — the 21 names are the notation's fault",
            color=BLUE,
        )
        letters = Text("c    d    e    f    g    a    h", font_size=34)
        names = Text("ces/cis  des/dis  es/eis  fes/fis  ges/gis  as/ais  b/his",
                     font_size=26, color=BLUE)
        letters.move_to(ORIGIN + UP * 0.1)
        names.next_to(letters, DOWN, buff=0.5)
        self.play(Transform(gap, VGroup(letters, names)))
        self.wait(2.2)
        self.play(FadeOut(gap))

        # {[5]} Checkpoint: from twelve tones to one chromatic key
        caption = _bottom_caption(
            self, caption,
            "church modes — 24 keys — 12 chromatic keys — one:\n"
            "the transition is Wagner's music",
        )
        staves, xs, board = _grand(self, 9)
        chromatic = ["C4", "C#4", "D4", "D#4", "E4", "F4", "F#4", "G4",
                     "G#4", "A4", "A#4", "B4", "C5"]
        add_sequence_sound(self, chromatic, note_duration=0.45)
        heads = VGroup()
        for i, pitch in enumerate(chromatic):
            head = _head(staves, pitch, xs[0] + i * (xs[8] - xs[0]) / 12)
            heads.add(head)
            self.play(FadeIn(head, scale=0.8), run_time=0.4)
        self.wait(0.8)

        # {[6]} Checkpoint: beyond the threshold — the melodic alone
        _bottom_caption(
            self, caption,
            "beyond lies a new polyphony: the chords results of the voices —\n"
            "justification by the melodic alone",
        )
        self.wait(2.6)
