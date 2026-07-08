"""Module 17 lessons: the so-called non-harmonic tones — suspension, double
suspension, passing tones, neighbor tones, anticipation — and a word on
ninth chords.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/17-nonharmonic-tones/scenes.py TheSuspension -w -l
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

from theoria.audio import add_events_sound, add_pitches_sound
from theoria.core.pitches import diatonic_steps_from
from theoria.notation.glyphs import Notehead, SmuflGlyph
from theoria.notation.staff import (
    ACCIDENTAL_GLYPHS,
    STAFF_REFERENCE,
    grand_staff_for,
    place_satb,
)
from theoria.theme import BLUE, HIGHLIGHT, INK, ORANGE, RED


def _grand(scene, n_slots):
    """Grand staff sized for n chord slots; returns (staves, xs)."""
    staves, xs = grand_staff_for(n_slots)
    scene.play(Write(staves["treble"].lines), Write(staves["bass"].lines))
    scene.play(
        Write(staves["treble"].clef("gClef")), Write(staves["bass"].clef("fClef"))
    )
    return staves, xs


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


def _caption(scene, staves, old, text, **kwargs):
    caption = Text(text, font_size=26, **kwargs)
    caption.next_to(staves["bass"].lines, DOWN, buff=1.2)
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


def _walk(scene, staves, head, pitches, x, staff_name="treble", color=HIGHLIGHT,
          step_time=0.7):
    """Move a single voice's head through successive pitches at one x."""
    for pitch in pitches:
        target = _head(staves, pitch, x, staff_name, color=color)
        scene.play(Transform(head, target), run_time=step_time)
    return head


# textbook figures; the plain frames are realizer-verified
PLAIN_CLOSE = (
    ("I", ("C3", "E4", "G4", "C5")),
    ("IV", ("F3", "F4", "A4", "C5")),
    ("V7", ("G3", "F4", "G4", "B4")),
    ("I", ("C3", "E4", "G4", "C5")),
)


class TheSuspension(Scene):
    def construct(self):
        # {[1]} Checkpoint: the verdict — there are no non-harmonic tones
        title = Text("The suspension: a second-step, delayed", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 8)
        caption = _caption(
            self, staves, None,
            "whatever sounds together is a chord — the names are melodic events",
        )

        # {[2]} Checkpoint: the plain close, the seventh's step as raw material
        caption = _caption(self, staves, caption,
                           "the plain close: the seventh F falls to E")
        plain = VGroup()
        for (label_text, pitches), x in zip(PLAIN_CLOSE, xs[0:4]):
            heads, extra = _chord(self, staves, pitches, x, label_text,
                                  duration=0.9)
            if pitches[1] == "F4":
                heads["F4"].set_color(HIGHLIGHT)
            if label_text == "I" and x != xs[0]:
                heads["E4"].set_color(HIGHLIGHT)
            plain.add(extra, VGroup(*heads.values()))
        self.wait(0.8)

        # {[3]} Checkpoint: delay the step — the 4—3 suspension at the close
        caption = _caption(self, staves, caption,
                           "delay it: F holds over the tonic, then falls — 4–3",
                           color=HIGHLIGHT)
        add_events_sound(self, [
            (0.0, ("G3", "F4", "G4", "B4"), 1.2),
            (1.2, ("C3", "G4", "C5"), 2.4),
            (1.2, ("F4",), 1.2),
            (2.4, ("E4",), 1.2),
        ])
        v7_heads, v7_extra = place_satb(staves, ("G3", "F4", "G4", "B4"), xs[5])
        v7_label = _label(staves, "V7", xs[5])
        self.play(FadeIn(VGroup(v7_extra, *v7_heads.values())), FadeIn(v7_label),
                  run_time=0.8)
        rest_heads, rest_extra = place_satb(staves, ("C3", "G4", "C5"), xs[6])
        held = _head(staves, "F4", xs[6], "treble", color=HIGHLIGHT)
        sus_label = _label(staves, "I 4—3", xs[6], color=HIGHLIGHT)
        self.play(FadeIn(VGroup(rest_extra, *rest_heads.values())), FadeIn(held),
                  FadeIn(sus_label), run_time=0.8)
        self.wait(0.6)
        _walk(self, staves, held, ["E4"], xs[7], color=HIGHLIGHT, step_time=0.9)
        self.wait(0.8)

        # {[4]} Checkpoint: the law — no resolution tone against the suspension
        caption = _caption(
            self, staves, caption,
            "the law: E must not sound against the held F — and no parallels",
            color=ORANGE,
        )
        self.wait(1.6)

        # {[5]} Checkpoint: the resolution can rise — the held leading tone
        caption = _caption(self, staves, caption,
                           "resolution upward: the leading tone held, then rising",
                           color=BLUE)
        add_events_sound(self, [
            (0.0, ("G3", "D4", "G4", "B4"), 1.2),
            (1.2, ("C3", "E4", "G4"), 2.4),
            (1.2, ("B4",), 1.2),
            (2.4, ("C5",), 1.2),
        ])
        self.play(FadeOut(plain))
        v_heads, v_extra = place_satb(staves, ("G3", "D4", "G4", "B4"), xs[0])
        v_label = _label(staves, "V", xs[0])
        self.play(FadeIn(VGroup(v_extra, *v_heads.values())), FadeIn(v_label),
                  run_time=0.8)
        low_heads, low_extra = place_satb(staves, ("C3", "E4", "G4"), xs[1])
        rising = _head(staves, "B4", xs[1], "treble", color=BLUE)
        rise_label = _label(staves, "I 7—8", xs[1], color=BLUE)
        self.play(FadeIn(VGroup(low_extra, *low_heads.values())), FadeIn(rising),
                  FadeIn(rise_label), run_time=0.8)
        self.wait(0.6)
        _walk(self, staves, rising, ["C5"], xs[2], color=BLUE, step_time=0.9)
        self.wait(0.8)

        # {[6]} Checkpoint: prepared now, free later
        _caption(self, staves, caption,
                 "prepared now, free later — a delayed second-step, nothing more")
        self.wait(2.0)


class TheDoubleSuspension(Scene):
    def construct(self):
        # {[1]} Checkpoint: if one voice can be late, so can two
        title = Text("The double suspension", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 8)
        caption = _caption(self, staves, None,
                           "if one voice can be late, so can two")

        # {[2]} Checkpoint: 9–8 and 4–3 together at the close
        caption = _caption(self, staves, caption,
                           "ninth and fourth hold over the root: 9–8 and 4–3",
                           color=HIGHLIGHT)
        add_events_sound(self, [
            (0.0, ("G2", "B3", "D4", "F4"), 1.2),
            (1.2, ("C3", "C5"), 2.4),
            (1.2, ("D4", "F4"), 1.2),
            (2.4, ("C4", "E4"), 1.2),
        ])
        v7_heads, v7_extra = place_satb(staves, ("G2", "B3", "D4", "F4"), xs[0])
        v7_label = _label(staves, "V7", xs[0])
        self.play(FadeIn(VGroup(v7_extra, *v7_heads.values())), FadeIn(v7_label),
                  run_time=0.8)
        frame_heads, frame_extra = place_satb(staves, ("C3", "C5"), xs[1])
        held_d = _head(staves, "D4", xs[1], "treble", color=HIGHLIGHT)
        held_f = _head(staves, "F4", xs[1], "treble", color=HIGHLIGHT)
        sus_label = _label(staves, "I 9–8, 4–3", xs[1], color=HIGHLIGHT)
        self.play(FadeIn(VGroup(frame_extra, *frame_heads.values())),
                  FadeIn(held_d), FadeIn(held_f), FadeIn(sus_label), run_time=0.8)
        self.wait(0.6)
        target_c = _head(staves, "C4", xs[2], "treble", color=HIGHLIGHT)
        target_e = _head(staves, "E4", xs[2], "treble", color=HIGHLIGHT)
        self.play(Transform(held_d, target_c), Transform(held_f, target_e),
                  run_time=0.9)
        self.wait(1.0)

        # {[3]} Checkpoint: the harmony moves on during the resolution
        caption = _caption(
            self, staves, caption,
            "the harmony may move on: F resolves onto vi, not I",
            color=ORANGE,
        )
        add_events_sound(self, [
            (0.0, ("C3", "F4", "G4", "C5"), 1.4),
            (1.4, ("A2", "E4", "A4", "C5"), 1.6),
        ])
        s1_heads, s1_extra = place_satb(staves, ("C3", "F4", "G4", "C5"), xs[4])
        s1_heads["F4"].set_color(ORANGE)
        s1_label = _label(staves, "I 4–", xs[4], color=ORANGE)
        self.play(FadeIn(VGroup(s1_extra, *s1_heads.values())), FadeIn(s1_label),
                  run_time=0.8)
        s2_heads, s2_extra = place_satb(staves, ("A2", "E4", "A4", "C5"), xs[5])
        s2_heads["E4"].set_color(ORANGE)
        s2_label = _label(staves, "vi –3", xs[5], color=ORANGE)
        self.play(FadeIn(VGroup(s2_extra, *s2_heads.values())), FadeIn(s2_label),
                  run_time=0.8)
        self.wait(1.0)

        # {[4]} Checkpoint: the interrupted resolution — leap away, fetch it later
        caption = _caption(
            self, staves, caption,
            "interrupted: leap away, circle the goal, fetch the resolution",
            color=BLUE,
        )
        add_events_sound(self, [
            (0.0, ("C3", "G4", "C5"), 3.6),
            (0.0, ("F4",), 1.2),
            (1.2, ("D4",), 1.2),
            (2.4, ("E4",), 1.2),
        ])
        hold_heads, hold_extra = place_satb(staves, ("C3", "G4", "C5"), xs[7])
        leap = _head(staves, "F4", xs[7], "treble", color=BLUE)
        leap_label = _label(staves, "I", xs[7], color=BLUE)
        self.play(FadeIn(VGroup(hold_extra, *hold_heads.values())), FadeIn(leap),
                  FadeIn(leap_label), run_time=0.8)
        _walk(self, staves, leap, ["D4", "E4"], xs[7], color=BLUE,
              step_time=0.9)
        self.wait(0.8)

        # {[5]} Checkpoint: the ear has read the playbill
        _caption(self, staves, caption,
                 "the ear has read the playbill: they get each other in the end")
        self.wait(2.0)


class PassingTones(Scene):
    def construct(self):
        # {[1]} Checkpoint: the scale is the source
        title = Text("Passing tones: the scale as raw material", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 8)
        caption = _caption(self, staves, None,
                           "a passing tone fills the space between two chord tones")

        # {[2]} Checkpoint: a third filled with one tone — the bass walks
        caption = _caption(self, staves, caption,
                           "the bass walks C–D–E under the held tonic",
                           color=HIGHLIGHT)
        add_events_sound(self, [
            (0.0, ("E4", "G4", "C5"), 3.6),
            (0.0, ("C3",), 1.2),
            (1.2, ("D3",), 1.2),
            (2.4, ("E3",), 1.2),
        ])
        upper = VGroup(*[_head(staves, p, xs[0]) for p in ("E4", "G4", "C5")])
        bass = _head(staves, "C3", xs[0], "bass", color=HIGHLIGHT)
        walk_label = _label(staves, "I — I6", xs[0], color=HIGHLIGHT)
        self.play(FadeIn(upper), FadeIn(bass), FadeIn(walk_label), run_time=0.8)
        _walk(self, staves, bass, ["D3", "E3"], xs[0], staff_name="bass",
              step_time=1.1)
        self.wait(0.8)

        # {[3]} Checkpoint: a fourth takes two — both may dissonate
        caption = _caption(self, staves, caption,
                           "a fourth takes two passing tones — endpoints consonant",
                           color=BLUE)
        add_events_sound(self, [
            (0.0, ("C3", "E4", "G4"), 4.8),
            (0.0, ("C5",), 1.2),
            (1.2, ("B4",), 1.2),
            (2.4, ("A4",), 1.2),
            (3.6, ("G4",), 1.2),
        ])
        drone = VGroup(_head(staves, "C3", xs[2], "bass"),
                       _head(staves, "E4", xs[2]), _head(staves, "G4", xs[2]))
        walker = _head(staves, "C5", xs[2], "treble", color=BLUE)
        self.play(FadeIn(drone), FadeIn(walker), run_time=0.8)
        _walk(self, staves, walker, ["B4", "A4", "G4"], xs[2], color=BLUE,
              step_time=1.1)
        self.wait(0.8)

        # {[4]} Checkpoint: several voices at once — whole new chords arise
        caption = _caption(self, staves, caption,
                           "two voices pass in contrary motion — a new chord stands there",
                           color=ORANGE)
        add_events_sound(self, [
            (0.0, ("C4", "G4"), 3.6),
            (0.0, ("C3", "E5"), 1.2),
            (1.2, ("D3", "D5"), 1.2),
            (2.4, ("E3", "C5"), 1.2),
        ])
        mid = VGroup(_head(staves, "C4", xs[4]), _head(staves, "G4", xs[4]))
        pass_bass = _head(staves, "C3", xs[4], "bass", color=ORANGE)
        pass_sop = _head(staves, "E5", xs[4], "treble", color=ORANGE)
        pair_label = _label(staves, "I — I6", xs[4], color=ORANGE)
        self.play(FadeIn(mid), FadeIn(pass_bass), FadeIn(pass_sop),
                  FadeIn(pair_label), run_time=0.8)
        for b, s in (("D3", "D5"), ("E3", "C5")):
            tb = _head(staves, b, xs[4], "bass", color=ORANGE)
            ts = _head(staves, s, xs[4], "treble", color=ORANGE)
            self.play(Transform(pass_bass, tb), Transform(pass_sop, ts),
                      run_time=1.0)
        self.wait(0.8)

        # {[5]} Checkpoint: the chromatic scale serves too
        caption = _caption(self, staves, caption,
                           "the chromatic scale serves too — every semitone a step",
                           color=HIGHLIGHT)
        add_events_sound(self, [
            (0.0, ("C3", "G4"), 5.0),
            (0.0, ("C5",), 1.0),
            (1.0, ("C#5",), 1.0),
            (2.0, ("D5",), 1.0),
            (3.0, ("D#5",), 1.0),
            (4.0, ("E5",), 1.0),
        ])
        drone2 = VGroup(_head(staves, "C3", xs[6], "bass"),
                        _head(staves, "G4", xs[6]))
        chrom = _head(staves, "C5", xs[6], "treble", color=HIGHLIGHT)
        self.play(FadeIn(drone2), FadeIn(chrom), run_time=0.8)
        _walk(self, staves, chrom, ["C#5", "D5", "D#5", "E5"], xs[6],
              step_time=0.9)
        self.wait(0.8)

        # {[6]} Checkpoint: no decorating of skeletons
        _caption(self, staves, caption,
                 "no tattooing: invent the passing tone with the harmony")
        self.wait(2.0)


class NeighborTones(Scene):
    def construct(self):
        # {[1]} Checkpoint: an ornament, written out
        title = Text("Neighbor tones: written-out ornaments", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 9)
        caption = _caption(self, staves, None,
                           "step off a chord tone and return")

        # {[2]} Checkpoint: upper neighbor, then chromatic lower neighbor
        caption = _caption(self, staves, caption,
                           "upper neighbor E–F–E; chromatic lower E–D#–E",
                           color=HIGHLIGHT)
        add_events_sound(self, [
            (0.0, ("C3", "G4", "C5"), 3.6),
            (0.0, ("E5",), 1.2),
            (1.2, ("F5",), 1.2),
            (2.4, ("E5",), 1.2),
        ])
        drone = VGroup(_head(staves, "C3", xs[0], "bass"),
                       _head(staves, "G4", xs[0]), _head(staves, "C5", xs[0]))
        upper = _head(staves, "E5", xs[0], "treble", color=HIGHLIGHT)
        self.play(FadeIn(drone), FadeIn(upper), run_time=0.8)
        _walk(self, staves, upper, ["F5", "E5"], xs[0], step_time=1.1)
        add_events_sound(self, [
            (0.0, ("C3", "G4", "C5"), 3.6),
            (0.0, ("E5",), 1.2),
            (1.2, ("D#5",), 1.2),
            (2.4, ("E5",), 1.2),
        ])
        drone2 = VGroup(_head(staves, "C3", xs[2], "bass"),
                        _head(staves, "G4", xs[2]), _head(staves, "C5", xs[2]))
        lower = _head(staves, "E5", xs[2], "treble", color=HIGHLIGHT)
        self.play(FadeIn(drone2), FadeIn(lower), run_time=0.8)
        _walk(self, staves, lower, ["D#5", "E5"], xs[2], step_time=1.1)
        self.wait(0.6)

        # {[3]} Checkpoint: the trill is a chain of neighbor tones
        caption = _caption(self, staves, caption,
                           "the trill, written out: neighbor tones in a chain",
                           color=BLUE)
        trill_pitches = ["E5", "F5", "E5", "F5", "E5"]
        add_events_sound(self, [
            (0.0, ("C3", "G4", "C5"), 2.5),
        ] + [(i * 0.5, (p,), 0.5) for i, p in enumerate(trill_pitches)])
        drone3 = VGroup(_head(staves, "C3", xs[4], "bass"),
                        _head(staves, "G4", xs[4]), _head(staves, "C5", xs[4]))
        self.play(FadeIn(drone3), run_time=0.5)
        trill_heads = VGroup()
        for i, p in enumerate(trill_pitches):
            h = _head(staves, p, xs[4] + i * 1.7, "treble", color=BLUE)
            trill_heads.add(h)
            self.play(FadeIn(h, scale=0.8), run_time=0.4)
        self.wait(0.8)

        # {[4]} Checkpoint: usually the nearest tones — but not necessarily
        caption = _caption(
            self, staves, caption,
            "usually the nearest neighbors — the interrupted suspension says: not always",
        )
        self.wait(1.6)

        # {[5]} Checkpoint: the needle — circling a tone that is itself 'foreign'
        caption = _caption(
            self, staves, caption,
            "D and B circle a C that is itself called foreign to V7",
            color=ORANGE,
        )
        add_events_sound(self, [
            (0.0, ("G2", "B3", "F4"), 4.4),
            (0.0, ("D5",), 1.2),
            (1.2, ("B4",), 1.2),
            (2.4, ("C5",), 2.0),
        ])
        g7 = VGroup(_head(staves, "G2", xs[7], "bass"),
                    _head(staves, "B3", xs[7], "bass"),
                    _head(staves, "F4", xs[7]))
        g7_label = _label(staves, "V7", xs[7], color=ORANGE)
        circler = _head(staves, "D5", xs[7], "treble", color=ORANGE)
        self.play(FadeIn(g7), FadeIn(g7_label), FadeIn(circler), run_time=0.8)
        _walk(self, staves, circler, ["B4", "C5"], xs[7], color=ORANGE,
              step_time=1.1)
        self.wait(1.6)


class TheAnticipation(Scene):
    def construct(self):
        # {[1]} Checkpoint: the mirror image of the suspension
        title = Text("The anticipation", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 8)
        caption = _caption(self, staves, None,
                           "the suspension arrives late — the anticipation arrives early")

        # {[2]} Checkpoint: the soprano sounds the coming tone against V
        caption = _caption(self, staves, caption,
                           "C sounds already against the dominant, the chord catches up",
                           color=HIGHLIGHT)
        add_events_sound(self, [
            (0.0, ("G3", "D4", "G4"), 2.4),
            (0.0, ("B4",), 1.2),
            (1.2, ("C5",), 1.2),
            (2.4, ("C3", "E4", "G4", "C5"), 1.6),
        ])
        v_low = VGroup(_head(staves, "G3", xs[1], "bass"),
                       _head(staves, "D4", xs[1], "bass"),
                       _head(staves, "G4", xs[1]))
        v_label = _label(staves, "V", xs[1])
        early = _head(staves, "B4", xs[1], "treble", color=HIGHLIGHT)
        self.play(FadeIn(v_low), FadeIn(v_label), FadeIn(early), run_time=0.8)
        _walk(self, staves, early, ["C5"], xs[1], step_time=0.9)
        i_heads, i_extra = place_satb(staves, ("C3", "E4", "G4", "C5"), xs[2])
        i_label = _label(staves, "I", xs[2])
        self.play(FadeIn(VGroup(i_extra, *i_heads.values())), FadeIn(i_label),
                  run_time=0.8)
        self.wait(0.8)

        # {[3]} Checkpoint: late tone, early tone — side by side
        caption = _caption(self, staves, caption,
                           "the same second-step: delayed (4–3), or anticipated",
                           color=BLUE)
        add_events_sound(self, [
            (0.0, ("G3", "F4", "G4", "B4"), 1.2),
            (1.2, ("C3", "G4", "C5"), 2.4),
            (1.2, ("F4",), 1.2),
            (2.4, ("E4",), 1.2),
        ])
        v7_heads, v7_extra = place_satb(staves, ("G3", "F4", "G4", "B4"), xs[4])
        late_label = _label(staves, "late", xs[4], color=BLUE)
        self.play(FadeIn(VGroup(v7_extra, *v7_heads.values())),
                  FadeIn(late_label), run_time=0.8)
        rest_heads, rest_extra = place_satb(staves, ("C3", "G4", "C5"), xs[5])
        held = _head(staves, "F4", xs[5], "treble", color=BLUE)
        self.play(FadeIn(VGroup(rest_extra, *rest_heads.values())), FadeIn(held),
                  run_time=0.8)
        _walk(self, staves, held, ["E4"], xs[5], color=BLUE, step_time=0.9)
        add_events_sound(self, [
            (0.0, ("G3", "D4", "G4"), 2.4),
            (0.0, ("B4",), 1.2),
            (1.2, ("C5",), 1.2),
            (2.4, ("C3", "E4", "G4", "C5"), 1.6),
        ])
        v2_low = VGroup(_head(staves, "G3", xs[6], "bass"),
                        _head(staves, "D4", xs[6], "bass"),
                        _head(staves, "G4", xs[6]))
        early_label = _label(staves, "early", xs[6], color=BLUE)
        early2 = _head(staves, "B4", xs[6], "treble", color=BLUE)
        self.play(FadeIn(v2_low), FadeIn(early_label), FadeIn(early2),
                  run_time=0.8)
        _walk(self, staves, early2, ["C5"], xs[6], color=BLUE, step_time=0.9)
        i2_heads, i2_extra = place_satb(staves, ("C3", "E4", "G4", "C5"), xs[7])
        self.play(FadeIn(VGroup(i2_extra, *i2_heads.values())), run_time=0.8)
        self.wait(0.8)

        # {[4]} Checkpoint: Bach — every voice a melody
        caption = _caption(
            self, staves, caption,
            "pull any voice out of Bach's chorale: it is a melody in its own right",
        )
        self.wait(1.6)

        # {[5]} Checkpoint: born with the structure
        _caption(self, staves, caption,
                 "nothing hangs on afterwards — there are no non-harmonic tones",
                 color=ORANGE)
        self.wait(2.0)


class NinthChords(Scene):
    def construct(self):
        # {[1]} Checkpoint: one third more — the stepchild of the system
        title = Text("A word on ninth chords", font_size=40).to_edge(UP)
        self.play(Write(title))
        staves, xs = _grand(self, 8)
        caption = _caption(self, staves, None,
                           "stack one third more on V7: the ninth chord")
        add_events_sound(self, [
            (i * 0.7, tuple(["G2", "B3", "D4", "F4", "A4"][: i + 1]), 0.7)
            for i in range(5)
        ])
        stack = VGroup()
        for i, p in enumerate(("G2", "B3", "D4", "F4", "A4")):
            staff_name = "bass" if i < 2 else "treble"
            h = _head(staves, p, xs[0], staff_name,
                      color=HIGHLIGHT if p == "A4" else None)
            stack.add(h)
            self.play(FadeIn(h, scale=0.8), run_time=0.55)
        v9_label = _label(staves, "V9", xs[0])
        self.play(FadeIn(v9_label))
        self.wait(0.8)

        # {[2]} Checkpoint: four voices, fifth omitted — the old law resolves it
        caption = _caption(self, staves, caption,
                           "fifth omitted; ninth and seventh fall, third rises, root up a fourth",
                           color=HIGHLIGHT)
        add_events_sound(self, [
            (0.0, ("G2", "B3", "F4", "A4"), 1.4),
            (1.4, ("C3", "C4", "E4", "G4"), 1.8),
        ])
        v9_heads, v9_extra = place_satb(staves, ("G2", "B3", "F4", "A4"), xs[2])
        v9_heads["A4"].set_color(HIGHLIGHT)
        four_label = _label(staves, "V9", xs[2])
        self.play(FadeIn(VGroup(v9_extra, *v9_heads.values())),
                  FadeIn(four_label), run_time=0.8)
        i_heads, i_extra = place_satb(staves, ("C3", "C4", "E4", "G4"), xs[3])
        i_label = _label(staves, "I", xs[3])
        self.play(FadeIn(VGroup(i_extra, *i_heads.values())), FadeIn(i_label),
                  run_time=0.8)
        self.wait(1.0)

        # {[3]} Checkpoint: Achtung, Quinten! — the fifth falls with the ninth
        caption = _caption(
            self, staves, caption,
            "keep the fifth and it falls with the ninth: parallel fifths",
            color=RED,
        )
        bad_fifth = _head(staves, "D4", xs[2], "treble", color=RED)
        stack[2].set_color(RED)
        stack[4].set_color(RED)
        self.play(FadeIn(bad_fifth))
        self.wait(1.6)
        self.play(FadeOut(bad_fifth))

        # {[4]} Checkpoint: take the root away — a ninth chord in disguise
        caption = _caption(
            self, staves, caption,
            "without its root: the half-diminished seventh on VII",
            color=BLUE,
        )
        add_events_sound(self, [(0.0, ("B3", "D4", "F4", "A4"), 1.8)])
        stack[2].set_color(INK)
        stack[4].set_color(INK)
        self.play(FadeOut(stack[0]),
                  Transform(v9_label, _label(staves, "viiø7", xs[0],
                                             color=BLUE)))
        self.wait(1.4)

        # {[5]} Checkpoint: borrow the minor ninth — the diminished seventh
        caption = _caption(
            self, staves, caption,
            "borrow the minor ninth: it darkens to vii°7, as the circle drew it",
            color=BLUE,
        )
        add_events_sound(self, [(0.0, ("B3", "D4", "F4", "A-4"), 1.8)])
        flat_ninth = _head(staves, "A-4", xs[0], "treble", color=BLUE)
        self.play(Transform(stack[4], flat_ninth),
                  Transform(v9_label, _label(staves, "vii°7", xs[0],
                                             color=BLUE)))
        self.wait(1.4)

        # {[6]} Checkpoint: Verklärte Nacht — the inversion that did not exist
        caption = _caption(
            self, staves, caption,
            "refused for a ninth in the bass: one cannot perform what does not exist",
            color=ORANGE,
        )
        add_events_sound(self, [(0.0, ("A2", "G3", "B3", "D4", "F4"), 2.4)])
        inversion = VGroup()
        for i, p in enumerate(("A2", "G3", "B3", "D4", "F4")):
            staff_name = "bass" if i < 2 else "treble"
            color = ORANGE if p == "A2" else None
            inversion.add(_head(staves, p, xs[6], staff_name, color=color))
        inv_label = _label(staves, "the ninth, in the bass", xs[5],
                           color=ORANGE)
        self.play(FadeIn(inversion, lag_ratio=0.15), FadeIn(inv_label),
                  run_time=1.0)
        self.wait(2.4)
