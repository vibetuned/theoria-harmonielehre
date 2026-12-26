"""Module 03 lessons (Harmonielehre ch. IV, pp. 43-53): connecting triads —
the harmonic band, the law of the shortest way, which chords share a tone,
Schoenberg's three questions, and the first little phrases (Sätzchen).

One idea per video; every word on screen comes from content/<lang>/; every
four-part chord shown is listed in CHORD_EXAMPLES and checked against
Schoenberg's rules by tests/test_scene_examples.py.

Render:
    PYGLET_SHADOW_WINDOW=0 uv run manimgl courses/harmony-1/modules/03-connecting-chords/scenes.py HarmonicBand -w -l
"""

import numpy as np
from manimlib import DOWN, FadeIn, VGroup

from theoria.audio import add_pitches_sound
from theoria.notation.chords import ChordStaff, play_chords, play_voice
from theoria.notation.lesson import LessonScene, NoteRow, words
from theoria.theme import BLUE, GREEN, HIGHLIGHT, INK, MUTED, ORANGE, RED

# --- every four-part example the videos show (bass, tenor, alto, soprano) ---
I_8B = ("C3", "G3", "E4", "C5")  # Notenbeispiel 8b: I-IV, band C in the soprano
IV_8B = ("F3", "A3", "F4", "C5")
V_FROM_I = ("G2", "G3", "D4", "B4")  # band G in the tenor
IV_LEAPING = ("F3", "F4", "A4", "C5")  # tenor leaps a seventh, alto a fourth
I_8A = ("C3", "C4", "G4", "E5")  # Notenbeispiel 8a / 11a: open, third position
III_8A = ("E3", "B3", "G4", "E5")  # band E and G held, tenor C to B
V_11A = ("G3", "B3", "G4", "D5")

CHORD_EXAMPLES = {
    "band-i-iv": {"key": "C", "chords": [("I", I_8B), ("IV", IV_8B)]},
    "band-i-v": {"key": "C", "chords": [("I", I_8B), ("V", V_FROM_I)]},
    "leap-instead-of-step": {"key": "C", "chords": [("I", I_8B), ("IV", IV_LEAPING)], "expect": {"SCH-SHORT"}},
    "three-questions": {"key": "C", "chords": [("I", I_8A), ("iii", III_8A)]},
    "little-phrase": {"key": "C", "chords": [("I", I_8A), ("iii", III_8A), ("V", V_11A), ("I", I_8A)]},
}

CHORD_SECONDS = 1.4


class HarmonicBand(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I and IV share C
        self.title(tag=True)
        staff = ChordStaff([I_8B, IV_8B], width=9.5)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "IV"])), run_time=0.5)
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.6)
        for i in (0, 1):
            staff.voice(i, "soprano").set_color(GREEN)
        add_pitches_sound(self, ["C5"], duration=1.5)
        self.caption("share")

        # {[2]} Checkpoint: the shared tone stays in its voice — tied over
        tie = staff.tie(0, "soprano", color=GREEN)
        self.play(FadeIn(tie), run_time=0.4)
        self.caption("stays", extra=0.3)

        # {[3]} Checkpoint: hear the band hold while the chord changes
        self.say("hear")
        play_chords(self, staff, seconds=1.6, last=2.0)
        play_voice(self, staff, "soprano", seconds=1.0)
        self.settle(0.3)
        self.clear_stage()

        # {[4]} Checkpoint: I and V share G — the band in the tenor
        staff = ChordStaff([I_8B, V_FROM_I], width=9.5)
        for i in (0, 1):
            staff.voice(i, "tenor").set_color(GREEN)
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "V"])), FadeIn(staff.tie(0, "tenor", color=GREEN)), run_time=0.5)
        self.say("v")
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle(0.4)

        # {[5]} Checkpoint: remember
        self.remember()


class ShortestWay(LessonScene):
    def connection(self, second, color, voices):
        staff = ChordStaff([I_8B, second], width=9.5)
        staff.voice(0, "soprano").set_color(GREEN)
        staff.voice(1, "soprano").set_color(GREEN)
        marks = VGroup(staff.tie(0, "soprano", color=GREEN), *(staff.arrow(0, 1, v, color=color) for v in voices))
        return staff, marks

    def construct(self):
        # {[1]} Checkpoint: title; I to IV — bass to the new root, band stays
        self.title(tag=True)
        staff, marks = self.connection(IV_8B, BLUE, ("tenor", "alto"))
        bass = staff.arrow(0, 1, "bass", color=INK)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.numerals(["I", "IV"])), run_time=0.5)
        self.play(FadeIn(staff.voice(1, "bass")), FadeIn(bass), FadeIn(staff.voice(1, "soprano")), FadeIn(marks[0]), run_time=0.5)
        add_pitches_sound(self, ["C3", "C5"], duration=1.0)
        self.caption("band")

        # {[2]} Checkpoint: the others go to the nearest tone — G to A, E to F
        self.play(FadeIn(staff.voice(1, "tenor")), FadeIn(staff.voice(1, "alto")), FadeIn(marks[1:]), run_time=0.5)
        self.say("nearest")
        for voice in ("tenor", "alto"):
            play_voice(self, staff, voice, seconds=0.8)
        self.settle(0.3)

        # {[3]} Checkpoint: the law of the shortest way
        self.say("law")
        play_chords(self, staff, seconds=CHORD_SECONDS, last=1.8)
        self.settle(0.4)
        self.clear_stage()

        # {[4]} Checkpoint: the wrong way — a leap where a step would do
        wrong, wrong_marks = self.connection(IV_LEAPING, RED, ("tenor",))
        wrong.voice(1, "tenor").set_color(RED)
        label = wrong.above(1, self.t("wrong-label"), color=RED, size=30)
        self.play(FadeIn(wrong), FadeIn(wrong.numerals(["I", "IV"])), FadeIn(wrong_marks), FadeIn(label), run_time=0.5)
        self.say("wrong")
        play_voice(self, wrong, "tenor", seconds=0.9)
        play_chords(self, wrong, seconds=CHORD_SECONDS, last=1.6, color=RED)
        self.settle(0.3)
        self.clear_stage()

        # {[5]} Checkpoint: the right way once more — every voice glides
        staff, marks = self.connection(IV_8B, GREEN, ("tenor", "alto"))
        self.play(FadeIn(staff), FadeIn(staff.numerals(["I", "IV"])), FadeIn(marks), run_time=0.5)
        self.say("hear")
        play_chords(self, staff, seconds=1.4, last=2.0, color=GREEN)
        self.settle(0.3)

        # {[6]} Checkpoint: remember
        self.remember()


SIX = (("C4", "E4", "G4"), ("D4", "F4", "A4"), ("E4", "G4", "B4"),
       ("F4", "A4", "C5"), ("G4", "B4", "D5"), ("A4", "C5", "E5"))
SIX_NUMERALS = ("I", "ii", "iii", "IV", "V", "vi")
COMMON_WITH_I = ("C", "E", "G")


class WhichChordsShare(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; I — C, E, G
        self.title(tag=True)
        row = NoteRow([list(c) for c in SIX], staff_space=0.42, spacing_ss=4.4, duration="whole", named=True)
        row.place(0.0, 0.9)
        numerals = row.labels_under(list(SIX_NUMERALS), size=42)
        counts = VGroup(*(
            words(str(sum(p[0] in COMMON_WITH_I for p in SIX[i])), 34, MUTED, weight="BOLD")
            .next_to(numerals[i], DOWN, buff=0.25) for i in range(6)
        ))
        self.play(FadeIn(row.staff), FadeIn(row.clef), run_time=0.4)
        row.notes[0].set_color(HIGHLIGHT)
        numerals[0].set_color(HIGHLIGHT)
        self.play(FadeIn(row.notes[0]), FadeIn(numerals[0]), run_time=0.4)
        add_pitches_sound(self, list(SIX[0]), duration=1.5)
        self.caption("i")

        def compare(indices, key, color):
            for i in indices:
                self.play(FadeIn(row.notes[i]), FadeIn(numerals[i]), run_time=0.3)
            self.say(key)
            for i in indices:
                for tone, pitch in zip(row.tones(i), SIX[i]):
                    if pitch[0] in COMMON_WITH_I:
                        tone.set_color(GREEN)
                numerals[i].set_color(color)
                counts[i].set_color(color)
                self.play(FadeIn(counts[i], scale=1.3), run_time=0.3)
                add_pitches_sound(self, list(SIX[0]), duration=0.9)
                self.wait(1.0)
                add_pitches_sound(self, list(SIX[i]), duration=1.2)
                self.wait(1.3)
            self.settle(0.3)

        # {[2]} Checkpoint: iii and vi share two tones with I
        compare((2, 5), "two", GREEN)

        # {[3]} Checkpoint: IV and V share one
        compare((3, 4), "one", BLUE)

        # {[4]} Checkpoint: ii, the neighbour, shares none
        compare((1,), "none", RED)
        row.notes[1].set_color(RED)

        # {[5]} Checkpoint: the rule — a third: two, a fifth: one, a step: none
        self.play(*(counts[i].animate.scale(1.3) for i in range(1, 6)), run_time=0.4)
        self.caption("rule", extra=0.8)

        # {[6]} Checkpoint: remember
        self.remember()


class ThreeQuestions(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the task — I to iii
        self.title(tag=True)
        staff = ChordStaff([I_8A, III_8A], width=9.5)
        numerals = staff.numerals(["I", "iii"])
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(numerals), run_time=0.5)
        add_pitches_sound(self, list(I_8A), duration=1.5)
        self.caption("task")

        # {[2]} Checkpoint: question 1 — the bass takes the new root, E
        staff.voice(1, "bass").set_color(BLUE)
        self.play(FadeIn(staff.voice(1, "bass"), shift=DOWN * 0.1), FadeIn(staff.arrow(0, 1, "bass", color=BLUE)), run_time=0.5)
        add_pitches_sound(self, ["E3"], duration=1.2)
        self.caption("q1")

        # {[3]} Checkpoint: question 2 — the band, E and G, stays
        band = VGroup()
        for voice in ("alto", "soprano"):
            staff.voice(0, voice).set_color(GREEN)
            staff.voice(1, voice).set_color(GREEN)
            band.add(staff.voice(1, voice), staff.tie(0, voice, color=GREEN))
        self.play(FadeIn(band), run_time=0.5)
        add_pitches_sound(self, ["G4", "E5"], duration=1.4)
        self.caption("q2")

        # {[4]} Checkpoint: question 3 — what is missing: B, the tenor goes from C to B
        staff.voice(1, "tenor").set_color(HIGHLIGHT)
        self.play(FadeIn(staff.voice(1, "tenor"), shift=DOWN * 0.1), FadeIn(staff.arrow(0, 1, "tenor", color=HIGHLIGHT)), run_time=0.5)
        self.say("q3")
        play_voice(self, staff, "tenor", seconds=1.0)
        staff.voice(1, "tenor").set_color(HIGHLIGHT)
        self.settle(0.3)

        # {[5]} Checkpoint: think in motion — hear the connection
        self.say("motion")
        play_chords(self, staff, seconds=1.6, last=2.0)
        self.settle(0.4)

        # {[6]} Checkpoint: remember
        self.remember()


class LittlePhrases(LessonScene):
    def construct(self):
        # {[1]} Checkpoint: title; the frame — I at both ends
        self.title(tag=True)
        chords = [I_8A, III_8A, V_11A, I_8A]
        staff = ChordStaff(chords)
        numerals = staff.numerals(["I", "iii", "V", "I"])
        for i in (0, 3):
            staff.chord(i).set_color(HIGHLIGHT)
            numerals[i].set_color(HIGHLIGHT)
        self.play(FadeIn(staff.frame), FadeIn(staff.chord(0)), FadeIn(staff.chord(3)),
                  FadeIn(numerals[0]), FadeIn(numerals[3]), run_time=0.5)
        self.say("frame")
        play_chords(self, staff, order=[0, 3], seconds=1.4, last=1.6)
        self.settle(0.3)

        # {[2]} Checkpoint: the chain — each chord keeps a band with the one before
        bands = {0: ("alto", "soprano"), 1: ("tenor", "alto"), 2: ("alto",)}
        self.say("chain")
        for i in (1, 2, 3):
            ties = VGroup(*(staff.tie(i - 1, v, color=GREEN) for v in bands[i - 1]))
            mobs = [FadeIn(ties)]
            if i < 3:
                mobs += [FadeIn(staff.chord(i)), FadeIn(numerals[i])]
            self.play(*mobs, run_time=0.4)
            play_chords(self, staff, order=[i - 1, i], seconds=0.9, last=1.0)
        self.settle(0.3)

        # {[3]} Checkpoint: hear the whole phrase
        self.say("hear")
        play_chords(self, staff, seconds=1.2, last=2.0)
        self.settle(0.3)

        # {[4]} Checkpoint: no repeats inside — only I returns
        numerals[1].set_color(BLUE)
        numerals[2].set_color(BLUE)
        self.caption("no-repeat", extra=0.5)

        # {[5]} Checkpoint: remember
        self.remember()
