# We'll use random to mix students randomly
from operator import index
import random

from collections import deque

from streamlit import code
# We import deque, which let's us use a queue for BFS
# With this libary we can use the functions of a queue:
# to add elements at the end we use "append" and to remove the first one we use "popleft"

from algorithm import times_together, add_group_to_history
# We reuse these functions from algorithm.py
from models import DAYS, HOURS # for the new student timetable 

# 1. Computing the percentage of students who have already been together in class:

def new_pair_percent(members, history):
	total_pairs = 0
	new_pairs = 0
	# we set both counters to 0, to use them then in the loop

	# we use i and j as the indexes through which we will iterate inside the members list
	for i in range(len(members)):
		# this loop will iterate from the first member
		for j in range(i + 1, len(members)):
			# this loop will iterate from the second member, so that both loops never iterate through the same member, so pairs don't contain the same student twice.
			total_pairs += 1 # each iteration will produce a new pair
			if times_together(history, members[i].student_id, members[j].student_id) == 0:
				new_pairs += 1 # each pair that has not previously been together will produce a new pair

	if total_pairs == 0:
		return 0.0 # This is a safety condition so that the result is never divided by 0 (impossible).
	else:
		return round(100 * new_pairs / total_pairs, 1)
		# This will return the percentage (with one decimal) of new pairs over total pairs of members
		# This measure will be taken into consideration to evaluate the efficiency and effectiveness of the CampusMix

# 2. The number of students by degree

def degree_mix(members):
	counts = {} # degree -> number of students
	for student in members:
		counts[student.degree] = counts.get(student.degree, 0) + 1 # counts with a dictionary ; starts at 0 if the degree hasn't been seen yet
	parts = []
	for degree in sorted(counts): # sorts the keys alphabetically. 
		parts.append(f"{degree} {counts[degree]}")
	return ", ".join(parts)

# 3. Showing some measures for each section 

def section_table(course, history):
	rows = []
	for section in course.sections:
		ids = []
		for student in section.members:
			ids.append(student.student_id)
		rows.append({
			"Section": section.number,
			"Time slot": section.time_slot,
			"Students": len(section.members),
			"Degrees": len(section.degrees()),
			"Degree mix": degree_mix(section.members),
			"% new classmates": new_pair_percent(section.members, history),
			"Student IDs": ", ".join(ids),
		})
	return rows
# It returns a list of dictionaries, one per each row of the table.

# 4. Unplaced table

def unplaced_table(courses):
	rows = []
	for course in courses:
		for student, reason in course.unplaced:
			rows.append({"Course": course.code, "Student ID": student.student_id,
									 "Degree": student.degree, "Reason": reason})
	return rows
# This collects the (student, reason) tuples of all courses into table rows.

# 5. Graph after

def graph_after(history, groups):
	# copy the history and add the new groups to the copy
	graph = {}
	for student_id in history: # a dictionary of dictionaries
		graph[student_id] = history[student_id].copy()
	for members in groups:
		add_group_to_history(graph, members) # every new group is added to the copy
	return graph

# 6. Running BFS on the whole dataset

def count_islands(graph, student_ids):
	visited = set() # a set, not a list, so that running time = O(1) instead of O(n)
	islands = 0 # an "island" is a group of students connected to each other but to nobody outside
	for start in student_ids:
		if start not in visited: # For each student not yet visited, start a new BFS and count +1 island. 
			islands += 1
			queue = deque() # creates an empty deque 
			queue.append(start)
			visited.add(start)
			# The BFS visits everyone reachable from that student
			while len(queue) != 0: # loops until the queue is empty.
				current = queue.popleft() # takes the first student (FIFO).
				for neighbour in graph.get(current, {}).keys(): # gives the neighbours, meaning everyone this student has been grouped with
					if neighbour not in visited: # For every neighbour not yet visited it marks it and appends it
						visited.add(neighbour)
						queue.append(neighbour)
	return islands
# This algorithm has a running time of O(V+E)
# Before CampusMix the number of islands equals the number of classes/degrees
# After CampusMix the number of islands should be equal to 1

# We want to obtain the average number of different people each student has been grouped with
def average_contacts(graph, student_ids):
	total = 0
	for student_id in student_ids:
		total += len(graph.get(student_id, {})) # len(inner dictionary) is the number of neighbours.
	return round(total / len(student_ids), 1)

# 6. Running BFS by levels:
# level 1 = people met directly, level 2 = people met through one introduction

def reach(graph, start):
	level = {start: 0} #maps each student to their distance from the start student, and also works as "visited".
	queue = deque()
	queue.append(start)
	while len(queue) != 0:
		current = queue.popleft()
		if level[current] < 2: # means only students at levels 0 and 1 are expanded, so the search stops after two steps.
			for neighbour in graph.get(current, {}).keys():
				if neighbour not in level:
					level[neighbour] = level[current] + 1
					queue.append(neighbour)
	direct = 0 # 1st-degree connection
	second = 0 # 2nd-degree connection
	for student_id in level:
		if level[student_id] == 1:
			direct += 1
		elif level[student_id] == 2:
			second += 1
	return direct, second # returns both numbers as a tuple

# 7: Coparison: CampusMix vs fixed groups vs random mixing:

# 7.1 fixed groups: 
def fixed_groups(courses):
	groups = []
	for course in courses:
		by_home_group = {} # groups each course's students by home_group
		for student in course.students:
			if student.home_group not in by_home_group:
				by_home_group[student.home_group] = []
			by_home_group[student.home_group].append(student)
		for members in by_home_group.values():
			groups.append(members)
	return groups
	# every home group takes the shared course together (today's situation at IE)

# 7.2 random groups: 
def random_groups(courses, max_size):
	groups = []
	for course in courses:
		members = course.students.copy() # copies the list, so the real course list is not reordered 
		random.shuffle(members) # mixes the order
		for start in range(0, len(members), max_size):
			groups.append(members[start:start + max_size]) # cuts out one piece
	return groups
	# random mixing ignores timetables, so it is easier than what CampusMix has to do

# 7.3 CampusMix groups: 
def campusmix_groups(courses):
	groups = []
	for course in courses:
		for section in course.sections:
			groups.append(section.members)
	return groups
	# this only collects the member lists of all CampusMix sections
	# Now all three strategies can be measured by the same function.

# Now we want to compare all three strategies:
def strategy_summary(name, groups, history, student_ids):
	percent_total = 0
	degree_total = 0
	for members in groups:
		percent_total += new_pair_percent(members, history)
		degrees = set()
		for student in members:
			degrees.add(student.degree)
		degree_total += len(degrees)
	graph = graph_after(history, groups) # builds the "after" graph
	return {
		"Strategy": name,
		"Avg % new classmates": round(percent_total / len(groups), 1), # averages % of new classmates over all groups
		"Avg degrees per class": round(degree_total / len(groups), 1), # averages number of degrees over all groups
		"Islands after semester": count_islands(graph, student_ids), # counts islands 
		"Avg contacts per student": average_contacts(graph, student_ids), # counts contacts
	}
	# returns one table row as a dictionary.

def compare_strategies(courses, history, student_ids, max_size):
	return [
		strategy_summary("Fixed home groups (today)", fixed_groups(courses), history, student_ids),
		strategy_summary("Random mixing", random_groups(courses, max_size), history, student_ids),
		strategy_summary("CampusMix", campusmix_groups(courses), history, student_ids),
	]



#Student search -we build a dictionary student ID which is a list of table rows,
# so finding a student in the app is a single dictionary lookup (O(1)) instead of searching every section.
def student_index(courses, history):
	index = {} # student_id -> list of rows, one row per shared course
	for course in courses:
		for section in course.sections:
			mix = degree_mix(section.members) # the same for every member of the section, so we compute it once
			for student in section.members:
				new = 0 # classmates this student has never been grouped with before
				for other in section.members:
					if other is not student and times_together(history, student.student_id, other.student_id) == 0:
						new += 1
				if student.student_id not in index:
					index[student.student_id] = []
				index[student.student_id].append({
					"Course": course.code,
					"Section": str(section.number), # text, so this column has one type also for unplaced rows ("-")
					"Time slot": section.time_slot,
					"Degree mix": mix,
					"New classmates": f"{new} of {len(section.members) - 1}",
					"Note": "",
				})
		# students who could not be placed also get a row, with the reason
		for student, reason in course.unplaced:
			if student.student_id not in index:
				index[student.student_id] = []
			index[student.student_id].append({"Course": course.code, "Section": "-", "Time slot": "-",
											"Degree mix": "-", "New classmates": "-", "Note": reason})
	return index


#Weekly timetable of one student whcih is a 5 x 5 grid, one row per start hour and one column per day.
#busy means a slot from the student's busy_slotsfrom before, when there is a course code then its from campus mix 
def weekly_timetable(student):
	rows = []
	for hour in HOURS:
		row = {"Time": hour + ":00"}
		for day in DAYS:
			slot = day + "-" + hour
			text = ""
			if slot in student.busy_slots:
				text = "busy"
			for code in student.assigned_slots: # course code -> assigned time slot
				if student.assigned_slots[code] == slot:
					text = code
			row[day] = text
		rows.append(row)
	return rows