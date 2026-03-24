# Requirements Document

## Introduction

The Study Habit Tracker is a single-file Python application (`basic_study_tracker.py`) that helps students monitor their study habits. It collects student information and study session data, stores and analyzes sessions using Pandas, visualizes progress with Matplotlib, provides a rule-based and an ML-based risk assessment, and optionally offers AI-powered study tips via LangChain. The application runs from the command line and supports both manual data entry and loading pre-built test data for a single user.

## Glossary

- **Tracker**: The main Study Habit Tracker application (`basic_study_tracker.py`)
- **Student**: An object representing a student with name, course, and target weekly study hours
- **Session**: An object representing a single study session with date, duration, and topic.  Note that a student object relates to one or more session objects.  One session object relates to only a single student object. 
- **DataFrame**: A Pandas DataFrame used to store and analyze study session data
- **Risk_Checker**: The component that evaluates whether a student is on track with their study goals
- **QA_Helper**: The optional LangChain-based component that provides AI-generated study tips
- **Test_Data_Loader**: The component that generates and loads pre-built test data for a single user.  5 study sessions will be created for a single user.

## Requirements

### Requirement 1: Student Information Collection

**User Story:** As a student, I want to enter my personal study information, so that the tracker can personalize my study analysis.

#### Acceptance Criteria

1. WHEN the Tracker starts, THE Tracker SHALL prompt the user for name, course, and target weekly hours
2. WHEN the user enters a non-numeric value for target weekly hours, THE Tracker SHALL display an error message and re-prompt without crashing
3. WHEN the user enters a negative number or zero for target weekly hours, THE Tracker SHALL display an error message and re-prompt
4. THE Tracker SHALL use a dedicated `get_student_info()` function to collect student information
5. WHEN valid student information is provided, THE Tracker SHALL create a Student object with the provided name, course, and target_weekly_hours attributes

### Requirement 2: Study Session Collection

**User Story:** As a student, I want to log my recent study sessions, so that I can track my study habits over time.

#### Acceptance Criteria

1. WHEN collecting sessions, THE Tracker SHALL prompt the user for date, duration in hours, and topic for each session
2. THE Tracker SHALL allow the user to enter between 3 and 5 study sessions
3. WHEN the user enters an invalid date format, THE Tracker SHALL display an error message and re-prompt without crashing
4. WHEN the user enters a non-numeric or negative value for duration, THE Tracker SHALL display an error message and re-prompt without crashing
5. THE Tracker SHALL use a dedicated `get_sessions()` function to collect session data
6. WHEN valid session data is provided, THE Tracker SHALL create a Session object with date, duration_hours, and topic attributes
7. WHEN the user has entered at least 3 sessions, THE Tracker SHALL offer the option to stop entering more sessions or continue up to 5

### Requirement 3: Test Data Loading

**User Story:** As a user, I want the option to load pre-built test data, so that I can quickly explore the tracker without manual data entry.

#### Acceptance Criteria

1. WHEN the Tracker starts, THE Tracker SHALL offer the user an option to load test data instead of entering data manually
2. WHEN the user chooses to load test data, THE Test_Data_Loader SHALL generate data for the user
3. WHEN generating test data, THE Test_Data_Loader SHALL create between 3 and 5 study sessions per user


### Requirement 4: Object Model with Encapsulation

**User Story:** As a developer, I want the application to use proper OOP principles, so that the code is well-structured and maintainable.

#### Acceptance Criteria

1. THE Student class SHALL have attributes: name, course, and target_weekly_hours
2. THE Student class SHALL provide a `summary()` method that prints a short summary line containing the student name, course, and target weekly hours
3. THE Session class SHALL have attributes: date, duration_hours, and topic
4. THE Student class SHALL include at least one private attribute with a getter property to demonstrate encapsulation
5. WHEN the `summary()` method is called, THE Student class SHALL return a string containing the student name, course, and target weekly hours

### Requirement 5: Data Analysis with Pandas

**User Story:** As a student, I want to see statistics about my study sessions, so that I can understand my study patterns.

#### Acceptance Criteria

1. WHEN sessions are collected, THE Tracker SHALL store them in a Pandas DataFrame
2. THE Tracker SHALL compute and print the total hours studied across all sessions
3. THE Tracker SHALL compute and print the average session length in hours
4. WHEN computing statistics, THE Tracker SHALL use the DataFrame for all calculations

### Requirement 6: Data Visualization with Matplotlib

**User Story:** As a student, I want to see a chart of my study sessions, so that I can visually understand my study patterns.

#### Acceptance Criteria

1. WHEN session data is available, THE Tracker SHALL create a bar chart or line plot showing hours per session or hours over dates
2. THE Tracker SHALL display the chart using `plt.show()`
3. THE Tracker SHALL label the chart axes and provide a title

### Requirement 7: Risk Assessment

**User Story:** As a student, I want to know if I am on track with my study goals, so that I can adjust my habits if needed.

#### Acceptance Criteria

1. WHEN total hours studied is less than the student target_weekly_hours, THE Risk_Checker SHALL print "You might be behind on your goal."
2. WHEN total hours studied is greater than or equal to the student target_weekly_hours, THE Risk_Checker SHALL print "You are on track!"
3. THE Risk_Checker SHALL also support an SVM-based approach as an alternative to the rule-based check
4. WHEN using the SVM approach, THE Risk_Checker SHALL build a synthetic dataset of 20 rows with features like hours_per_week and labels "on track" or "behind"
5. WHEN using the SVM approach, THE Risk_Checker SHALL train an SVC model and print its accuracy
6. WHEN using the SVM approach, THE Risk_Checker SHALL predict the current student status using the trained model

### Requirement 8: LangChain Q&A Helper

**User Story:** As a student, I want to receive an AI-generated study tip, so that I can improve my study consistency.

#### Acceptance Criteria

1. WHEN an OPENAI_API_KEY is available in the environment or a .env file, THE QA_Helper SHALL create an LLMChain to answer a study-related question
2. WHEN the LLMChain is created, THE QA_Helper SHALL ask "Give me one study tip to stay consistent." and print the response
3. IF the OPENAI_API_KEY is not set, THEN THE QA_Helper SHALL skip the Q&A section without crashing and print an informational message
4. IF an error occurs during the LangChain interaction, THEN THE QA_Helper SHALL handle the error gracefully and print an error message without crashing

### Requirement 9: Script Structure and Documentation

**User Story:** As a developer, I want the script to be well-documented and easy to run, so that anyone can understand and execute it.

#### Acceptance Criteria

1. THE Tracker SHALL be contained in a single file named `basic_study_tracker.py`
2. THE Tracker SHALL include a docstring at the top explaining how to run the script, what it does in 2-3 sentences, and that the LangChain part is optional and needs OPENAI_API_KEY
3. THE Tracker SHALL be executable with the command `python basic_study_tracker.py`
4. THE Tracker SHALL use at least two dedicated functions for data collection (e.g., `get_student_info()` and `get_sessions()`)
