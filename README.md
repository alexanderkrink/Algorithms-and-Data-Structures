# CampusMIX
## Problem and Solution 

The Problem: IE Students mostly take shared courses with their own home group so they rarely meet people from other degrees also called "degree bubble" at IE 

What is Campus MIX?: It puts students of differen degrees and classes together for shared courses that many degress share in their programs. It takes the timetables of the students into account as well as the max section size and it avoids repeating last semesters classmates. 

How it works in short: 
- It finds courses taken by 2 or more degrees 
- It decides the number of sections of each shared course and then puts them at the time slots where most of its students would be free 
- It then places the students with a greedy algorithm and a priority queue from heapq so that the most constrained students with the fewest possible sections are assigned first but each of them into the section where they know the fewest people and meet the fewest people of their own degree 
- Then the result is improved by doing random swaps of two students. In CampusMIX a swap is only kept if result improves so if the students then know fewer people than before. Swapping stops after a user specified number of swaps so the result is not guaranteed to be a good solution and the quality of it increases with the number of swaps indicated depending on the number of swaps needed for the local optimum 
- the results is then evaluated by showing the % of new classmates, the degree mix per section the "friends islands" found by using BFS on the pair graph and also a comparison with today home group and random mixing in terms of the results. 

Data structures used: classes, dictionaires, sets, dictionaries of dictionaires for the pair history, heap and dequeue method 

## Directory Structure 
```
CampusMix/
├── submission_3               are all files from the third submission in their original form  
├── FINAL REPORT SUBMISSION    contains the PDF of the final written report
├── README.md                  
├── requirements.txt           
├── app.py                     is the interface from streamlit 
├── models.py                  are the classes and the time grid
├── data_io.py                 are the csv read and check functions and it writes the downloads 
├── algorithm.py               pair history, shared courses, sections and time slots, greedy assignment, swaps
├── evaluate.py                gives the percentage of new classmates, the degree mix, the BFS search and the comparison with fixed and random groups as well as the new weekly timetable
├── data/
│   ├── cohort_sample.csv          is the 300 synthetically created students 
│   ├── class_of_2028_broken.csv   is a 300 student sample that is broken by design to do the UX testing 
│   └── cohort_generator.xlsx      is the excel generator for synthetic student samples 
└── tests/
    ├── __init__.py            makes the tests folder runnable with python 
    ├── run_tests.py           39 automatic tests (normal, boundary and invalid inputs)
    └── test_results.txt       the saved output of the last test run
```

## Requirements 
- Python 3.11 or newer 
- streamlit 1.67.0 
- web browser 
- an internet connection for the installation of the library


## Installation and Execution 
1. Unzip the folder or clone the github repository and open a terminal inside it 
2. Create a virtual Environment with "python3 -m venv .venv" for mac "python -m venv .venv" for windows 
3. Install the requirements with ".venv/bin/python -m pip install -r requirements.txt" for mac or ".\.venv\Scripts\python -m pip install -r requirements.txt" for windows
4. Run by ".venv/bin/python -m streamlit run app.py" for mac or with ".\.venv\Scripts\python -m streamlit run app.py" for windows 
5. If Streamlit asks for email adress just click enter 
6. The browser opens at http://localhost:8501
7. To stop click Ctrl+C in the terminal 


## How to run the tests
- In the folder of Campus Mix start a terminal 
- Run by ".venv/bin/python -m tests.run_tests" for mac or by ".\.venv\Scripts\python -m tests.run_tests" for windows
- The result should be that 39 passed, 0 failed and 39 tests in total were completed 

## Inputs, outputs and usage example 

- Input would be a cohort csv with the columns student_id, degree, home_group, busy_slots, courses
- lists inside a cell should be seperated by | 
- example row = S0001,BBA,BBA-1,MON-09|TUE-11,ACC|MICRO|MATH
- the files needs to be seperated with ; so use a CSV UTF-8
- optional input can be a pair_history.csv file with columns student_a, student_b, times_together
- The initial settings in the sidebar (max students per section and swap rounds per course) should be set too


### Outputs on screen in the interface 
- the shared courses found with their count of students and degrees in them 
- seats filled and number of students who were able to be placed as well as students not placed 
- (NEW SINCE SUBMISSION 3) The function to find a student ID to get their class, time slots, degree mix and to see their weekly timetable (This was included based on the UX test feedback )
- the percentage in average of new classmates before and after 
- a table giving an overview of the sections for each course 
- the unplaced students all with a reason why 
- a table comparing Campus MIX result with random sampling and ordinary classes 
- a number indicating how many people one students can reach by the new assignment 
- the possibility to download campusmix_sections.csv which includes the results as well as the pair history
- clear error messages when a file has problems 

### Usage Example 
- start the app with the commands explained above
- upload cohort_sample.csv and click on generate mixed sections 
- you will get 877 seats filles with 0 unplaces 
- under find student try to search up some students to see their individual results 
- then click on confirm semester after checking the results and download the pair history 
- upload it as the pair history and then click generate again 
- the new classmate rate will fall to 75% but this is still ahead of random sampling which is about 64% 


# Knowns Limitations and possible improvements 

## Limitations:
- the rooms used, the professory and their timetables as well as the costs are not modelled 
- each class only gets one weekly time 
- one course can have at most 25 sections because there are only 25 time slots 
- the data is synthetically created 
- swaps could get stuck at the local optimum 
 
## Improvements: 
- A form where students enter their own busy slots 
- import and export from and to blackboard 
- room capacities of the IE tower 
- more cohorts at once 
- a pilot with real and possibly anonymised student data 

# Datasets, sources and external resources 

## Datasets 
All the data is created by us and synthetic. The data generator is to be found in the data folder. 

## External Resources 
- We used the streamlit documentation from https://docs.streamlit.io - we included every single reference in the bottom of app.py 
- We used python documentation for the csv module and io.StringIO https://docs.python.org/3/library/csv.html,  https://docs.python.org/3/library/io.html#io.StringIO
- We used the course materials from our ADS files 


# Credits and Contributions - only for the Final Report and Final Code Directory Submission (participation in other submissions is included in each report )

- Lucas wrote the Technical Solution and Application of Course Content Part of the Final Report  

- Bibiana wrote the Solution and Alternatives & Final Decisions part of the Final Report  

- Alejandro wrote the Summary and Project Overview part of the Final Report 

- Alexander - worked on the incorporation of the Feedback from the UX tests into the code directory and errors fixes as well as validated and generated the python test file and verified and cleaned the  Code Directory for submission. He organized the workflows and structure for the final submission. 

- Hugo - Report UX Validation & Conclusions part 


# AI assisted cloding diclosure 
- Claude Anthropic - Opus 5.5 was used to help with getting started with the implemenation. It helped with splitting the algorithm into the file parts and with defining the function names so that they are used equally throughout the repository. We asked Claude for guidance which algorithms work best for the objective and decided based on our course knowledge which ones we are eventually going to use. We used the suggested structure as a starting point for our modules and our list of functions. When we got stuck on any of the functions we used Claude to help us to find the right direction on how to proceed. In the Preparation of the Final Submission Claude Opus 5.5 was used to write the python tests and we validated and verified the output. Additionally after the incorporation of the UX Test Feedback we used Claude Opus 5.5 to verify the whole Code Directory to assess if it is ready for submission. 


