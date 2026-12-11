"""Generate the Fall 2026 PHY 317 (Classical Mechanics, Smith) course calendar.

Layout (2026-09-02, mirroring PHY 210's generator): a single-block
"Schedule" sheet with
Week | Class | Date | Topics | Reading Due | Prerequisites | PCCI | HW Due | Exams,
written as two chunks (header row repeated) split at fall break for the
half-semester Moodle embed, plus "HW Problem Lists" and "Grade Categories"
sheets. The old two-side-by-side-blocks print layout is in git history
before this date.

Content follows Will Raven's Fall 2025 PHY 317 sequence (Taylor,
Classical Mechanics) remapped onto the Smith Fall 2026 academic calendar;
his 39 teaching slots (including the Mountain Day holder and catch-up
days) mapped one-to-one onto Fall 2026's 39 scheduled MWF meetings.
Mountain Day (Wed Sep 23) took one and spent the holder (2026-09-24), so
38 are held: 35 content + 3 exams. His homework sets are kept intact (HW
Problem Lists sheet); only the due dates move.

The term dates, the shared no-class days, class_days(), the common guards,
due_on() and the xlsx writers are in shared/fall2026_calendar.py (2026-10-08);
this file holds 317's tables, the HW guards, the chapter-problem writer and
its sheet layout.

Usage: python make_fall2026_calendar.py OUTPUT.xlsx
"""
import sys
from datetime import date
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared"))
import fall2026_calendar as TERM  # noqa: E402
from calendar_rows import make_rows, effective_pcci, flex_summary  # noqa: E402

# ---------------------------------------------------------------- semester
# Smith Fall 2026 term dates and no-class days: shared/fall2026_calendar.py.
# NO_CLASS values are the calendar row's text, not a reason appended to
# "No class - ": Mountain Day is a Smith holiday, not an absence, and
# Michael wants it to read as one.
# PHY 317 meets W/F 1:20-2:35 and Mon 1:40-2:55 (registrar, verified
# 2026-08-17) -- same MWF days, so Will's slot mapping holds (39 scheduled,
# 38 held after Mountain Day).
FIRST_DAY = TERM.FIRST_DAY     # first MWF meeting (classes open Tue Sep 8)
LAST_DAY = TERM.LAST_DAY       # last MWF meeting
# Mountain Day 2026 (Wed Sep 23, in the core's NO_CLASS) dropped a meeting,
# which shifted every later slot back one and consumed the Oct 5 holder below.
# A 317-only lost meeting is added here; a Smith-wide one goes in the core's.
NO_CLASS = dict(TERM.NO_CLASS)
# Fri Nov 13: Michael was sick (317 only). Exam 2 moved to Fri Nov 20 and Exam 3 to Wed Dec 9;
# the last flex day (Dec 14) is gone (Michael, 2026-11-16).
NO_CLASS[date(2026, 11, 13)] = "No class"

# Days students must bring a laptop. The schedule sheet (embedded in Moodle)
# tags the topic "[BRING LAPTOP]" and the review checklist repeats it, so one
# list drives both (a student asked not to carry a laptop every day, 2026-09-14).
LAPTOP_DAYS = {date(2026, 9, 11), date(2026, 12, 14)}  # the chaos-notebook day: Dec 11 -> Dec 4 (2026-10-08 flex move), Dec 9 (2026-10-17 slip), Dec 11 again (2026-11-06 slip), Dec 14 (2026-11-16, Nov 13 lost)

def class_days():
    """The meetings held, in order (a generator)."""
    return TERM.class_days(NO_CLASS)

# ------------------------------------------------------------------ content
# (topic, reading, prerequisites) per teaching slot, in Will Raven's F2025
# order. Readings are Taylor chapter/sections, read before class.
# Prerequisites are Will's just-in-time review pointers: Knight = intro
# physics (PHY 117/118), Math Methods = Felder & Felder (PHY 210).
# Decided 2026-09-04 (Michael): exams as early as the homework allows --
# each exam comes after the last homework on its chapters has been
# RETURNED. RELAXED 2026-09-24 to "due before the exam", which is what
# Will actually did (his HW09 was due Fri Nov 7, Exam 2 Mon Nov 10, no
# return in between). The stricter rule was ours, and it was the thing
# forcing two sets onto adjacent class days. Michael: primary due dates
# for two sets are never adjacent -- students moved HW to Fridays because
# they lacked working time, and a set on each of two consecutive class
# days is a nonstarter. Where a set is not returned in time, its solutions
# go up the morning after it is due so students can self-check.
#   Exam 1 = Fri Oct 16. Was Fri Oct 9 (Will's exact slot); moved after
#     Mountain Day cost a meeting, because the Friday HW rule adopted
#     2026-09-19 put HW04 on Oct 9 and a set must not be due after the
#     exam that covers it. The move is a three-row rotation -- Ch 5 still
#     gets Oct 9 / Oct 14 / Oct 19 -- and it buys what no earlier
#     arrangement had: HW04 graded and RETURNED before the Ch 2-4 exam.
#   Exam 2 = Mon Nov 16. Was Wed Nov 11; moved 2026-09-24 so HW08 and
#     HW09 each get their own Friday (Nov 6, Nov 13) instead of landing on
#     Wed Nov 4 and Fri Nov 6. This is Will's own shape -- Exam 2 the class
#     day after the HW, all of Ch 8 taught before it -- and it restores
#     changing orbits (8.7-8.8) to its place ahead of the exam.
#   Exam 3 = Mon Dec 7 (Will's was 37; Michael: fine as is).
#   2026-11-16: Fri Nov 13 lost (Michael sick); Exam 2 -> Fri Nov 20, Exam 3 -> Wed Dec 9 so the
#     double pendulum (Mon Dec 7) still precedes the exam that covers it.
# Keyed by DATE. They were keyed by 0-based slot index until 2026-09-24,
# when deleting a meeting silently moved all three exams; a date says what
# it means and the build asserts it lands on a class day.
# Every slot is 75 min, so the weekday changes nothing else.
# Exam coverage per Will's syllabus (his calendar row "Ch 9-11" for Exam 3
# was a typo; the 3x3 redemption-problem arithmetic proves 8, 9, 11).
EXAMS = {
    date(2026, 10, 16): ("EXAM 1 (Ch 2-4)", {2, 3, 4}),
    date(2026, 11, 20): ("EXAM 2 (Ch 5-7)", {5, 6, 7}),
    date(2026, 12, 9): ("EXAM 3 (Ch 8, 9, 11)", {8, 9, 11}),
}
CONTENT = [
    ("Syllabus; notation; Newton's laws; polar coordinates", "Ch. 1",
     "Knight: Ch. 3 (Vectors), Ch. 4-6 (Forces)"),
    ("Newton's laws", "Ch. 1",
     "Knight: Ch. 3 (Vectors), Ch. 4-6 (Forces)\n"
     "Math Methods: Ch. 5 (Cylindrical and Spherical Coordinates)\n"
     "Other: Algebra"),
    ("Linear drag force; terminal velocity", "2.1-2.2",
     "Knight: Ch. 5 (Drag)\nMath Methods: Ch. 1 (Intro to ODEs)\n"
     "Other: Algebra, graphs, integrals, derivatives"),
    ("Trajectories and range; quadratic air drag", "2.3-2.4",
     "Knight: Ch. 4 (Kinematics in 2D)\nMath Methods: Ch. 1 (Intro to ODEs)\n"
     "Other: Algebra, graphs, integrals, derivatives"),
    # Reading widened 2.5 -> 2.5-2.7 (coverage audit 2026-09-03): Will's
    # labels were narrower than what he taught; HW02's 2.53 is section 2.7.
    ("Lorentz force law; cyclotron motion", "2.5-2.7",
     "Knight: Ch. 3 (Vectors), Ch. 22-23 (Electromagnetism Review)\n"
     "Math Methods: Ch. 3 (Complex numbers, Euler's equation), "
     "Ch. 8 (Vector Calculus)\nOther: Cross products"),
    ("Conservation of momentum; rocket motion", "3.1-3.2",
     "Knight: Ch. 11 (Impulse and Momentum)\n"
     "Other: Integrals, vector components"),
    ("Center of mass; angular momentum", "3.3-3.4",
     "Knight: Ch. 11 (Momentum), Ch. 12 (Rotation)\n"
     "Other: Integrals, vector components, cross products"),
    ("Moment of inertia; conservation of angular momentum", "3.5",
     "Knight: Ch. 12 (Rotation of Rigid Body)\n"
     "Other: Integrals, vector components"),
    ("Work-KE theorem; conservative forces", "4.1-4.3",
     "Knight: Ch. 9-10 (Work and Kinetic Energy)\n"
     "Math Methods: Ch. 8 (Line integrals, curls)"),
    ("Potential energy; graphs of PE functions", "4.4-4.7",
     "Knight: Ch. 9-10 (Potential Energy)\n"
     "Other: Full derivatives and chain rule"),
    ("Central forces; multiparticle systems", "4.8-4.10",
     "Knight: Ch. 12 (Gravity)\nMath Methods: Ch. 5 (Spherical "
     "Coordinates), Ch. 8 (Gradients in spherical)"),
    # The Mountain Day holder that sat here (a Ch 1-4 problem session if no
    # class had been lost) was SPENT on 2026-09-24: Mountain Day took Wed
    # Sep 23, so every slot from Sep 25 on moved back one into this one.
    # That is the rule working as designed (TODO item 6), not a cut.
    ("Spring forces; simple harmonic oscillator; the 2D oscillator", "5.1-5.2",
     "Knight: Ch. 15 (Oscillations)\nMath Methods: Ch. 6 (Oscillations)"),
    ("Damped SHO", "5.3-5.4",
     "Math Methods: Ch. 1 (ODEs)"),
    ("Forced damped SHO; resonance", "5.5-5.6",
     "Math Methods: Ch. 3 (Complex Numbers), Ch. 1 (ODEs)"),
    ("Fourier series analysis of driven SHO", "5.7-5.8",
     "Math Methods: Ch. 9 (Fourier Series and Transforms)"),
    ("Calculus of variations; Fermat's principle; Euler-Lagrange", "6.1-6.2",
     "Math Methods: Ch. 4 (Partial Derivatives), Ch. 5 (Integration)"),
    ("Euler-Lagrange equation; brachistochrone problem", "6.3",
     "Math Methods: Ch. 4 (Partial Derivatives)"),
    ("Multiple variables; generalized coordinates", "6.4", ""),
    ("Lagrange's equations; Hamilton's principle", "7.1", ""),
    ("Constrained systems; generalized coordinates", "7.2-7.3", ""),
    # 7.8 added 2026-09-02 (Michael asked for a simple Noether's theorem):
    # Taylor 7.8 IS the simple version -- translation invariance of L gives
    # conservation of P, time-translation invariance gives conservation of
    # the Hamiltonian, and Taylor names Noether explicitly. Will never
    # assigned 7.8 (his only Noether mention was one line of Ch 4 ink).
    # Will's row read "7.5, 7.9" with the topic "Lagrange multipliers";
    # in Taylor, multipliers are 7.10 and 7.9 is magnetic forces. The topic
    # is what he taught (his HW08 has 7.10-the-problem, none from 7.9), so
    # the reading says 7.10. Flagged in TODO.
    ("Examples of Lagrange's equations; Noether's theorem (symmetries and "
     "conservation laws); Lagrange multipliers", "7.5, 7.8, 7.10",
     ""),
    ("Central forces; reduced mass; equations of motion", "8.1-8.4",
     "Knight: Ch. 12 (Gravity)"),
    ("Orbits", "8.5-8.6",
     "Math Methods: Ch. 1 (ODEs)\nCalculus I & II"),
    ("Changing orbits", "8.7-8.8", "Calculus I & II"),
    # Our weekday grid gives more slots before Exam 2 than Will's did, so
    # Ch 9 splits: 9.1-9.5 run Wed Nov 11 and Fri Nov 13, the rest after the
    # exam (2026-10-08: the Nov 13 catch-up day was bumped to the end of
    # term with the other flex days). Teaching Ch 9 ahead of a Ch 5-7 exam
    # is no stranger than Ch 5 ahead of the Ch 2-4 exam.
    ("Accelerating frames; tides", "9.1-9.2",
     "Math Methods: Ch. 8 (Vector Calculus)"),
    ("Angular velocity; rotating frames", "9.3-9.5",
     "Math Methods: Ch. 8 (Vectors in Curvilinear Coordinates)"),
    # 9.6-9.7 -> 9.6-9.8 (audit 2026-09-03): HW11's 9.28, 9.29 are 9.8.
    ("Centrifugal force; Coriolis force", "9.6-9.8", ""),
    ("Coupled oscillators; two masses and three springs", "11.1-11.2",
     "Knight: Ch. 15 (Oscillations)\nMath Methods: Ch. 6 "
     "(Eigenvectors/Eigenvalues)\nReview the ideas behind basis vectors"),
    ("Normal coordinates; weakly coupled oscillators; start the double "
     "pendulum", "11.2-11.4",
     "Math Methods: Ch. 6 (Eigenvectors/Eigenvalues)"),
    # Swapped 2026-09-02 (Will had catch-up then double pendulum); the
    # catch-up day sat before Exam 3 until 2026-10-08, when the flex days
    # moved to the end of term. Chaos (Ch 12, not on Exam 3) now precedes
    # Exam 3 as it did for Will (his chaos days were Dec 3 and 5, exam Dec 8).
    ("Double pendulum", "11.4", ""),
    # 12.1-12.3 -> 12.1-12.5 (audit 2026-09-03): Will's chaos notebooks are
    # bifurcation and Lyapunov exponents = 12.4-12.5; HW13 draws on both.
    ("Chaos: the driven damped pendulum; period doubling", "12.1-12.4", ""),
    # Liouville aside lives here (TODO item 20; materials in
    # ../../../FluctuationTheorems/01-classical-mechanics/).
    ("Chaos: sensitivity to initial conditions; Liouville aside",
     "12.4-12.5", ""),
]

# The predecessor's day for each CONTENT row, in order: Will's F2025 meeting (his date; the ink
# timeline in private/F2026PrepPacks/_shared/will-ink-timeline.md is keyed by it, and his files are
# WillF2025/GoogleDrive/PHY317/ChN/). ONE copy, in data: the pack page and plan_overview read it,
# a from-scratch build finds the day's slides from it. Rows 1-11 are his first eleven meetings one
# for one; after that the exam shift and the Ch 9 split re-pair days (see the comments on CONTENT).
# 2025-10-22 was Travis Norsen's guest class (no ink). Exam and review days are in
# PREDECESSOR_ASSESSMENT, keyed by OUR date like EXAMS, so a lost meeting cannot shift them.
PREDECESSOR_CONTENT = [
    "2025-09-05", "2025-09-08",                                            # Ch 1
    "2025-09-10", "2025-09-12", "2025-09-15",                              # Ch 2
    "2025-09-17", "2025-09-19", "2025-09-22",                              # Ch 3
    "2025-09-24", "2025-09-26", "2025-09-29",                              # Ch 4
    "2025-10-03", ["2025-10-08", "2025-10-10"], "2025-10-10",              # Ch 5 days 1-3 (before our Exam 1); class 13 straddles: W22-W23 pulled forward (2026-10-07)
    "2025-10-15",                                                          # Ch 5 day 4
    "2025-10-17", "2025-10-20", "2025-10-22",                              # Ch 6 (Oct 22: guest)
    "2025-10-24", "2025-10-27", "2025-10-29",                              # Ch 7
    "2025-10-31", "2025-11-03", "2025-11-05",                              # Ch 8
    "2025-11-12",                                                          # Ch 9 day 1 (before our Exam 2)
    "2025-11-14", "2025-11-17",                                            # Ch 9 days 2-3
    "2025-11-19", "2025-11-21", "2025-12-01",                              # Ch 11
    "2025-12-03", "2025-12-05",                                            # Ch 12
]
PREDECESSOR_ASSESSMENT = {
    date(2026, 10, 16): "2025-10-06",   # his Exam 1
    date(2026, 11, 20): "2025-11-10",   # his Exam 2
    date(2026, 12, 9): "2025-12-08",    # his Exam 3
}
# Flex days (2026-10-08, Michael): days with no content of their own, the budget a slip spends and
# the place extra time goes (Noether's theorem first, Taylor 7.8 beyond the simple version;
# Jarzynski second). Will's catch-up days (Fri Nov 7 and Mon Nov 24 2025, before each of his last
# two exams) and his last day (Wed Dec 10) had no slides, no ink and no notebook: genuinely open
# days. Michael (2026-10-08 evening): do not hold them where Will held them; bump the content
# forward and put the open days at the END of the term, marked flex OR Noether OR Jarzynski
# (lilac on the course map and the schedule). Keyed by date like EXAMS. A flex day used for a
# topic is moved into CONTENT.
FLEX_TOPIC = "Flex day: Noether's theorem (Taylor 7.8) OR Jarzynski OR catch-up"
# 2026-11-16: the lost Fri Nov 13 took the third flex day (was Dec 14, "Last day: flex"); the two
# left are the ones the 2026-10-19 and 2026-11-06 slips consume, so none is open.
FLEX = {
    date(2026, 12, 11): FLEX_TOPIC,
    date(2026, 12, 14): FLEX_TOPIC,
}
PREDECESSOR_FLEX = {                    # his open days, in order
    date(2026, 12, 11): "2025-11-07",   # his catch-up day before Exam 2
    date(2026, 12, 14): "2025-11-24",   # his catch-up day before Exam 3
}
# Slips (2026-10-08): (date of the class, +1 or -1, note). +1 = that class ran a whole day long:
# the content after it moves one meeting later, the next class becomes "<topic> (continued)",
# and the next flex day is consumed. -1 = the content planned for the class after that date was
# already covered: it is dropped, later content moves one meeting earlier, and a new flex day
# appears before the next flex day. shared/slip.py appends here and moves the pack folders.
SLIPS = [
    (date(2026, 10, 19), +1, 'Mon Oct 19 is the Exam 1 hand-back (review + class time on revisions after an exam that ran too long); class 16 covers a minimum of its plan, the rest continues Wed Oct 21'),
    (date(2026, 11, 6), +1, "class 24 (Fri Nov 6) ran as the Lagrange-points handout day; Will's Ch 8 Day 1 did not run (teaching log 2026-11-06)"),
]
assert len(PREDECESSOR_CONTENT) == len(CONTENT), "one predecessor day per CONTENT row"
assert set(PREDECESSOR_ASSESSMENT) == set(EXAMS), "one predecessor day per exam"
assert set(PREDECESSOR_FLEX) == set(FLEX), "one predecessor day per flex day"


def rows():
    """The term, one dict per meeting (shared/calendar_rows.py): n, date, kind, topic, reading, extra
    (the prerequisites), predecessor, pcci. Flex days and slips applied. THE sequence every
    consumer reads; CONTENT is positional input only."""
    return make_rows(class_days(), CONTENT, {d: EXAMS[d][0] for d in EXAMS}, FLEX, SLIPS,
                     PREDECESSOR_CONTENT, PREDECESSOR_ASSESSMENT, PREDECESSOR_FLEX, _PCCI,
                     CONTINUED_PCCI)


term_rows = rows          # alias for build(), whose local list is also called rows


def predecessor_days():
    """{class number (meetings held): Will's day 'YYYY-MM-DD', or a list when the class straddles two of his
    days (the first is the main one)}."""
    return {r["n"]: r["predecessor"] for r in rows()}


# -------------------------------------------------------------------- HW
# Will's 13 sets are kept intact; only the due dates move. His HW was due
# Fridays covering the Wed-Fri-Mon block that ended four days earlier. Our
# semester opens on a Wednesday, so the same blocks fall Mon-Wed-Fri and a
# Friday deadline would land ON the block's last teaching day (the exact
# defect PHY 210's coverage audit found). Rule adopted 2026-09-02:
#
#   HW is due WEDNESDAYS at 10:00 PM and covers the previous Mon/Wed/Fri
#   (five days after the last class it draws on), with these one-offs:
#   HW04 Mon Oct 5 (so it is back before Exam 1 on Fri Oct 9); HW06 Fri
#   Oct 23 (5.7-5.8 is taught Mon Oct 19); HW09 Fri Nov 6 (so it is back
#   Mon Nov 9, before Exam 2 on Wed Nov 11); HW11 Mon Nov 30 (the
#   Wednesday is Thanksgiving; Will made the same Monday move); HW12 Fri
#   Dec 4 (the Ch 11 practice must precede Exam 3). HW13 lands in reading
#   period (Will's was the day after his last class).
#
# UPDATED 2026-09-24 (exams moved to Fri Oct 16 and Mon Nov 16; see EXAMS):
# the one-off dates in the two paragraphs above are history. The HWS tuples
# below hold the current dates (HW04 Fri Oct 9, HW08 Fri Nov 6, HW09 Fri
# Nov 13).
#
# Tuples: (hw, due, covers_through, chapters, covers, problems).
# covers_through = the last class day whose material the set draws on;
# the build asserts due > covers_through, that no due date lands on a
# no-class day or an exam day, and that every set precedes the exam that
# covers its chapters. Problem lists from Will's F2025 PDFs (private/
# WillF2025/MoodleCourse/extracted/03_Homework/); custom problems are
# written out in full in the Moodle descriptions, not here.
# DECIDED 2026-09-19 (the class, with Michael): homework is due FRIDAYS
# 10:00 PM from HW02 on -- each set the Friday after the block it draws on
# (HW02 was the first, moved from Wed Sep 23 to Fri Sep 25; HW01 had been
# extended to Fri Sep 18). HISTORY (superseded 2026-09-24, when the exams
# moved): "Exams stay put, so three sets keep non-Friday dates: HW04 Mon
# Oct 5 (Exam 1 Fri Oct 9), HW08 Wed Nov 4 (HW09 owns Fri Nov 6 before
# Exam 2), HW11 Mon Nov 30". CURRENT: only two sets are not on a Friday,
# HW11 Mon Nov 30 (Fri Nov 27 is Thanksgiving; the alternative Wed Dec 2
# was not taken) and HW13 Mon Dec 14, the last class day (Michael,
# 2026-09-24; it had been Fri Dec 18, in reading period). Will's was Thu
# Dec 11, also his last week rather than reading period, so this is closer
# to his. Nothing is now due on a non-class day. Rationale and options:
# private/MoodleBuild/hw-due-shift-2026-09-17.html. Live Moodle still had
# HW03-HW13 on the old dates at the 2026-09-19 backup; the report of that
# date lists the edits.
HWS = [
    (1, date(2026, 9, 18), date(2026, 9, 11), {1},
     "Ch 1: Newton's laws, polar coordinates",
     "1.27, 1.45, 1.46, 1.49 [see in-class 1.47 for cylindrical "
     "coordinates], 1.50 [computational]"),
    (2, date(2026, 9, 25), date(2026, 9, 18), {2},
     "Ch 2: projectiles with drag; charged particles",
     "2.14 [look up the integral], 2.31, 2.36, 2.39, 2.42 [2.41 is in the "
     "posted Ch 2 in-class solutions; read back in class Mon Sep 21], 2.53"),
    (3, date(2026, 10, 2), date(2026, 9, 28), {3},
     "Ch 3: momentum, rockets, center of mass, angular momentum",
     "3.8, 3.13 [uses 3.11(b) from class], 3.19, 3.35, 3.36; challenge: "
     "chain pulled off a table at constant speed"),
    (4, date(2026, 10, 9), date(2026, 10, 5), {4},
     "Ch 4: energy",
     "4.4, 4.8, 4.13 [optional math review], 4.24(a-c), 4.36, 4.39 "
     "[advanced, optional], 4.53; custom: variation of gravity with height"),
    (5, date(2026, 10, 16), date(2026, 10, 7), {5},
     "5.1-5.2: Hooke's law, simple harmonic motion",
     "5.4 [geometry diagram supplied], 5.7, 5.13"),
    (6, date(2026, 10, 23), date(2026, 10, 19), {5},
     "5.3-5.8: 2D and damped oscillators, resonance, Fourier series",
     "5.28, 5.32 [optional], 5.43; custom: RLC circuit as an SHO; custom: "
     "square-wave Fourier drive (or 5.49)"),
    (7, date(2026, 10, 30), date(2026, 10, 23), {6},
     "6.1-6.3: calculus of variations, Euler-Lagrange, brachistochrone",
     "6.7, 6.11, 6.14, 6.17; custom: brachistochrone revisited (6.25 "
     "recast; tautochrone)"),
    (8, date(2026, 11, 6), date(2026, 10, 30), {6, 7},
     "6.4, 7.1-7.3: several variables; Lagrange's equations; constraints",
     "6.23 [hints], 6.24 [advanced, optional], 6.27, 7.3, 7.10 [hint], 7.14"),
    # Due Fri Nov 13, before Exam 2 on Mon Nov 16 (both moved 2026-09-24;
    # the exam rule is now "due before the exam"). 8.2 is taught Wed Nov 4.
    (9, date(2026, 11, 13), date(2026, 11, 9), {7, 8},    # 8.2's T split is class 25, Mon Nov 9, after the 2026-11-06 slip
     "7.5, 7.8, 7.10, 8.1-8.2: Lagrangian examples; Noether; multipliers; "
     "two-body setup",
     "7.27, 7.31, 7.34, 7.38 [optional challenge], 7.46 [Noether: rotational "
     "invariance gives conservation of L_z], 8.2"),
    (10, date(2026, 11, 20), date(2026, 11, 16), {8},    # changing orbits is Mon Nov 16 after the lost Nov 13; due on the Exam 2 day (HW_ON_EXAM_DAY)
     "8.3-8.8: central-force motion, orbits, changing orbits",
     "8.9, 8.13, 8.14 [optional challenge], 8.15, 8.18, 8.23"),
    # END-OF-TERM CUT (Michael, 2026-11-30; plan: reports/courses-reschedule-plan-2026-11-29.html). The lost Nov 13
    # left three sets and fourteen required problems in the last two weeks. Now: HW11 and HW12 are ONE set, handed
    # in as HW11 on Fri Dec 4 (HW_MERGED_INTO below), four required problems, one per high note of Will's F2025
    # Exam 3 (8.33 thrust factor; 9.9 the Coriolis vector; 9.17 the centrifugal term; 11.6 M, K, frequencies,
    # modes); HW13 is two required problems, due Tue Dec 15. Everything else that was assigned is optional.
    # 11.14 is optional because the double pendulum is taught Mon Dec 7, after the due date (this was the
    # "DECISION OWED" of 2026-11-06); 12.6 because at that drive strength the motion is periodic, so 12.13 is
    # the chaos problem. Was: HW11 Wed Dec 2 "8.27 [optional challenge], 8.33, 9.3, 9.9, 9.15, 9.17, 9.28,
    # 9.29 [optional challenge]"; HW12 Mon Dec 7 "11.6, 11.9, 11.12, 11.14, 11.17 [optional]"; HW13 Mon Dec 14
    # "12.1, 12.6, 12.7, 12.8-12.10 [optional], 12.13 + custom parts (b), (c)".
    (11, date(2026, 12, 4), date(2026, 12, 2), {8, 9, 11},
     "8.8, Ch 9, 11.1-11.2: changing orbits; centrifugal and Coriolis forces; "
     "coupled oscillators",
     "8.33, 9.9, 9.17, 11.6. Optional, not graded: 8.27, 9.3, 9.15 "
     "[Northampton colatitude 48 deg], 9.28, 9.29, 11.9, 11.12, 11.14 "
     "[Lagrangian supplied as a check], 11.17"),
    (12, date(2026, 12, 4), date(2026, 12, 2), {11},
     "Ch 11: merged into HW11",
     "none: handed in as part of HW11; the HW11 score is entered for HW12 too"),
    (13, date(2026, 12, 15), date(2026, 12, 14), {12},    # 12.13's Lyapunov exponent is class 37, Mon Dec 14; Tue Dec 15 is the last day of Smith classes
     "Ch 12: chaos",
     "12.1, 12.13 + custom parts (b), (c). Optional, not graded: 12.6, 12.7 "
     "[computational: use the class program or write your own], 12.8-12.10"),
]

# Extra (non-HW) due dates shown in the HW Due column.
EXTRA_DUE = {}

# No-penalty grace dates: {hw: date}. The set keeps its real deadline in
# HWS -- that is what the guards below test and what Moodle's Due date must
# say -- and the calendar shows a SECOND row on the grace date, which is
# Moodle's Cut-off. Decided 2026-09-24: HW05 is due the day of Exam 1, and
# Michael would rather extend the set than move either date.
HW_GRACE = {5: date(2026, 10, 19)}

# Sets deliberately due on an exam day. Allowed only where the exam does not
# cover the set's chapters (HW05 is Ch 5; Exam 1 is Ch 2-4) -- the
# chapters-overlap guard below is the one that actually matters.
HW_ON_EXAM_DAY = {5, 10}    # HW10 is Ch 8; Exam 2 (Ch 5-7) moved onto its date 2026-11-16

# Sets due on a day that became a no-class day after the deadline passed (HW09: Fri Nov 13).
HW_DUE_ON_LOST_DAY = {9}

# Sets with no work of their own: {set: the set it is handed in with}. The Moodle item and the
# gradebook column stay (13 sets, lowest dropped), nothing is submitted there, and Michael enters the
# other set's score in it. The same-day and due-order guards skip these; the course map shows no due
# chip for them (Michael, 2026-11-30: HW12 into HW11).
HW_MERGED_INTO = {12: 11}

# ---------------------------------------------------------------- PCCIs
# Pre-Class Check-Ins, same machinery as PHY 210 (decision 2026-09-02):
# a short problem due on paper at the start of class, good-faith graded,
# the participation/attendance artifact. Will's "Look At" problems (the
# Taylor problems he had students look at before class; solutions posted
# per chapter, transcribed 2026-09-02 from his image PDFs into
# private/F2026PrepPacks/_shared/will-problem-tables.md) are the source
# wherever he had one for that day; where his day had none, a one-line
# reading prompt. One problem per day (Taylor's easiest-starred where he
# listed two) so the <15-minute promise holds. Exam days get none.
_PCCI = {   # the hand table; PCCI below is the effective one (a PCCI follows its topic after a slip)
    # No PCCI on day 1 (nobody has the syllabus before the first class).
    # Ch 1 (Will's Look-At, no day split: 1.4, 1.6, 1.10, 1.11, 1.31, 1.35)
    date(2026, 9, 11): "Read the syllabus and bring one question or comment; "
                       "and 1.10",
    # Ch 2 (Will's Look-At: Wed 2.1, 2.5, 2.7 / Fri 2.16, 2.25 / Mon 2.49;
    # he circled 2.7 in class)
    date(2026, 9, 14): "2.7",
    date(2026, 9, 16): "2.25",
    date(2026, 9, 18): "2.49",
    # Ch 3 (Will's Look-At: Wed 3.7 / Fri 3.16, 3.17, 3.25 / Mon 3.32)
    date(2026, 9, 21): "3.7",
    date(2026, 9, 25): "3.16",
    date(2026, 9, 28): "3.32",
    # Ch 4 (Will's Look-At: Wed 4.7, 4.16 / Fri 4.31 / Mon 4.41)
    date(2026, 9, 30): "4.7",
    date(2026, 10, 2): "4.31",
    date(2026, 10, 5): "4.41",
    # The Oct 5 problem-session PCCI is gone with its slot (Mountain Day).
    # Ch 5 -- Oct 16 is Exam 1, so 5.21 and 5.35 sit either side of recess.
    date(2026, 10, 7): "5.1",
    date(2026, 10, 9): "5.21",
    date(2026, 10, 14): "5.35",
    date(2026, 10, 19): "5.47",
    # Ch 6-7
    date(2026, 10, 21): "6.3",
    date(2026, 10, 23): "6.8",
    date(2026, 10, 26): "6.20",
    date(2026, 10, 28): "7.1",
    date(2026, 10, 30): "Read 7.2-7.3: in a sentence, what makes a "
                        "constraint holonomic? Give one example of each kind",
    date(2026, 11, 2): "7.17",
    # Ch 8. Keys are the rows' ORIGINAL dates (before any slip); after the 2026-11-06 slip the
    # orbits row (8.5-8.6) sits on Wed Nov 11 and changing orbits (8.7-8.8) on Fri Nov 13.
    # 8.19 was already assigned for Mon Nov 9 when class 24 ran a day long, and a student had done
    # it, so it stays there (Michael, 2026-11-06): it is the continued day's PCCI (CONTINUED_PCCI),
    # and the orbits row takes 8.28 at its posted date, Wed Nov 11 (it is 8.6 material, that day's
    # reading). The changing-orbits day (Fri Nov 13) then has none; Will's look-at for it was 8.32,
    # Michael's call whether to assign it.
    date(2026, 11, 4): "8.6",
    date(2026, 11, 6): "8.28",
    # Ch 9 -- 9.1 before Exam 2 (Mon Nov 16), the rest after
    date(2026, 11, 11): "9.1",
    date(2026, 11, 16): "9.7",
    date(2026, 11, 18): "9.12",
    # Ch 11
    date(2026, 11, 23): "11.1",
    date(2026, 11, 30): "Read 11.3: in a sentence or two, what happens to "
                        "the energy of two weakly coupled pendulums over time?",
    date(2026, 12, 2): "Write down the Lagrangian of a simple pendulum "
                        "(length L, angle phi); no need to solve it",
    # 2026-11-16: keys from 9.7 on moved one meeting for the lost Nov 13; the flex day's
    # "Bring one question for the final-exam review" went with the Dec 14 flex day.
    # Ch 12 (keys are the original dates: Dec 2 and 4, before Exam 3 as Will had it; after the two slips the
    # two chaos days are Dec 9 and 11, after Exam 3, and Dec 14 is the one flex day left)
    date(2026, 12, 4): "Read 12.1-12.2: in a sentence, what does it mean "
                       "for an equation of motion to be linear, and what do "
                       "we lose when it isn't?",
    date(2026, 12, 7): "Log into jupyterhub.smith.edu and open the "
                       "chaos_day2_explore notebook on Moodle; bring your laptop",
}
# The PCCI of a slip-made "(continued)" day, keyed by its actual date (calendar_rows.continued_pcci).
CONTINUED_PCCI = {
    date(2026, 11, 9): "8.19",   # see the Ch 8 note in _PCCI
}
PCCI = effective_pcci(rows())


# ------------------------------------------------- chapter problem lists
# Will's three streams per chapter, transcribed from his F2025 Moodle
# backup (private/F2026PrepPacks/_shared/will-problem-tables.md and the
# Ch 1-4 deck extractions): "Look at" = problems students study before
# class (solutions posted; OUR PCCIs are drawn from these, one per day),
# "In class" = his optional in-class menu (practice time, mostly never worked: Will, 2026-09-22), "Homework" = the graded sets
# (kept exactly as Will assigned them, plus 7.46 on HW09). Days are
# class days within the chapter in our sequence. This feeds the
# "Chapter Problems" sheet and ChapterProblemLists.md, the source for the
# chapter-opening slide (Look at / In class / Homework, three columns).
CHAPTER_PROBLEMS = {
    1: dict(lookat=[["1.4", "1.6", "1.10", "1.11", "1.31", "1.35"]],
            inclass=[["1.9", "1.18", "1.26", "1.43", "1.47", "1.48"]],
            hw=[("HW01", ["1.27", "1.45", "1.46", "1.49", "1.50 (computational)"])]),
    2: dict(lookat=[["2.1", "2.5", "2.7"], ["2.16", "2.25"], ["2.49"]],
            inclass=[["2.4", "2.11", "2.12", "2.13"], ["2.33", "2.34", "2.35", "2.41"],
                     ["2.52", "2.54"]],
            hw=[("HW02", ["2.14", "2.31", "2.36", "2.39", "2.42", "2.53"])]),
    3: dict(lookat=[["3.7"], ["3.16", "3.17", "3.25"], ["3.32"]],
            inclass=[["3.5", "3.10", "3.11"], ["3.21", "3.27"], ["3.29", "3.34"]],
            hw=[("HW03", ["3.8", "3.13", "3.19", "3.35", "3.36",
                          "chain lifted at constant speed (optional challenge)"])]),
    4: dict(lookat=[["4.7", "4.16"], ["4.31"], ["4.41"]],
            inclass=[["4.2", "4.3", "4.12", "4.15"], ["4.23", "4.26", "4.28"],
                     ["4.46", "4.48"]],
            hw=[("HW04", ["4.4", "4.8", "4.13 (optional)", "4.24(a-c)",
                          "Variation of gravity with height", "4.36",
                          "4.39 (advanced, optional)", "4.53"])]),
    5: dict(lookat=[["5.1", "5.3"], ["5.21"], ["5.35"], ["5.47"]],
            inclass=[["5.6", "5.8", "5.12"], ["5.22", "5.26"],
                     ["5.40", "5.41", "5.42", "5.44"], ["5.49"]],
            hw=[("HW05", ["5.4", "5.7", "5.13"]),
                ("HW06", ["5.28", "5.32 (optional)", "5.43", "RLC circuit as an SHO",
                          "Square-wave drive (or 5.49)"])]),
    6: dict(lookat=[["6.3", "6.4"], ["6.8"], ["6.20"]],
            inclass=[["6.1", "6.2"], ["6.9", "6.18"], ["6.21", "6.25"]],
            hw=[("HW07", ["6.7", "6.11", "6.14", "6.17", "Brachistochrone revisited"]),
                ("HW08", ["6.23", "6.24 (advanced, optional)", "6.27"])]),
    7: dict(lookat=[["7.1", "7.2"], [], ["7.17", "7.19"]],
            inclass=[["7.4", "7.8"], ["7.9"], ["7.20", "7.33", "7.36"]],
            hw=[("HW08", ["7.3", "7.10", "7.14"]),
                ("HW09", ["7.27", "7.31", "7.34", "7.38 (optional challenge)",
                          "7.46 (Noether)"])]),
    8: dict(lookat=[["8.6", "8.8"], ["8.19", "8.20"], ["8.28", "8.32"]],
            inclass=[["8.3", "8.10"], ["8.12", "8.21"], ["8.29", "8.33", "8.34"]],
            hw=[("HW09", ["8.2"]),
                ("HW10", ["8.9", "8.13", "8.14 (optional challenge)", "8.15", "8.18", "8.23"]),
                ("HW11", ["8.33", "8.27 (optional)"])]),
    9: dict(lookat=[["9.1"], ["9.7"], ["9.12", "9.13"]],
            inclass=[["9.2"], ["9.8"], ["9.14", "9.16", "9.19"]],
            hw=[("HW11", ["9.9", "9.17", "9.3 (optional)", "9.15 (optional)", "9.28 (optional)", "9.29 (optional)"])]),
    11: dict(lookat=[["11.1"], [], []],
             inclass=[["11.2", "11.3"], ["11.5"], []],
             hw=[("HW11", ["11.6", "11.9 (optional)", "11.12 (optional)", "11.14 (optional)", "11.17 (optional)"])]),
    12: dict(lookat=[[], []],
             inclass=[["chaos_day1_explore notebook: period exploration, Poincare section, Taylor Figs. 12.17-12.18"],
                      ["chaos_day2_explore notebook: bifurcation diagram, Lyapunov exponent"]],
             hw=[("HW13", ["12.1", "12.13 + parts (b), (c)", "12.6 (optional)", "12.7 (optional)",
                           "12.8-12.10 (optional)"])]),
}


def write_chapter_problems(wb, md_path):
    """One sheet row per chapter-day, plus a markdown file for the slides."""
    header_font = Font(bold=True)
    header_fill = PatternFill("solid", fgColor="D9E1F2")
    wrap = Alignment(wrap_text=True, vertical="top")
    ws = wb.create_sheet("Chapter Problems")
    ws.append(["Chapter", "Day", "Look at (PCCI source)", "In class", "Homework"])
    for cell in ws[1]:
        cell.font = header_font; cell.fill = header_fill
    lines = ["# Chapter problem lists (Taylor, Classical Mechanics 2005)", "",
             "Three streams per chapter, in Will Raven's F2025 format: **Look at** =",
             "study before class (solutions posted; our PCCIs are one of these per",
             "day), **In class** = worked together, **Homework** = the graded set.",
             "Generated by `make_fall2026_calendar.py` from `CHAPTER_PROBLEMS`; the",
             "chapter-opening slide is these three columns.", ""]
    for ch, d in CHAPTER_PROBLEMS.items():
        ndays = max(len(d["lookat"]), len(d["inclass"]))
        hw_lines = [f"{name}: " + ", ".join(items) for name, items in d["hw"]]
        for i in range(ndays):
            la = ", ".join(d["lookat"][i]) if i < len(d["lookat"]) else ""
            ic = ", ".join(d["inclass"][i]) if i < len(d["inclass"]) else ""
            ws.append([ch if i == 0 else None, f"Day {i + 1}", la, ic,
                       "\n".join(hw_lines) if i == 0 else None])
        lines += [f"## Chapter {ch}", "",
                  "| Day | Look at | In class |", "| --- | --- | --- |"]
        for i in range(ndays):
            la = ", ".join(d["lookat"][i]) if i < len(d["lookat"]) else "--"
            ic = ", ".join(d["inclass"][i]) if i < len(d["inclass"]) else "--"
            lines.append(f"| {i + 1} | {la or '--'} | {ic or '--'} |")
        lines += ["", "Homework: " + "; ".join(hw_lines), ""]
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = wrap
    for j, w in enumerate([9, 7, 30, 44, 60]):
        ws.column_dimensions[openpyxl.utils.get_column_letter(j + 1)].width = w
    Path(md_path).write_text("\n".join(lines))

# ---------------------------------------------------------------- build
def ch_label(chapters):
    """{6, 7} -> 'Ch 6-7'; {8, 9, 11} -> 'Ch 8-9, 11'."""
    cs = sorted(chapters)
    runs, start, prev = [], cs[0], cs[0]
    for c in cs[1:]:
        if c == prev + 1:
            prev = c
        else:
            runs.append((start, prev))
            start = prev = c
    runs.append((start, prev))
    return "Ch " + ", ".join(
        str(a) if a == b else f"{a}-{b}" for a, b in runs)

def build(outpath):
    days = list(class_days())
    n = len(days)
    seq = term_rows()                  # the asserts on the row counts live in shared/calendar_rows.py
    exam_days = dict(EXAMS)
    TERM.check_pcci(PCCI, days, exam_days, "PCCI on an exam day")

    # ---- HW guards (the lens-grid rule: mechanical, hard-fail)
    hw_due = {}
    seen = set()
    for hw, due, through, chapters, covers, problems in HWS:
        assert hw not in seen, f"duplicate HW{hw:02d}"
        seen.add(hw)
        assert due > through, (
            f"HW{hw:02d} due {due} but draws on class {through}")
        assert through in days, f"HW{hw:02d} covers_through is not a class day"
        assert due not in NO_CLASS or hw in HW_DUE_ON_LOST_DAY, f"HW{hw:02d} due on a no-class day"
        assert due not in exam_days or hw in HW_ON_EXAM_DAY, (
            f"HW{hw:02d} due on an exam day; if that is deliberate, add it "
            f"to HW_ON_EXAM_DAY")
        assert due.weekday() < 5, f"HW{hw:02d} due on a weekend"
        for ed, (label, ex_ch) in exam_days.items():
            if chapters & ex_ch:
                assert due < ed, (
                    f"HW{hw:02d} (Ch {sorted(chapters)}) due {due}, after "
                    f"{label} on {ed}")
        hw_due[hw] = due
    # Grace dates extend a set; they never replace its deadline, so the
    # guards above still run against `due`.
    for hw, g in HW_GRACE.items():
        assert hw in hw_due, f"HW_GRACE names HW{hw:02d}, which has no set"
        assert g > hw_due[hw], (
            f"HW{hw:02d} grace {g} is not after its due date {hw_due[hw]}")
        assert g.weekday() < 5, f"HW{hw:02d} grace date on a weekend"
        assert g not in NO_CLASS, f"HW{hw:02d} grace date on a no-class day"
        chaps = next(c for n, _d, _t, c, _cv, _p in HWS if n == hw)
        for ed, (label, ex_ch) in exam_days.items():
            if chaps & ex_ch:
                assert g < ed, (
                    f"HW{hw:02d} grace {g} falls after {label} on {ed}")
    # Michael 2026-09-24, hard rule: two sets are never due on consecutive
    # class days. Students asked for Fridays because they lacked working
    # time, and a full set on each of two class days in a row is a
    # nonstarter -- so this is a guard, not a preference. Grace dates do
    # not count; only the primary deadlines in HWS do.
    for hw, into in HW_MERGED_INTO.items():
        assert hw_due[hw] == hw_due[into], f"HW{hw:02d} is merged into HW{into:02d} but has another due date"
    in_order = sorted(((h, d) for h, d in hw_due.items() if h not in HW_MERGED_INTO), key=lambda kv: kv[1])
    for (a, da), (b, db) in zip(in_order, in_order[1:]):
        between = [x for x in days if da < x <= db]
        assert len(between) > 1, (
            f"HW{a:02d} ({da}) and HW{b:02d} ({db}) are due on consecutive "
            f"class days")
    assert sorted(hw_due) == list(range(1, 14)), "expected HW01..HW13"
    assert all(da < db for (_a, da), (_b, db) in zip(in_order, in_order[1:])), (
        "HW due dates out of order")

    # HW Due labels by date (TERM.due_on, append semantics). A graced set is
    # simply listed on both dates; the column is narrow and Moodle carries
    # which one is the deadline (Due vs Cut-off).
    hw_labels = []
    for hw, due, _through, chapters, _covers, _problems in HWS:
        if hw in HW_MERGED_INTO:
            continue                    # no work of its own: its partner's label names both
        both = "".join(f"+{m:02d}" for m, into in sorted(HW_MERGED_INTO.items()) if into == hw)
        label = f"HW{hw:02d}{both} ({ch_label(chapters)})"
        for d in [due] + ([HW_GRACE[hw]] if hw in HW_GRACE else []):
            hw_labels.append((d, label))
    due_on = TERM.due_on(hw_labels, EXTRA_DUE.items())

    headers = ["Week", "Class", "Date", "Topics", "Reading Due",
               "Prerequisites", "PCCI", "HW Due", "Exams"]
    # One row per class meeting, with break markers and the final-exam row.
    # A due or grace date on a non-class day gets its own row. None today
    # (HW13 was in reading period until 2026-09-24, hence the label; relabel
    # it if a date ever lands on a Tue/Thu instead).
    rows = TERM.schedule_rows(
        days, seq, NO_CLASS, PCCI, due_on, ncols=len(headers),
        extra=lambda r: (r["extra"][0] if r["extra"] else "",),   # the prerequisites
        off_day_topic="No class meeting",    # HW13, Tue Dec 15, the last day of Smith classes (2026-11-30)
        final=("Final exam period Dec 19-22 (self-scheduled)",
               "Final (Ch 12 required + optional grade-replacement)"))

    # Schedule sheet: two chunks split at fall break (TERM.write_schedule).
    wb = TERM.write_schedule(rows, headers, [7, 7, 10, 34, 12, 40, 18, 10, 16], LAPTOP_DAYS, flex_days=set(FLEX))

    # ------------------------------------------------ HW problem lists
    note = ("All problems from Taylor, Classical Mechanics (2005). Due "
            "FRIDAYS at 10:00 PM on Moodle from HW02 on (decided with the "
            "class 2026-09-19) unless the Due column says otherwise -- the "
            "exceptions sit right before an exam or a break. Custom "
            "problems are written out in full on the Moodle assignment "
            "page.")
    TERM.write_list_sheet(
        wb, "HW Problem Lists", note, 45,
        ["HW", "Due", "Covers", "Chapters", "Problems"],
        [[f"HW{hw:02d}", due.strftime("%a %b %-d"), covers,
          ", ".join(str(c) for c in sorted(chapters)), problems]
         for hw, due, through, chapters, covers, problems in HWS],
        [8, 11, 40, 10, 60])

    # -------------------------------------------------- grade categories
    # Revised 2026-09-04 (Michael): each exam is three problems, one per
    # chapter, and the final's required problem is one more of the same
    # kind -- so every exam-type problem is worth exactly 60 points
    # (3 x 60 = 180 per exam), and the remainder is split as participation
    # 112 + homework 288. Course total must be exactly 1000
    # (TERM.write_grade_categories asserts it).
    # FLAG (2026-10-05, copied from 210's generator): 39 is the number of
    # meetings SCHEDULED; 38 were held after Mountain Day. The syllabus
    # promises 39 - 4 = 35 days x 3.2 points (build_317.py validate() has
    # its own copy); whether that becomes 38 - 3 or stays as written is
    # Michael's call. Left as written until he decides.
    cats = [
        ("Attendance/participation (PCCIs)", 39, 4, 3.2),
        ("Weekly Homework", 13, 1, 24),
        ("Exams", 3, 0, 180),
        ("Final exam (Ch 12 problem)", 1, 0, 60),
    ]
    total = TERM.write_grade_categories(wb, cats, [34, 9, 7, 12, 13])

    write_chapter_problems(wb, Path(outpath).with_name("ChapterProblemLists.md"))

    wb.save(outpath)
    print(f"wrote {outpath}: {len(rows)} schedule rows, {n} class meetings, "
          f"{len(HWS)} HWs, grade total {total:g}")

if __name__ == "__main__":
    build(sys.argv[1])
