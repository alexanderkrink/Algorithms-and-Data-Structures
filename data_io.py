# In this file we read, clean and check the student data, and then we convert the results obtained into CSV files.

import csv
from pydoc import text
from models import Student, ALL_SLOTS
import io
REQUIRED_COLUMNS = ["student_id", "degree", "home_group", "busy_slots", "courses"]
HISTORY_COLUMNS = ["student_a", "student_b", "times_together"]

# we use bytes_to_text function to convert the file from bytes into text so that python can process the info
def bytes_to_text(file_bytes):
	# we also use utf-8-sig to avoid problems with excel files
	# if the file is not UTF-8 text , decode() raises a UnicodeDecodeError. We catch it and return None, 
	# so the app can show a clear message instead of crashing.
	# reference: https://docs.python.org/3/tutorial/errors.html#handling-exceptions
	try:
		return file_bytes.decode("utf-8-sig")
	except UnicodeDecodeError:
		return None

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
			errors.append(f"Line {line}: student_id {student_id} appears more than once. Every Student needs a unique ID.")
		seen_ids.add(student_id)
		# we check that all the academic information is present and that there is no missing information
		for column in ["degree", "home_group", "courses"]:
			if clean(row.get(column)) == "":
				errors.append(f"Line {line}: {column} is empty.")
		# and we finally check that each unavailable time slot exists in our timetable
		for slot in split_list(row.get("busy_slots")):
			if slot not in ALL_SLOTS:
				errors.append(f"Line {line}: unknown time slot '{slot}'. Write time slots as DAY-HOUR"
							  f"(days MON to FRI, hours 09, 11, 13, 15, 17), seperated by |.")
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

# we use parse_history function to avoid repeating classmates. The function reads the previous pair history: students
#who have already been together and number of times they have been together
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
		# a valid line has two different students and a whole number of at least 1
		if student_a == "" or student_b == "" or student_a == student_b or not count.isdigit() or int(count) == 0:
			errors.append(f"Pair history line {line} is not valid. It needs two different student IDs and "
						  f"times_together of 1 or more.")
		else:
			pairs.append((student_a, student_b, int(count)))
	return pairs, errors

# we check if the pair history mentions students that are not in the cohort (for example a file from another cohort)
def unknown_history_ids(pairs, students):
	unknown= set() #a set, so every unknown ID is only counted once
	for student_a, student_b, count in pairs:
		if student_a not in students: 
			unknown.add(student_a)
		if student_b not in students:
			unknown.add(student_b)
	return sorted(unknown)

# we go through each course and section to collect the students information
# we go through each course and section to collect the students information
def assignments_to_csv(courses):
# we use csv.writer instead of joining the values with commas: if a value contains a comma,
# csv.writer puts it in quotes, so the file stays correct.
# io.StringIO is a text "file" in memory, so we can return the CSV as a string for the download button.
	buffer = io.StringIO()
	writer = csv.writer(buffer, lineterminator="\n")
	writer.writerow(["course", "section", "time_slot", "student_id", "degree", "home_group", "note"])
	for course in courses:
		for section in course.sections:
			for student in section.members:
				writer.writerow([course.code, section.number, section.time_slot, student.student_id,
								 student.degree, student.home_group, ""])
		#we also include students who could not be assigned and the reason
		for student, reason in course.unplaced:
			writer.writerow([course.code, "-", "-", student.student_id, student.degree, student.home_group, reason])
	#finally we return all the rows as downloadable CSV 
	return buffer.getvalue()

def history_to_csv(history):
	buffer = io.StringIO()
	writer = csv.writer(buffer, lineterminator="\n")
	writer.writerow(HISTORY_COLUMNS)
	# we go through each student's history to identify their previous classmates
	for student_a in history:
		for student_b in history[student_a]:
		# then we compare students ids to avoid including two times the same pair
			if student_a < student_b: # write every pair only once
				writer.writerow([student_a, student_b, history[student_a][student_b]])
	# finally we export the history so it can be reused in the future
	return buffer.getvalue()