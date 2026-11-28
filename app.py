# here we are creating the interface with the streamlit library 
# the references to inform about the library and its commands and functions are in the bottom of the file in comments 

# first the imports: 
import time #for speed check
import streamlit as st 

from data_io import bytes_to_text, read_csv_text, validate_cohort, rows_to_students 
from data_io import parse_history, assignments_to_csv, history_to_csv
from algorithm import find_shared_courses, build_history, run_campusmix
from evaluate import section_table, unplaced_table, compare_strategies, campusmix_groups 
from evaluate import graph_after, count_islands, reach

st.set_page_config(page_title="CampusMix", layout="wide") # set the browser tab title
st.title("CampusMix") #big heading
st.caption("Mixed degree sections for shared courses") #subheading



#first we create the sidebar and the settings 

st.sidebar.header("1. Upload data") #section for uploading CSV files
cohort_file= st.sidebar.file_uploader("Cohort CSV", type=["csv"]) #upload cohort CSV
history_file =st.sidebar.file_uploader("Pair history from last semester (optional)", type=["csv"])
st.sidebar.header("2. Settings") #section for algorithm settings
max_size= st.sidebar.number_input("Maximum students per section", min_value=2, max_value=100, value=25, step=1) #set maximum students per section
swap_rounds= st.sidebar.number_input("Swap rounds per course", min_value=0, max_value=50000, value=5000, step=1000) #set number of swap rounds per course
if cohort_file is None: #check if cohort CSV is uploaded
    st.info("Upload a cohort CSV in the sidebar to start.") #inform the user to upload the cohort CSV
    st.stop() #stop execution when file is uploaded


#second we are reading and checking the uploaded csv 
rows, columns= read_csv_text(bytes_to_text(cohort_file.getvalue()))
errors =validate_cohort(rows, columns)
if len(errors) > 0: #check if there are errors in the cohort CSV
    st.error(f"The file has {len(errors)} problem(s). Fix them in Excel and upload the file again.") #display error message
    for message in errors[:15]: #display up to 15 error messages
        st.write("- " + message)
    st.stop() #stop execution if there are errors

previous_pairs= []
if history_file is not None:
    previous_pairs, history_errors = parse_history(bytes_to_text(history_file.getvalue()))
    if len(history_errors) > 0: #check if there are errors in the history file
        st.error("The pair history file has problems: " + history_errors[0]) #display error message
        st.stop() #stop execution if there are errors
students= rows_to_students(rows)
shared_courses= find_shared_courses(students)



#now we are building the page showing the shared courses that were found 

st.header("Shared courses found")
col1, col2, col3 =st.columns(3) #create three columns for displaying metrics
col1.metric("Students", len(students)) #display number of students
col2.metric("Shared courses", len(shared_courses)) #display number of shared courses
col3.metric("Pairs from last semester", len(previous_pairs)) #display number of pairs from last semester
course_rows =[] #create list to store course information
for course in shared_courses: #iterate over each shared course and collect information
    course_rows.append({"Course": course.code, "Students": len(course.students), #number of students in the course
                        "Degrees": ", ".join(sorted(course.degrees))}) #degrees taking the course
st.dataframe(course_rows, hide_index=True) #display course information in a dataframe

if len(shared_courses)== 0: #check if there are no shared courses
    st.warning("No course is taken by two or more degrees, so there is nothing to mix.") #display warning message
    st.stop() #stop execution if there are no shared courses



# now we are generating to create the generate section, where the user can initialize the algorithm after uploading their csv 

if st.button("Generate mixed sections", type="primary"): #button to trigger generation of mixed sections
    students = rows_to_students(rows) # fresh objects for every run
    history = build_history(students, previous_pairs)
    start = time.time()
    courses = run_campusmix(students, history, max_size, swap_rounds) #run the campusmix algorithm to generate mixed sections
    seconds = round(time.time() - start, 2) #calculate the time taken for the algorithm to run
    student_ids = list(students.keys()) #list of all student IDs
    new_history = graph_after(history, campusmix_groups(courses)) #generate new history after running campusmix
    tables = {} #
    placed = 0
    for course in courses:
        tables[course.code] = section_table(course, history) #store section table for each course
        for section in course.sections: #iterate over each section in the course
            placed += len(section.members) #count the number of students placed in sections
    st.session_state["result"] = {
        "file_name": cohort_file.name,
        "courses": courses,
        "student_ids": student_ids,
        "old_history": history,
        "new_history": new_history,
        "tables": tables,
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
if result["file_name"] != cohort_file.name: #check if the uploaded file has changed
    st.info("A new file was uploaded. Click 'Generate mixed sections' again.") #inform the user to regenerate sections
    st.stop() #stop execution if the file has changed


# finally the next section is to display the results to the user 
st.header("Results") #
st.caption(f"Generated in {result['seconds']} seconds with max {result['max_size']} students per section.") # display generation time and max section size
campusmix_row = result["comparison"][2] 
col1, col2, col3, col4 = st.columns(4) #display key metrics in four columns
col1.metric("Seats filled", result["placed"]) # display number of seats filled
col2.metric("Could not be placed", len(result["unplaced"])) # display number of students who could not be placed
col3.metric("Avg % new classmates", f"{campusmix_row['Avg % new classmates']}%") # display average percentage of new classmates
col4.metric("Friend islands", f"{result['islands_before']} -> {result['islands_after']}") # display number of friend islands before and after

for course in result["courses"]: #iterate over each course and display its table
    box = st.expander(f"{course.code}: {len(course.students)} students in {len(course.sections)} sections") #create an expandable box for each course
    box.dataframe(result["tables"][course.code], hide_index=True) # display the course table inside the box

st.subheader("Students who could not be placed") #display section for students who could not be placed

if len(result["unplaced"]) == 0: #check if there are any unplaced students
    st.success("Every student got a section in every shared course.") # display success message if all students are placed
else:
    st.dataframe(result["unplaced"], hide_index=True) # display table of unplaced students

st.subheader("CampusMix compared with other ways of grouping") # display comparison section
st.dataframe(result["comparison"], hide_index=True) # display comparison table

st.subheader("How many people can one student reach?") # display reachability section
chosen = st.selectbox("Student", result["student_ids"]) # allow user to select a student
direct_before, second_before = reach(result["old_history"], chosen) # get reachability before the new grouping
direct_after, second_after = reach(result["new_history"], chosen) # get reachability after the new grouping
col1, col2 = st.columns(2) # create two columns for displaying metrics
col1.metric("People met directly", direct_after, direct_after - direct_before) # display direct reachability
col2.metric("People reachable through one introduction", second_after, second_after - second_before) # display reachability through one introduction    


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
# st.write:
# https://docs.streamlit.io/develop/api-reference/write-magic/st.write
# st.sidebar (st.sidebar.header, st.sidebar.file_uploader, st.sidebar.number_input):
# https://docs.streamlit.io/develop/api-reference/layout/st.sidebar
# st.columns (col1, col2, ... and col1.metric(...)):
# https://docs.streamlit.io/develop/api-reference/layout/st.columns
# st.expander (box = st.expander(...) and box.dataframe(...)):
# https://docs.streamlit.io/develop/api-reference/layout/st.expander
# st.file_uploader(type=["csv"]), the uploaded file's .getvalue() (bytes) and .name:
# https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
# st.number_input(min_value, max_value, value, step):
# https://docs.streamlit.io/develop/api-reference/widgets/st.number_input
# st.button (including type="primary"):
# https://docs.streamlit.io/develop/api-reference/widgets/st.button
# st.selectbox:
# https://docs.streamlit.io/develop/api-reference/widgets/st.selectbox
# st.download_button(file_name=..., mime="text/csv"):
# https://docs.streamlit.io/develop/api-reference/widgets/st.download_button
# st.dataframe (including hide_index=True):
# https://docs.streamlit.io/develop/api-reference/data/st.dataframe
# st.metric(label, value, delta):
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
#  https://docs.streamlit.io/develop/concepts/architecture/session-state