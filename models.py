# the model.py creataes the data model of CampusMix, containing the classes Student, Section and SharedCourse

# The weekly time grid: 5 days x 5 possible start hours of each course= 25 possible time slots
DAYS = ["MON", "TUE", "WED", "THU", "FRI"]
HOURS = ["09", "11", "13", "15", "17"]
ALL_SLOTS = [day + "-" + hour for day in DAYS for hour in HOURS]


class Student: # this is the blueprint for ONE stydent in the CampusMix
    def __init__(self, student_id, degree, home_group, busy_slots, courses):
        self.student_id = student_id      # has the student ID "123456"
        self.degree = degree              # the career he/she is studying "BBA"
        self.home_group = home_group      # save their original fixed group, ej. "BBA-1"
        self.busy_slots = busy_slots      # slots where students cannot attend because he or she is bussy
        self.courses = courses            # list of course the student takes, ej. ["ACC", "MICRO"]
        self.assigned_slots = {}          # create an empty dictionary where course code -> assigned time slot.

  # this returns true if the student is available on that specific time slot, if not, it returns false
    def is_free(self, slot):
        if slot in self.busy_slots:        #checks if the slot is ocupied or not
            return False                   #if prints false, stop cheking they already have something
        for assigned_slot in self.assigned_slots.values(): #check times CampusMix has already assigned.
            if assigned_slot == slot: #if two assign courses collide, print false
                return False 
        return True #if no collision happens, it means they have space that day at that time

  #this gives a short description when we print a student object.
    def __repr__(self):
        return f"Student({self.student_id}, {self.degree}, {self.home_group})"

# the blueprint for one class group at a specific time.
class Section:
    def __init__(self, course_code, number, time_slot, max_size):
        self.course_code = course_code    # store the course, ej. "MICRO"
        self.number = number              # Store the section's number, ej. 1, 2, 3...
        self.time_slot = time_slot        # the section's scheduled time, ej. "MON-09"
        self.max_size = max_size          # how many students it can have
        self.members = []                 # start with an empty list of assigned student objects.

    def is_full(self): #this tells teh algorithm if the section is at its maximum capacity
        return len(self.members) >= self.max_size

    def add_student(self, student): #adds the student to a specific section
        self.members.append(student)
        student.assigned_slots[self.course_code] = self.time_slot

    def remove_student(self, student): #deletes a student from a section, for exa,pel, if it wants to swap to sudents you can do it with this command
        self.members.remove(student)
        del student.assigned_slots[self.course_code]

    def degrees(self):
        found = set() #create an empty set so eahc degree only appear once
        for student in self.members:
            found.add(student.degree) #Look at each student who belongs to this section and add those degrees to the set, with no dups.
        return found #return all of the degrees in this specific section

  #show a description of the section, time and amount of students 
    def __repr__(self): 
        return f"Section({self.course_code}-{self.number}, {self.time_slot}, {len(self.members)} students)"

# the blueprint for a course taken by students from different degrees.
class SharedCourse:
    def __init__(self, code):
        self.code = code                  # save the course code, ej, "MICRO"
        self.students = []                # a list of all student objects taking this course
        self.degrees = set()              # a set of all degrees taking this course
        self.sections = []                # a list of section objects created by the algorithm
        self.unplaced = []                # list of (Student, reason) tuples for students that werent assigned

  # provides a summary of SharedCourse when printed
    def __repr__(self):
        return f"SharedCourse({self.code}, {len(self.students)} students, degrees {sorted(self.degrees)})"
