# here we are creating the interface with the streamlit library 
# the references to inform about the library and its commands and functions are in the bottom of the file in comments 

# first the imports: 
import time #for speed check
import streamlit as st 

from data_io import bytes_to_text, read_csv_text, validate_cohort, rows_to_students 
from data_io import parse_history, unknown_history_ids,assignments_to_csv, history_to_csv
from algorithm import find_shared_courses, build_history, run_campusmix
from evaluate import section_table, unplaced_table, compare_strategies, campusmix_groups 
from evaluate import graph_after, count_islands, reach, student_index, weekly_timetable

st.set_page_config(page_title="CampusMix", layout="wide") # set the browser tab title
st.title("CampusMix") #big heading
st.caption("Mixed degree sections for shared courses") #subheading



#first we create the sidebar and the settings

st.sidebar.header("1. Upload data") #section for uploading CSV files
cohort_file= st.sidebar.file_uploader("Cohort CSV", type=["csv"]) #upload cohort CSV
history_file =st.sidebar.file_uploader("Pair history from last semester (optional)", type=["csv"],
                                       help="The pair_history.csv file you downloaded after clicking 'Confirm semester' last semester.")
st.sidebar.header("2. Settings") #section for algorithm settings
max_size= st.sidebar.number_input("Maximum students per section", min_value=2, max_value=100, value=25, step=1,
                                  help="No section gets more students than this. CampusMix opens as many sections as needed, "
                                       "at most 25 per course (one per weekly time slot).") #set maximum students per section
swap_rounds= st.sidebar.number_input("Swap rounds per course", min_value=0, max_value=50000, value=5000, step=1000,
                                     help="After the first placement, CampusMix tries this many random swaps of two students "
                                          "per course and keeps a swap only if the students then know fewer of their classmates. "
                                          "More rounds can mix better but take longer.") #set number of swap rounds per course
if cohort_file is None: #check if cohort CSV is uploaded
    st.info("Upload a cohort CSV in the sidebar to start.") #inform the user to upload the cohort CSV
    st.stop() #stop execution until a file is uploaded


#second we are reading and checking the uploaded csv
cohort_bytes = cohort_file.getvalue() # the file content as bytes, also used later to notice a new file
cohort_text = bytes_to_text(cohort_bytes)
if cohort_text is None: # the file is not UTF-8 text, e.g. an Excel file or a CSV in another encoding
    st.error("CampusMix cannot read this file. Open it in Excel, choose File > Save As > "
             "'CSV UTF-8 (Comma delimited) (.csv)', and upload the new file.")
    st.stop()
rows, columns= read_csv_text(cohort_text)
errors =validate_cohort(rows, columns)
if len(errors) > 0: #check if there are errors in the cohort CSV
    st.error(f"CampusMix cannot use this file yet: it has {len(errors)} problem(s), listed below.") #display error message
    st.markdown("**How to fix it:**\n"
                "1. Open the file in Excel and correct each line listed below (line 1 is the header row).\n"
                "2. Save it again as **CSV UTF-8**.\n"
                "3. In the sidebar, remove the old file with the **×** next to its name and upload the corrected file.")
    for message in errors[:15]: #display up to 15 error messages
        st.write("- " + message)
    if len(errors) > 15:
        st.write(f"... and {len(errors) - 15} more.")
    st.stop() #stop execution if there are errors

previous_pairs= []
history_bytes = None # stays None when no pair history is uploaded
if history_file is not None:
    history_bytes = history_file.getvalue()
    history_text = bytes_to_text(history_bytes)
    if history_text is None: # not UTF-8 text
        st.error("CampusMix cannot read the pair history file. Upload the pair_history.csv exactly as CampusMix downloaded it.")
        st.stop()
    previous_pairs, history_errors = parse_history(history_text)
    if len(history_errors) > 0: #check if there are errors in the history file
        st.error("The pair history file has problems: " + history_errors[0]) #display error message
        st.stop() #stop execution if there are errors
students= rows_to_students(rows)
unknown_ids = unknown_history_ids(previous_pairs, students) # IDs in the pair history that are not in the cohort
if len(unknown_ids) > 0:
    st.warning(f"The pair history mentions {len(unknown_ids)} student ID(s) that are not in the cohort file, "
               f"for example {unknown_ids[0]}. Check that both files belong to the same cohort.")
shared_courses= find_shared_courses(students)



#now we are building the page showing the shared courses that were found

st.header("Shared courses found")
col1, col2, col3 =st.columns(3) #create three columns for displaying metrics
col1.metric("Students", len(students)) #display number of students
col2.metric("Shared courses", len(shared_courses), help="Courses taken by students of two or more degrees. Only these are mixed.") #display number of shared courses
col3.metric("Pairs from last semester", len(previous_pairs)) #display number of pairs from last semester
course_rows =[] #create list to store course information
for course in shared_courses: #iterate over each shared course and collect information
    course_rows.append({"Course": course.code, "Students": len(course.students), #number of students in the course
                        "Degrees": ", ".join(sorted(course.degrees))}) #degrees taking the course
st.dataframe(course_rows, hide_index=True) #display course information in a dataframe

if len(shared_courses)== 0: #check if there are no shared courses
    st.warning("No course is taken by two or more degrees, so there is nothing to mix.") #display warning message
    st.stop() #stop execution if there are no shared courses



# now we create the generate section, where the user starts the algorithm after uploading their csv

if st.button("Generate mixed sections", type="primary"): #button to trigger generation of mixed sections
    students = rows_to_students(rows) # fresh objects for every run
    history = build_history(students, previous_pairs)
    start = time.time()
    courses = run_campusmix(students, history, max_size, swap_rounds) #run the campusmix algorithm to generate mixed sections
    seconds = round(time.time() - start, 2) #calculate the time taken for the algorithm to run
    student_ids = list(students.keys()) #list of all student IDs
    new_history = graph_after(history, campusmix_groups(courses)) #generate new history after running campusmix
    tables = {} # course code -> section table of that course
    placed = 0
    for course in courses:
        tables[course.code] = section_table(course, history) #store section table for each course
        for section in course.sections: #iterate over each section in the course
            placed += len(section.members) #count the number of students placed in sections
    st.session_state["result"] = {
        "inputs": (cohort_bytes, history_bytes, max_size, swap_rounds), # everything the result depends on
        "students": students,
        "courses": courses,
        "student_ids": student_ids,
        "old_history": history,
        "new_history": new_history,
        "tables": tables,
        "student_index": student_index(courses, history), # student ID -> rows for the student search
        "placed": placed,
        "unplaced": unplaced_table(courses),
        "comparison": compare_strategies(courses, history, student_ids, max_size),
        "islands_before": count_islands(history, student_ids),
        "islands_after": count_islands(new_history, student_ids),
        "seconds": seconds,
        "max_size": max_size,
        "confirmed": False,
    }
if "result" not in st.session_state: #check if result is not in session state
    st.stop() #stop execution if there is no result available
result = st.session_state["result"] #get result from session state
# we compare the file contents and the settings, not only the file name: a different file with the same name,
# a new pair history or new settings would otherwise still show the old results
if result["inputs"] != (cohort_bytes, history_bytes, max_size, swap_rounds):
    st.info("The uploaded files or the settings changed. Click 'Generate mixed sections' again to update the results.")
    st.stop() #stop execution if the inputs have changed


# finally the next section is to display the results to the user
st.header("Results")
st.caption(f"Generated in {result['seconds']} seconds with max {result['max_size']} students per section.") # display generation time and max section size
campusmix_row = result["comparison"][2] # row 2 of the comparison table is CampusMix
col1, col2, col3, col4 = st.columns(4) #display key metrics in four columns
col1.metric("Seats filled", result["placed"],
            help="Course seats that got a section. A student takes several shared courses, so this counts seats, not students.") # display number of seats filled
col2.metric("Seats not placed", len(result["unplaced"]),
            help="Course seats that did not get a section, e.g. because the student is busy at every section time. "
                 "The reasons are listed further down.") # display number of seats that could not be placed
col3.metric("Avg % new classmates", f"{campusmix_row['Avg % new classmates']}%",
            help="Average over all sections: the share of pairs of classmates who have never been in the same group "
                 "before (same home group or last semester).") # display average percentage of new classmates
col4.metric("Friend islands", f"{result['islands_before']} -> {result['islands_after']}",
            help="Groups of students who are connected through chains of classmates but not linked to anyone outside. "
                 "Before CampusMix every home group is its own island; 1 means everyone is connected.") # display number of friend islands before and after

# student search: answers questions like "when is my Micro class and is it mixed?"
st.subheader("Find a student")
chosen = st.selectbox("Student ID", result["student_ids"], index=None,
                      placeholder="Click here and type a student ID, e.g. S0045") # index=None: no student selected at first
if chosen is None:
    st.caption("Choose a student to see their sections, time slots, classmates and weekly timetable.")
else:
    student_rows = result["student_index"].get(chosen, []) # dictionary lookup, built once after generating
    if len(student_rows) == 0:
        st.info(f"{chosen} does not take any shared course, so CampusMix did not place them in a section.")
    else:
        st.dataframe(student_rows, hide_index=True) # one row per shared course of this student
    direct_before, second_before = reach(result["old_history"], chosen) # get reachability before the new grouping
    direct_after, second_after = reach(result["new_history"], chosen) # get reachability after the new grouping
    col1, col2 = st.columns(2) # create two columns for displaying metrics
    col1.metric("People met directly", direct_after, direct_after - direct_before,
                help="Different people this student has been grouped with, after this semester (change compared with before).") # display direct reachability
    col2.metric("People reachable through one introduction", second_after, second_after - second_before,
                help="People this student has not met but who are classmates of someone they met.") # display reachability through one introduction
    st.write("**Weekly timetable** (course code = new CampusMix class, busy = the student's other commitments)")
    st.table(weekly_timetable(result["students"][chosen]), hide_index=True) # 5 x 5 grid of the student's week

# the section tables of every course
st.subheader("Sections per course")
st.info("Click a course name below to open or close its sections. Each table shows the time slot, the degree mix, "
        "the % of new classmates and the student IDs of every section. Tip: move the mouse over a table and click the "
        "magnifier icon in its top right corner to search inside it.")
first = True # only the first (largest) course is open at the start
for course in result["courses"]: #iterate over each course and display its table
    label = f"**{course.code}**: {len(course.students)} students in {len(course.sections)} sections (click to open or close)"
    box = st.expander(label, expanded=first) #create an expandable box for each course
    box.dataframe(result["tables"][course.code], hide_index=True) # display the course table inside the box
    first = False

st.subheader("Seats that could not be placed") #display section for students who could not be placed

if len(result["unplaced"]) == 0: #check if there are any unplaced students
    st.success("Every student got a section in every shared course.") # display success message if all students are placed
else:
    st.warning(f"{len(result['unplaced'])} course seat(s) could not be placed. The table shows the student and the reason.")
    st.dataframe(result["unplaced"], hide_index=True) # display table of unplaced students

st.subheader("CampusMix compared with other ways of grouping") # display comparison section
st.caption("Fixed home groups = today's situation. Random mixing = students shuffled without looking at timetables. "
           "Islands and contacts are counted after this semester.")
st.dataframe(result["comparison"], hide_index=True) # display comparison table


#the last step is to make the result available for download for the user
st.header("Download and confirm")
st.download_button("Download section list (CSV)", assignments_to_csv(result["courses"]),
                    file_name="campusmix_sections.csv", mime="text/csv")
if st.button("Confirm semester"): # allow user to confirm the semester
    result["confirmed"] = True
if result["confirmed"]: # check if the semester is confirmed
    st.success("Semester confirmed. Keep the pair history file and upload it next semester.") # display success message
    st.download_button("Download pair history (CSV)", history_to_csv(result["new_history"]),
                        file_name="pair_history.csv", mime="text/csv") # provide download for pair history



# References:
# import streamlit as st
# https://docs.streamlit.io/get-started/installation
# streamlit run app.py (how the app is started)
# https://docs.streamlit.io/develop/api-reference/cli/run
# How Streamlit works:
# https://docs.streamlit.io/get-started/fundamentals/main-concepts
# st.set_page_config(page_title=..., layout="wide"):
# https://docs.streamlit.io/develop/api-reference/configuration/st.set_page_config
# st.title:
# https://docs.streamlit.io/develop/api-reference/text/st.title
# st.header:
# https://docs.streamlit.io/develop/api-reference/text/st.header
# st.subheader:
# https://docs.streamlit.io/develop/api-reference/text/st.subheader
# st.caption:
# https://docs.streamlit.io/develop/api-reference/text/st.caption
# st.markdown (bold text and the numbered "How to fix it" list):
# https://docs.streamlit.io/develop/api-reference/text/st.markdown
# st.write:
# https://docs.streamlit.io/develop/api-reference/write-magic/st.write
# st.sidebar (st.sidebar.header, st.sidebar.file_uploader, st.sidebar.number_input):
# https://docs.streamlit.io/develop/api-reference/layout/st.sidebar
# st.columns (col1, col2, ... and col1.metric(...)):
# https://docs.streamlit.io/develop/api-reference/layout/st.columns
# st.expander (box = st.expander(label, expanded=...) and box.dataframe(...); bold label with **...**):
# https://docs.streamlit.io/develop/api-reference/layout/st.expander
# st.file_uploader(type=["csv"], help=...), the uploaded file's .getvalue() (bytes) and .name:
# https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
# st.number_input(min_value, max_value, value, step, help=...):
# https://docs.streamlit.io/develop/api-reference/widgets/st.number_input
# st.button (including type="primary"):
# https://docs.streamlit.io/develop/api-reference/widgets/st.button
# st.selectbox (including index=None and placeholder=...):
# https://docs.streamlit.io/develop/api-reference/widgets/st.selectbox
# st.download_button(file_name=..., mime="text/csv"):
# https://docs.streamlit.io/develop/api-reference/widgets/st.download_button
# st.dataframe (including hide_index=True and the search icon in the table toolbar):
# https://docs.streamlit.io/develop/api-reference/data/st.dataframe
# st.table (the weekly timetable):
# https://docs.streamlit.io/develop/api-reference/data/st.table
# st.metric(label, value, delta, help=...):
# https://docs.streamlit.io/develop/api-reference/data/st.metric
# st.info:
# https://docs.streamlit.io/develop/api-reference/status/st.info
# st.error:
# https://docs.streamlit.io/develop/api-reference/status/st.error
# st.warning:
# https://docs.streamlit.io/develop/api-reference/status/st.warning
# st.success:
# https://docs.streamlit.io/develop/api-reference/status/st.success
# st.stop (ends the current run):
# https://docs.streamlit.io/develop/api-reference/execution-flow/st.stop
# st.session_state (keeps the result after click):
# https://docs.streamlit.io/develop/concepts/architecture/session-state
# https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state
