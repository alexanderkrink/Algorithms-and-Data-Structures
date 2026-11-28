# the algorithm itself - we need heapq and random 
import heapq # for priority queues 
import random # for random sample and random seed 

# we also need the Classes defined in models.py
from models import Section, SharedCourse, ALL_SLOTS

# first we define the pair history which is a weighted graph stored as a dictionary 
# of dictionaries 

def times_together(history, id_a, id_b):
    return history.get(id_a, {}).get(id_b, 0)

'''
This pair history is a dictionary where the history of students being 
together is saved if they have been in 
the same group twice. The students are the nodes and the count is weight of the edge
between them as we did in the Dijkstra class. 
'''

# next we are going to define the possibility do add_pair to the history
def add_pair(history, id_a, id_b, amount = 1): # amount = 1 is the default here
    if id_a not in history: # if a is not in history create empty dictionary
        history[id_a] = {}
    if id_b not in history: # same for b 
        history[id_b]= {}
    history[id_a][id_b]= history[id_a].get(id_b, 0) + amount # add amount to pair
    history[id_b][id_a] =history[id_b].get(id_a, 0) + amount

# now we use add_pair to add it into the history for each pair of students 
def add_group_to_history(history, members): 
    for i in range(len(members)): # iterate over all members
        for j in range(i+1, len(members)): # iterate over all pairs
            add_pair(history,members[i].student_id,members[j].student_id) # add the pair

# now we define the build history which is the starting history for the students 
def build_history(students, previous_pairs): 
    history= {} # create empty dectionary 
    groups ={}
    for student in students.values(): 
        if student.home_group not in groups: 
            groups[student.home_group] = [] # create empty list for group 
        groups[student.home_group].append(student) # add a student to their new home group 
    for members in groups.values(): 
        add_group_to_history(history, members) # add the groups to the history 
    for id_a, id_b, count in previous_pairs: 
        add_pair(history, id_a, id_b, count) # add the previous pairs to history
    return history # return the finished history

# |--> everyone in the same home group counts as met once and groups = {} basicalls maps 
# a original degree to its list of students 



# now we are going to define the shared course function which check and finds the courses that students from two or more degrees take 
def find_shared_courses(students): 
    courses ={} # create empty course dictionary
    for student in students.values(): #iterate over all students
        for code in student.courses: # iterate over all courses of the respectivestudent
            if code not in courses: #if the course is not in the dictionary then create a new SharedCourse object for it
                courses[code] = SharedCourse(code) 
            courses[code].students.append(student) #add the student to the course's student list
            courses[code].degrees.add(student.degree) #add the student's degree to the course's degree set
    shared = []
    for course in courses.values(): 
        if len(course.degrees) >=2: #only look at courses shared by students from min two different degrees
            shared.append(course) #add course to the shared list if it has students from min two different degrees
    #return the largest course first 
    return sorted(shared, key = lambda course: len(course.students), reverse = True)    


# now we are we are going to define the function  the number of courses and at which time slots 
def choose_time_slots(course, number_of_sections):
    free_count = {} 
    for slot in ALL_SLOTS: #iterate over the slots
        free_count[slot]= 0 # set the free count to 0 for this slot
        for student in course.students:
            if student.is_free(slot): # check if the student is free at this slot
                free_count[slot] +=1 # add 1 to free count 
    ranked = sorted(ALL_SLOTS,key=lambda slot: free_count[slot], reverse=True) #rank the slots by how many students are free 
    chosen = [] #list to store time slots
    for slot in ranked:
        if len(chosen) < number_of_sections and free_count[slot] > 0: #check if we still need more sections and if the slot has free students
            chosen.append(slot) #add the slot to the chosen list
    return chosen


# now we define the function to create the single sections 

def create_sections(course, max_size): 
    number_of_sections = (len(course.students) + max_size - 1) // max_size #round up
    slots = choose_time_slots(course, number_of_sections) #choose time slots for the sections
    course.sections = [] # create sections list
    for i in range(len(slots)):
        course.sections.append(Section(course.code, i + 1, slots[i], max_size)) #create and add the section to the course

# now we define the greedy algorithm to assign students with a priority queue 

def available_sections(student, course):
    options = [] #list to store available sections for student
    for section in course.sections: #iterate over all sections of the course
        if student.is_free(section.time_slot) and not section.is_full(): #check if the student is free and the section is not full
            options.append(section) #add section to the options list
    return options
# these are basically the section that a student can join which are free at that slot under the conditiion 
#that that section is not fulll


# now we are defining the function to return the reason why a student was not placed
def unplaced_reason(student, course):
    for section in course.sections: #iterate over all sections of the course
        if student.is_free(section.time_slot): #check if the student is free at the section's time slot
            return "All sections that fit the timetable are full" 
    return "Busy at every section time slot"


# now we define the section score which includes the counts the people in each section have already met 
# and the count of the people who are in the same degree 

def section_score(student, section, history):
    known = 0
    same_degree = 0
    for member in section.members: # iterate over all members of the section
        if times_together(history, student.student_id, member.student_id) > 0: #check if student has met this member before
            known += 1
        if member.degree == student.degree: #check if both are in the same degree
            same_degree += 1
    return (known, same_degree, len(section.members))


# now we are defining the greedy assignment with a min heap which corresponds to the priority queue 

def greedy_assign(course, history):
    heap = []
    for student in course.students: # iterate over all students in the course
        options = available_sections(student, course) # get available sections for the student
        heapq.heappush(heap, (len(options), student.student_id, student)) #push student into the heap with the number of available options as priority
    while heap:
        number_of_options, student_id, student = heapq.heappop(heap) #pop the student with the least number of available options from the heap
        options = available_sections(student, course) # get available sections for the student 
        if len(options) == 0: # if no available sections, mark student as unplaced
            course.unplaced.append((student, unplaced_reason(student, course))) 
        else:
            best_section = None # initialize the best section as None
            best_score = None # initialize the best score as None
            for section in options:
                score = section_score(student, section, history) # calculate the score for this section
                if best_score is None or score < best_score: # check if this score is better than the current best score
                    best_score = score # update the best score
                    best_section = section # update the best section
            best_section.add_student(student)   # add the student to the best section



# now we are defining the mixing penalty which will measure how "unmixed" a student would be in a group 
# we decided on a penalty of 100 for every person already met because we want to get students to meet new people 
# and a penalty of 1 if students are in the same degree because that is not of the same importance because 
# student dont necessarily have to already met before just because of the same degree 

def mixing_penalty(student, members, history, ignore=None):
    penalty = 0
    for other in members: #iterate over all members in the group
        if other is not student and other is not ignore: # skip the student itself and the ignored member
            if times_together(history, student.student_id, other.student_id) > 0: #check if student has met this member before
                penalty += 100 # add penalty for already met members
            if other.degree == student.degree: # check if both are in the same degree
                penalty += 1 # add penalty for same degree
    return penalty # return total penalty


# last but not least we are defining the function to improve the assignment with swaps 
# the technique is randomly choosing a class and a student and making a small change and then looking if it
# improves the overall assignment by reducing the mixing penalty until the optimum is reached 

def improve_with_swaps(course, history, rounds):
    kept_swaps = 0 #counter for the number of successful swaps
    if len(course.sections) < 2: #if there are less than 2 sections, no swaps 
        return kept_swaps
    for r in range(rounds):
        section_a, section_b = random.sample(course.sections, 2)
        if len(section_a.members) > 0 and len(section_b.members) > 0: #check if both sections have members
            student_a = random.sample(section_a.members, 1)[0] # randomly select a student from section A
            student_b = random.sample(section_b.members, 1)[0] # randomly select a student from section B
            if student_a.is_free(section_b.time_slot) and student_b.is_free(section_a.time_slot): #check if both students are free for the swap
                before = (mixing_penalty(student_a, section_a.members, history) # calculate penalty for student A in section A
                        + mixing_penalty(student_b, section_b.members, history)) # calculate penalty for student B in section B
                after = (mixing_penalty(student_a, section_b.members, history, student_b) # calculate penalty for student A in section B after swap
                        + mixing_penalty(student_b, section_a.members, history, student_a)) # calculate penalty for student B in section A after swap
                if after < before: # if the swap improves the overall assignment
                    section_a.remove_student(student_a) # remove student A from section A
                    section_b.remove_student(student_b) # remove student B from section B
                    section_a.add_student(student_b) # add student B to section A
                    section_b.add_student(student_a) # add student A to section B
                    kept_swaps += 1
    return kept_swaps


#lastly we are going to define the function to run everything defined before for all shared courses 

def run_campusmix(students, history, max_size, swap_rounds, seed=2024):
    random.seed(seed) # same input leads to same result
    courses = find_shared_courses(students) #find all courses shared by the students
    for course in courses:
        create_sections(course, max_size) 
        greedy_assign(course, history)
        improve_with_swaps(course, history, swap_rounds)
    return courses

