# Implementation Plan: Study Habit Tracker

## Overview

Implement the Study Habit Tracker as a single Python file (`basic_study_tracker.py`) with a companion test file (`test_basic_study_tracker.py`). Tasks are ordered to build foundational classes first, then layer on data collection, analysis, visualization, risk assessment, and the optional LangChain helper. Property-based tests validate correctness properties from the design document.

## Tasks

- [x] 1. Create project file with docstring and core classes
  - [x] 1.1 Create `basic_study_tracker.py` with module docstring explaining how to run, what it does, and that LangChain needs OPENAI_API_KEY
    - Define the `Student` class with `name`, `course`, `target_weekly_hours` attributes, private `__total_hours` with property getter/setter, and `summary()` method
    - Define the `Session` class with `date`, `duration_hours`, `topic` attributes
    - _Requirements: 9.1, 9.2, 4.1, 4.2, 4.3, 4.4, 4.5, 1.5, 2.6_

  - [x]* 1.2 Write property tests for Student and Session classes
    - Create `test_basic_study_tracker.py` with hypothesis-based tests
    - **Property 1: Student attribute preservation** — For any valid name, course, and target_weekly_hours, creating a Student and reading back attributes returns original values with total_hours initialized to 0.0
    - **Validates: Requirements 1.5, 4.1, 4.4**
    - **Property 2: Session attribute preservation** — For any valid date, duration_hours, and topic, creating a Session and reading back attributes returns original values
    - **Validates: Requirements 2.6, 4.3**
    - **Property 5: Student summary contains all fields** — For any Student, summary() returns a string containing name, course, and target weekly hours
    - **Validates: Requirements 4.2, 4.5**

- [x] 2. Implement input collection and validation functions
  - [x] 2.1 Implement `get_student_info()` function
    - Prompt for name, course, target_weekly_hours with input validation
    - Reject non-numeric, negative, and zero values for target_weekly_hours
    - Return a Student object
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

  - [x] 2.2 Implement `get_sessions()` function
    - Prompt for date (YYYY-MM-DD), duration_hours, and topic per session
    - Validate date format, reject non-numeric/negative durations, reject empty topics
    - Allow 3-5 sessions, offer to stop after 3
    - Return a list of Session objects
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7_

  - [x] 2.3 Extract validation helper functions for testability
    - Create `validate_positive_float(value_str: str) -> float` that raises ValueError for invalid input
    - Create `validate_date(date_str: str) -> str` that raises ValueError for invalid dates
    - _Requirements: 1.2, 1.3, 2.3, 2.4_

  - [x]* 2.4 Write property tests for input validation
    - **Property 3: Non-numeric target hours rejection** — For any non-float string, validate_positive_float raises ValueError; for any non-positive number, it also raises ValueError
    - **Validates: Requirements 1.2, 1.3**
    - **Property 4: Invalid date rejection** — For any string not matching YYYY-MM-DD or representing an invalid calendar date, validate_date raises ValueError
    - **Validates: Requirements 2.3, 2.4**

- [x] 3. Implement test data loader
  - [x] 3.1 Implement `load_test_data()` function
    - Generate a single user with realistic name, course, and target weekly hours
    - Create between 3 and 5 study sessions with varied dates, durations, and topics
    - Return a dictionary with student info and sessions
    - _Requirements: 3.1, 3.2, 3.3_

  - [x]* 3.2 Write property test for test data loader
    - **Property 6: Test data loader invariants** — For any invocation, result contains one user with valid student info and between 3 and 5 sessions with valid fields
    - **Validates: Requirements 3.2, 3.3**

- [x] 4. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Implement Pandas analysis and Matplotlib visualization
  - [x] 5.1 Implement `analyze_sessions(sessions: list[Session]) -> pd.DataFrame` function
    - Create DataFrame from Session objects
    - Compute and print total hours studied and average session length
    - Return the DataFrame for use by visualization
    - _Requirements: 5.1, 5.2, 5.3, 5.4_

  - [x]* 5.2 Write property test for DataFrame statistics
    - **Property 7: DataFrame statistics correctness** — For any non-empty list of Sessions, total and average from DataFrame match simple arithmetic sum and mean
    - **Validates: Requirements 5.1, 5.2, 5.3**

  - [x] 5.3 Implement `plot_sessions(df: pd.DataFrame)` function
    - Create bar chart of hours per session
    - Label axes and add title
    - Call plt.show()
    - _Requirements: 6.1, 6.2, 6.3_

- [x] 6. Implement risk assessment
  - [x] 6.1 Implement `check_risk_rule_based(total_hours: float, target_hours: float) -> str` function
    - Return "You might be behind on your goal." if total < target
    - Return "You are on track!" if total >= target
    - _Requirements: 7.1, 7.2_

  - [x]* 6.2 Write property test for rule-based risk assessment
    - **Property 8: Rule-based risk assessment correctness** — For any positive total_hours and target_hours, the returned message matches the comparison result
    - **Validates: Requirements 7.1, 7.2**

  - [x] 6.3 Implement `check_risk_svm(total_hours: float, target_hours: float)` function
    - Build synthetic dataset of 20 rows with hours_per_week and labels
    - Train SVC model and print accuracy
    - Predict current student status
    - _Requirements: 7.3, 7.4, 7.5, 7.6_

  - [x]* 6.4 Write property test for SVM synthetic dataset
    - **Property 9: SVM synthetic dataset structure** — For any invocation, dataset has 20 rows, hours_per_week numeric column, and label column with only "on track" or "behind" values
    - **Validates: Requirements 7.4**

- [x] 7. Implement LangChain Q&A helper
  - [x] 7.1 Implement `langchain_study_tip()` function
    - Check for OPENAI_API_KEY in environment or .env file
    - If available, create LLMChain and ask study tip question, print response
    - If not available, print skip message
    - Wrap in try/except for graceful error handling
    - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [x] 8. Wire everything together in main()
  - [x] 8.1 Implement `main()` function and `if __name__ == "__main__"` block
    - Ask user to choose manual entry or test data
    - Run full pipeline: collect → analyze → visualize → rule-based risk → SVM risk → optional LangChain tip
    - _Requirements: 3.1, 9.3, 9.4_

- [x] 9. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests use the `hypothesis` library with minimum 100 iterations
- Unit tests use `pytest`
- All code lives in `basic_study_tracker.py`, all tests in `test_basic_study_tracker.py`
