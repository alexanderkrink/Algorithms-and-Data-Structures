# CampusMIX
## Problem and Solution 

The Problem: IE Students mostly take shared courses with their own home group so they rarely meet people from other degrees also called "degree bubble" at IE 

What is Campus MIX?: It puts students of differen degrees and classes together for shared courses that many degress share in their programs. It takes the timetables of the students into account as well as the max section size and it avoids repeating last semesters classmates. 

How it works in short: 
- It finds courses taken by 2 or more degrees 
- It creates the shared classes and picks the time slots with the greedy algorithm 
- It places students then with a priority queue with the most constrained students first 
- It improves the result with random swaps until the optimum is reached or the user indicated max swap count is reached 
- It gives the results by using BFS 

Data structures used: classes, dictionaires, sets, dictionaries of dictionaires for the pair history, heap and dequeue method 

## Directory Structure 
- app.py is the interface from streamlit 
- models.py are the classes and the time grid 
- data_io.py are the csv read and check functions and it writes the downloads 
- algorithm.py is the pair history, the shared courses, the secionts(shared classes), the greedy assighment and the swaps 
- evaluate.py gives the percentage of new classmates, the degree mix, the BFS search and the comparison with fixed and random groups 
- requirements.txt includes the library to isntall which is streamlit 
- data/cohort_sample.csv it the 300 synthetically created students 
- data/class_of_2028_broken.csv is a 300 student sample that is broken by design to do the UX testing 
- data/cohort_generator.xlsx is the excel generator for synthetic student samples 
- Submission Files/PDF Report includes the retrospective report and the UX testing report 
- Submission Files/Videos includes the 3 videos where UX tests with three external testers were conducted 

## Requirements 
- Python 3.11 or newer 
- streamlit 1.67.0 
- web browser 


## Installation and Execution 
1. Unzip the folder or clone the github repository and open a terminal inside it 
2. Create the Environment with "python3 -m venv .venv"
3. Install with ".venv/bin/python -m pip install -r requirements.txt" 
4. Run by ".venv/bin/python -m streamlit run app.py"
5. If Streamlit asks for email adress just click enter 
6. The browser opens at http://localhost:8501
7. To stop click Ctrl+C

## Inputs, outputs and usage example 

- Input would be a cohort csv with the columns student_id, degree, home_group, busy_slots, courses
- lists inside a cell should be seperated by | 
- example row = S0001,BBA,BBA-1,MON-09|TUE-11,ACC|MICRO|MATH
- optional input can be a pair_history.csv file with columns student_a, student_b, times_together


### Outputs on screen in the interface 
- seats filles and number of students who were able to be placed 
- the percentage in average of new classmates before and after 
- a table giving an overview of the sections for each course 
- the unplaced students all with a reason why 
- a table comparing Campus MIX result with random sampling and ordinary classes 
- a number indicating how many people one students can reach by the new assignment 
- the possibility to download campusmix_sections.csv which si the results as well as the pair history

### Usage Example 
- upload cohort_sample.csv and click on generate mxied sections 
- you will get 877 seats filles with 0 unplaces 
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

# Credits and Contributions 

- Lucas created models.py and filmed UX test video 3 as well as participated in the writing of the retrospective report 

- Bibiana worked on data.io.py and worked on the retrospective report 

- Alejandro managed evaluate.py  

- Alexander created the repository worked on algorithm.py and app.py and filmed UX test 1 and UX test 2 as well as wrote the README.md and organized the final submission and wrote the UX test report 

- Hugo created a first version of the cohort sampler excel file 


# AI assisted cloding diclosure 
- Claude Anthropic - Opus 5.5 was used to help with getting started with the implemenation. It helped with splitting the algorithm into the file parts and with defining the function names so that they are used equally throughout the repository. We asked Claude for guidance which algorithms work best for the objective and decided based on our course knowledge which ones we are eventually going to use. We used the suggested structure as a starting point for our modules and our list of functions. When we got stuck on any of the functions we used Claude to help us to find the right direction on how to proceed. 


