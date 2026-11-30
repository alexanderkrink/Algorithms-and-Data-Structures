# In this file we read, clean and check the student data, and then we convert the results obtained into CSV files.

# data_io.py: reading, checking and writing CSV data for our project, CampusMix
import csv
from models import Student, ALL_SLOTS
REQUIRED_COLUMNS = ["student_id", "degree", "home_group", "busy_slots", "courses"]
HISTORY_COLUMNS = ["student_a", "student_b", "times_together"]

# we use bytes_to_text function to convert the file from bytes into text so that python can process the info
def bytes_to_text(file_bytes):
    # we also use utf-8-sig to avoid problems with excel files
    return file_bytes.decode("utf-8-sig")

# we clean the information of the CSV using the function clean
def clean(value):
    # there can be missing values ("None") so we replace it with an empty string and remove the spaces around the value
    if value is None:
        return ""
    return value.strip()

# we separate the cells with multiple values in it into individual values using "|"
def split_list(cell):
    # "MON-09|TUE-11" -> ["MON-09", "TUE-11"]
    result = []
    # we create a list of these values without empty elements and spaces that are not necessary
    for part in clean(cell).split("|"):
        part = part.strip()
        if part != "":
            result.append(part)
    return result

# we read the information from the CSV file using the function read_csv_text
def read_csv_text(text):
    # first, we check if the file is empty
    lines = text.splitlines()
    if len(lines) == 0:
        return [], []
    # then, we check how values are separated (",", ";", etc)
    delimiter = ","
    if lines[0].count(";") > lines[0].count(","):
        delimiter = ";"
    reader = csv.DictReader(lines, delimiter=delimiter)
    rows = []
    # finally, we return the student information and name of the columns as separated lists
    for row in reader:
        rows.append(row)
    columns = []
    for name in reader.fieldnames:
        columns.append(clean(name))
    return rows, columns

# we validate the information provided by checking the columns, missing values, repeated information, and time slots, using the function validate_cohort
def validate_cohort(rows, columns):
    errors = []
    for column in REQUIRED_COLUMNS:
        if column not in columns:
            errors.append(f"Missing column '{column}'. Required columns: {', '.join(REQUIRED_COLUMNS)}")
    if len(errors) > 0:
        return errors
    if len(rows) == 0:
        errors.append("The file has a header but no students.")
        return errors
    # we use a set to keep track of students ids and detect if there are any duplicates
    seen_ids = set()
    line = 1 # line 1 is the header
    for row in rows:
        line += 1
        student_id = clean(row.get("student_id"))
        if student_id == "":
            errors.append(f"Line {line}: student_id is empty.")
        elif student_id in seen_ids:
            errors.append(f"Line {line}: student_id {student_id} appears more than once.")
        seen_ids.add(student_id)
        # we check that all the academic information is present and that there is no missing information
        for column in ["degree", "home_group", "courses"]:
            if clean(row.get(column)) == "":
                errors.append(f"Line {line}: {column} is empty.")
        # and we finally check that each unavailable time slot exists in our timetable
        for slot in split_list(row.get("busy_slots")):
            if slot not in ALL_SLOTS:
                errors.append(f"Line {line}: unknown time slot '{slot}' (use e.g. MON-09).")
    return errors

# after the information is validated we convert the data into objects that our algorithm can use
def rows_to_students(rows):
    students = {}
    for row in rows:
        courses = []
        # we remove duplicated courses and store each student in a dictionary using their ids.
        for code in split_list(row.get("courses")):
            if code not in courses: courses.append(code)
        student = Student(
            clean(row.get("student_id")),
            clean(row.get("degree")),
            clean(row.get("home_group")),
            set(split_list(row.get("busy_slots"))),
            courses,
        )
        students[student.student_id] = student
    return students

# we use parse_history function to avoid repeating classmates. The function reads the previous pair history: students who have already been together and number of times they have been together
def parse_history(text):
    rows, columns = read_csv_text(text)
    errors = []
    pairs = []
    for column in HISTORY_COLUMNS:
        if column not in columns:
            errors.append(f"Pair history file is missing column '{column}'.")
    if len(errors) > 0:
        return pairs, errors
    line = 1
    for row in rows:
        line += 1
        student_a = clean(row.get("student_a"))
        student_b = clean(row.get("student_b"))
        count = clean(row.get("times_together"))
        if student_a == "" or student_b == "" or not count.isdigit():
            errors.append(f"Pair history line {line} is not valid.")
        else:
            pairs.append((student_a, student_b, int(count)))
    return pairs, errors

# we go through each course and section to collect the students information
def assignments_to_csv(courses):
    lines = ["course,section,time_slot,student_id,degree,home_group,note"]
    for course in courses:
        for section in course.sections:
            for student in section.members:
                values = [course.code, str(section.number), section.time_slot, student.student_id, student.degree, student.home_group, ""]
                lines.append(",".join(values))
        # we also include students who could not be assigned and the reasojn
        for student, reason in course.unplaced:
            values = [course.code, "-", "-", student.student_id,
                      student.degree, student.home_group, reason]
            lines.append(",".join(values))
    # finally we combine all the rows into a downloadable CSV
    return "\n".join(lines)

def history_to_csv(history):
    lines = [",".join(HISTORY_COLUMNS)]
    # we go through each student's history to identify their previous classmates
    for student_a in history:
        for student_b in history[student_a]:
            # then we compare students ids to avoid including two times the same pair
            if student_a < student_b: # write every pair only once
                lines.append(f"{student_a},{student_b},{history[student_a][student_b]}")
    # finally we export the history so it can be reused in the future
    return "\n".join(lines)
