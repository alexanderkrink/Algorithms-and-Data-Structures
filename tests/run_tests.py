#automatic tests for CampusMix with normal, boundary and invalid inputs.
#can be run from the main project folder (the folder with app.py) with:
#     python -m tests.run_tests
# Every test prints PASS or FAIL with the expected and the actual result.
# The same lines are saved in tests/test_results.txt as test evidence.

# AI Disclaimer: This test suite is generated with the assistance of AI as we did not cover testing in class we are not 
# able to create Python tests manually. Still we verified the functionality and correctness of the tests.

from models import ALL_SLOTS
from data_io import bytes_to_text, read_csv_text, validate_cohort, rows_to_students
from data_io import parse_history, unknown_history_ids, assignments_to_csv, history_to_csv
from algorithm import add_pair, build_history, find_shared_courses, improve_with_swaps, run_campusmix
from evaluate import campusmix_groups, compare_strategies, count_islands, graph_after
from evaluate import new_pair_percent, student_index, weekly_timetable

HEADER = "student_id,degree,home_group,busy_slots,courses"


class TestRun:
    # collects the result of every test, so we can print a summary and save everything in a file
    def __init__(self):
        self.lines = []
        self.passed = 0
        self.failed = 0

    def check(self, kind, name, expected, actual):
        if expected == actual:
            self.passed += 1
            status = "PASS"
        else:
            self.failed += 1
            status = "FAIL"
        line = f"{status} | {kind} | {name} | expected: {expected} | actual: {actual}"
        self.lines.append(line)
        print(line)

    def note(self, text):
        # an extra line of information (not a test), e.g. the numbers of the semester 2 comparison
        self.lines.append("      " + text)
        print("      " + text)

    def save(self, path):
        summary = f"{self.passed} passed, {self.failed} failed, {self.passed + self.failed} tests in total"
        print(summary)
        # reference for writing a text file: https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files
        with open(path, "w", encoding="utf-8") as file:
            file.write("\n".join(self.lines) + "\n" + summary + "\n")


# ---------- helpers ----------

def small_cohort(lines):
    # builds a small cohort from CSV lines written inside the test (the header is added automatically)
    return read_csv_text("\n".join([HEADER] + lines))

def run_small(lines, max_size, swap_rounds):
    rows, columns = small_cohort(lines)
    students = rows_to_students(rows)
    history = build_history(students, [])
    courses = run_campusmix(students, history, max_size, swap_rounds)
    return students, history, courses

def free_students(count, course_code):
    # count students without busy slots, every one in a different home group, half BBA and half LAW
    lines = []
    for i in range(count):
        if i % 2 == 0:
            degree = "BBA"
        else:
            degree = "LAW"
        lines.append(f"S{1000 + i},{degree},G{i},,{course_code}")
    return lines

def placed_count(courses):
    total = 0
    for course in courses:
        for section in course.sections:
            total += len(section.members)
    return total

def course_codes(courses):
    codes = []
    for course in courses:
        codes.append(course.code)
    return codes


# ---------- normal cases: the real sample cohort ----------

def test_sample_cohort(t):
    text = bytes_to_text(open("data/cohort_sample.csv", "rb").read())
    rows, columns = read_csv_text(text)
    t.check("normal", "cohort_sample.csv has no validation errors", [], validate_cohort(rows, columns))
    students = rows_to_students(rows)
    t.check("normal", "300 students are read", 300, len(students))
    history = build_history(students, [])
    student_ids = list(students.keys())
    courses = run_campusmix(students, history, 25, 5000)
    t.check("normal", "the 5 shared courses are found, largest first",
            ["MICRO", "MATH", "ACC", "STAT", "WRIT"], course_codes(courses))

    too_big = 0
    at_busy_slot = 0
    slots_of = {} # student ID -> time slots of all their CampusMix sections
    for course in courses:
        for section in course.sections:
            if len(section.members) > 25:
                too_big += 1
            for student in section.members:
                if section.time_slot in student.busy_slots:
                    at_busy_slot += 1
                if student.student_id not in slots_of:
                    slots_of[student.student_id] = []
                slots_of[student.student_id].append(section.time_slot)
    t.check("normal", "no section has more than 25 students", 0, too_big)
    t.check("normal", "no student is placed at one of their busy slots", 0, at_busy_slot)
    clashes = 0
    for student_id in slots_of:
        if len(slots_of[student_id]) != len(set(slots_of[student_id])):
            clashes += 1
    t.check("normal", "no student has two CampusMix classes at the same time", 0, clashes)

    wrong = 0 # students that are not exactly once placed or unplaced in a course
    for course in courses:
        seen = {}
        for section in course.sections:
            for student in section.members:
                seen[student.student_id] = seen.get(student.student_id, 0) + 1
        for student, reason in course.unplaced:
            if reason != "":
                seen[student.student_id] = seen.get(student.student_id, 0) + 1
        for student in course.students:
            if seen.get(student.student_id, 0) != 1:
                wrong += 1
    t.check("normal", "every student of a shared course is placed once or unplaced with a reason", 0, wrong)

    t.check("normal", "semester 1: seats filled", 877, placed_count(courses))
    unplaced = 0
    for course in courses:
        unplaced += len(course.unplaced)
    t.check("normal", "semester 1: seats not placed", 0, unplaced)
    new_history = graph_after(history, campusmix_groups(courses))
    t.check("normal", "friend islands before CampusMix (one per home group)", 10, count_islands(history, student_ids))
    t.check("normal", "friend islands after CampusMix", 1, count_islands(new_history, student_ids))
    comparison = compare_strategies(courses, history, student_ids, 25)
    t.check("normal", "semester 1: CampusMix avg % new classmates", 85.5, comparison[2]["Avg % new classmates"])

    # student search and weekly timetable (UX changes)
    index = student_index(courses, history)
    rows_s0045 = index.get("S0045", [])
    found = []
    for row in rows_s0045:
        found.append(row["Course"])
    t.check("normal", "student search: S0045 has a row for each of their 3 shared courses", ["MICRO", "STAT", "WRIT"], found)
    grid = weekly_timetable(students["S0045"])
    busy_cells = 0
    course_cells = 0
    for row in grid:
        for day in ["MON", "TUE", "WED", "THU", "FRI"]:
            if row[day] == "busy":
                busy_cells += 1
            elif row[day] != "":
                course_cells += 1
    t.check("normal", "weekly timetable of S0045: 5 rows, 6 busy cells, 3 class cells",
            (5, 6, 3), (len(grid), busy_cells, course_cells))

    # semester 2: the downloaded pair history is uploaded again
    pairs, errors = parse_history(history_to_csv(new_history))
    t.check("normal", "semester 2: the downloaded pair history is read without errors", [], errors)
    students_2 = rows_to_students(rows)
    history_2 = build_history(students_2, pairs)
    courses_2 = run_campusmix(students_2, history_2, 25, 5000)
    comparison_2 = compare_strategies(courses_2, history_2, list(students_2.keys()), 25)
    t.check("normal", "semester 2: CampusMix gives more new classmates than random mixing", True,
            comparison_2[2]["Avg % new classmates"] > comparison_2[1]["Avg % new classmates"])
    t.note(f"(semester 2 avg % new classmates: CampusMix {comparison_2[2]['Avg % new classmates']}, "
           f"random {comparison_2[1]['Avg % new classmates']}, fixed home groups {comparison_2[0]['Avg % new classmates']})")


# ---------- boundary cases ----------

def test_boundaries(t):
    students, history, courses = run_small(free_students(4, "X"), 4, 100)
    t.check("boundary", "max size equal to the course size gives 1 full section",
            (1, 4), (len(courses[0].sections), len(courses[0].sections[0].members)))

    students, history, courses = run_small(free_students(5, "X"), 4, 100)
    t.check("boundary", "one student more than max size gives 2 sections", 2, len(courses[0].sections))

    only_free = []
    for slot in ALL_SLOTS:
        if slot != "TUE-13":
            only_free.append(slot)
    busy_all_but_one = "|".join(only_free)
    students, history, courses = run_small([f"S1,BBA,BBA-1,{busy_all_but_one},X", "S2,LAW,LAW-1,,X", "S3,LAW,LAW-1,,X"], 25, 100)
    t.check("boundary", "student free in only one slot: the section is put at that slot (TUE-13)",
            ("TUE-13", 3), (courses[0].sections[0].time_slot, len(courses[0].sections[0].members)))

    students, history, courses = run_small([f"S1,BBA,BBA-1,{busy_all_but_one},X",
                                            "S2,LAW,LAW-1,TUE-13,X", "S3,LAW,LAW-1,TUE-13,X"], 25, 100)
    t.check("boundary", "student free in only one slot without a section there is unplaced with a reason",
            [("S1", "Busy at every section time slot")],
            [(courses[0].unplaced[0][0].student_id, courses[0].unplaced[0][1])])

    rows, columns = small_cohort(["S1,BBA,BBA-1,,ONE|TWO", "S2,BBA,BBA-2,,ONE|TWO", "S3,LAW,LAW-1,,TWO"])
    t.check("boundary", "a course of exactly 2 degrees is shared, a course of 1 degree is not",
            ["TWO"], course_codes(find_shared_courses(rows_to_students(rows))))

    students, history, courses = run_small(free_students(60, "BIG"), 2, 0)
    reasons = set()
    for student, reason in courses[0].unplaced:
        reasons.add(reason)
    t.check("boundary", "max size 2 for 60 students needs 30 sections: only 25 are made, 10 seats unplaced",
            (25, 50, 10, {"All sections that fit the timetable are full"}),
            (len(courses[0].sections), placed_count(courses), len(courses[0].unplaced), reasons))

    students, history, courses = run_small(free_students(10, "X"), 5, 0)
    t.check("boundary", "swap rounds = 0: no swap is made and every student is placed",
            (0, 10), (improve_with_swaps(courses[0], history, 0), placed_count(courses)))

    t.check("boundary", "a group of one student has 0.0 % new classmates (no division by zero)",
            0.0, new_pair_percent(courses[0].sections[0].members[:1], history))

    history = {}
    add_pair(history, "S1", "S2", 2)
    add_pair(history, "S1", "S3", 1)
    pairs, errors = parse_history(history_to_csv(history))
    t.check("boundary", "pair history round trip (history_to_csv -> parse_history) keeps all pairs",
            ([("S1", "S2", 2), ("S1", "S3", 1)], []), (sorted(pairs), errors))


# ---------- invalid inputs ----------

def test_invalid_inputs(t):
    rows, columns = read_csv_text("student_id,degree,home_group,courses\nS1,BBA,BBA-1,ACC")
    errors = validate_cohort(rows, columns)
    t.check("invalid", "missing column busy_slots is reported", (1, True),
            (len(errors), "Missing column 'busy_slots'" in errors[0]))

    rows, columns = read_csv_text(HEADER)
    t.check("invalid", "header but no students", ["The file has a header but no students."], validate_cohort(rows, columns))

    rows, columns = read_csv_text("")
    t.check("invalid", "empty file reports the missing columns", 5, len(validate_cohort(rows, columns)))

    rows, columns = small_cohort(["S1,BBA,BBA-1,,ACC", "S1,LAW,LAW-1,,ACC"])
    errors = validate_cohort(rows, columns)
    t.check("invalid", "duplicate student ID is reported on line 3", (1, True),
            (len(errors), errors[0].startswith("Line 3: student_id S1 appears more than once")))

    rows, columns = small_cohort(["S1,,BBA-1,,ACC", "S2,LAW,LAW-1,,"])
    t.check("invalid", "empty degree and empty courses are reported",
            ["Line 2: degree is empty.", "Line 3: courses is empty."], validate_cohort(rows, columns))

    rows, columns = small_cohort(["S1,BBA,BBA-1,Monday 9am,ACC"])
    errors = validate_cohort(rows, columns)
    t.check("invalid", "wrong time slot format 'Monday 9am' is reported", (1, True),
            (len(errors), "unknown time slot 'Monday 9am'" in errors[0]))

    rows, columns = read_csv_text("student_id;degree;home_group;busy_slots;courses\nS1;BBA;BBA-1;MON-09|TUE-11;ACC|MICRO")
    students = rows_to_students(rows)
    t.check("invalid", "semicolon-separated file still works",
            ([], {"MON-09", "TUE-11"}, ["ACC", "MICRO"]),
            (validate_cohort(rows, columns), students["S1"].busy_slots, students["S1"].courses))

    rows, columns = read_csv_text(bytes_to_text(open("data/class_of_2028_broken.csv", "rb").read()))
    t.check("invalid", "class_of_2028_broken.csv: duplicate ID and 'Monday 9am' are found", 2, len(validate_cohort(rows, columns)))

    t.check("invalid", "a file that is not UTF-8 (cp1252 text) is not decoded", None, bytes_to_text("Café".encode("cp1252")))
    t.check("invalid", "an Excel file renamed to .csv is not decoded", None,
            bytes_to_text(open("data/cohort_generator.xlsx", "rb").read()))

    pairs, errors = parse_history("student_a,student_b,times_together\nS1,S2,two\nS1,S1,1\nS1,S3,0\nS1,S4,1")
    t.check("invalid", "pair history: text count, same student twice and count 0 are invalid lines",
            (3, [("S1", "S4", 1)]), (len(errors), pairs))

    pairs, errors = parse_history("student_a,student_b\nS1,S2")
    t.check("invalid", "pair history without times_together column", ["Pair history file is missing column 'times_together'."], errors)

    rows, columns = small_cohort(["S1,BBA,BBA-1,,ACC"])
    t.check("invalid", "pair history IDs that are not in the cohort are found", ["S999"],
            unknown_history_ids([("S1", "S999", 1)], rows_to_students(rows)))

    students, history, courses = run_small(['S1,"BBA, Hons",G1,,X', "S2,LAW,G2,,X"], 25, 0)
    rows, columns = read_csv_text(assignments_to_csv(courses))
    degrees = []
    for row in rows:
        degrees.append(row["degree"])
    t.check("invalid", "a value with a comma stays one value in the downloaded CSV",
            ["BBA, Hons", "LAW"], sorted(degrees))


t = TestRun()
test_sample_cohort(t)
test_boundaries(t)
test_invalid_inputs(t)
t.save("tests/test_results.txt")
