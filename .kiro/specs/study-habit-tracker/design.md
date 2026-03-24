# Design Document: Study Habit Tracker

## Overview

The Study Habit Tracker is a single-file Python CLI application (`basic_study_tracker.py`) that collects student study data, analyzes it with Pandas, visualizes it with Matplotlib, performs both a rule-based and an SVM-based risk assessment, and optionally provides AI-powered study tips via LangChain. The application follows an OOP design with `Student` and `Session` classes, uses input validation to prevent crashes, and supports both manual entry and pre-built test data for a single user.

## Architecture

The application follows a linear pipeline architecture within a single Python script:

```mermaid
flowchart TD
    A[Main Entry Point] --> B{Load test data?}
    B -->|Yes| C[Test Data Loader]
    B -->|No| D[Manual Input Collection]
    C --> E[Create Student + Sessions]
    D --> E
    E --> F[Pandas DataFrame Analysis]
    F --> G[Matplotlib Visualization]
    G --> H[Rule-Based Risk Assessment]
    H --> I[SVM-Based Risk Assessment]
    I --> J{OPENAI_API_KEY available?}
    J -->|Yes| K[LangChain Q&A Helper]
    J -->|No| L[Skip with message]
    K --> M[End]
    L --> M
```

All components live in a single file. The execution flow is sequential: data collection → analysis → visualization → risk check → optional AI tips.

## Components and Interfaces

### 1. Student Class

```python
class Student:
    def __init__(self, name: str, course: str, target_weekly_hours: float):
        self.name = name
        self.course = course
        self.target_weekly_hours = target_weekly_hours
        self.__total_hours = 0.0  # private attribute for encapsulation demo

    @property
    def total_hours(self) -> float:
        """Getter for the private __total_hours attribute."""
        return self.__total_hours

    @total_hours.setter
    def total_hours(self, value: float):
        if value < 0:
            raise ValueError("Total hours cannot be negative")
        self.__total_hours = value

    def summary(self) -> str:
        """Returns a short summary line."""
        return f"Student: {self.name}, Course: {self.course}, Target: {self.target_weekly_hours}h/week"
```

### 2. Session Class

```python
class Session:
    def __init__(self, date: str, duration_hours: float, topic: str):
        self.date = date
        self.duration_hours = duration_hours
        self.topic = topic
```

### 3. Input Collection Functions

```python
def get_student_info() -> Student:
    """Prompts user for name, course, target weekly hours with validation."""
    ...

def get_sessions() -> list[Session]:
    """Prompts user for 3-5 study sessions with validation."""
    ...
```

- `get_student_info()`: Collects name (non-empty string), course (non-empty string), and target_weekly_hours (positive float). Uses a loop with try/except for numeric validation.
- `get_sessions()`: Collects 3-5 sessions. Each session requires a date (validated format YYYY-MM-DD), duration_hours (positive float), and topic (non-empty string). After 3 sessions, asks if user wants to add more.

### 4. Test Data Loader

```python
def load_test_data() -> dict:
    """Generates test data for a single user with 5 study sessions."""
    ...
```

- Generates a single user with realistic data (name, course, target weekly hours)
- Creates 5 sessions with varied dates, durations (0.5-4.0 hours), and topics
- Returns a dictionary containing student info and their sessions
- Skips the manual input flow when test data is loaded

### 5. Pandas Analysis

```python
def analyze_sessions(sessions: list[Session]) -> pd.DataFrame:
    """Stores sessions in DataFrame, computes and prints total hours and average session length."""
    ...
```

- Creates DataFrame from Session objects with columns: `date`, `duration_hours`, `topic`
- Computes `df['duration_hours'].sum()` for total hours
- Computes `df['duration_hours'].mean()` for average session length
- Prints both statistics

### 6. Matplotlib Visualization

```python
def plot_sessions(df: pd.DataFrame):
    """Creates and displays a bar chart of hours per session."""
    ...
```

- Creates a bar chart with session index or date on x-axis and duration_hours on y-axis
- Labels axes ("Session" / "Hours Studied") and adds a title ("Study Sessions Overview")
- Calls `plt.show()`

### 7. Risk Assessment

```python
def check_risk_rule_based(total_hours: float, target_hours: float):
    """Rule-based risk check comparing total vs target hours."""
    ...

def check_risk_svm(total_hours: float, target_hours: float):
    """SVM-based risk check using synthetic training data."""
    ...
```

- Rule-based: Simple comparison of total_hours vs target_weekly_hours
- SVM-based: Builds a synthetic dataset of 20 rows with `hours_per_week` feature and `on_track`/`behind` labels, trains an SVC, prints accuracy, predicts current student status
- The application runs both approaches: rule-based first, then SVM-based

### 8. LangChain Q&A Helper

```python
def langchain_study_tip():
    """Uses LangChain to generate a study tip if OPENAI_API_KEY is available."""
    ...
```

- Checks for `OPENAI_API_KEY` in environment or `.env` file (using `python-dotenv`)
- If available: creates an LLMChain with a prompt template, asks "Give me one study tip to stay consistent.", prints response
- If not available: prints informational skip message
- Wraps entire block in try/except for graceful error handling

### 9. Main Entry Point

```python
def main():
    """Main function orchestrating the full tracker pipeline."""
    ...

if __name__ == "__main__":
    main()
```

- Asks user to choose between manual entry and test data
- Runs the pipeline: collect → analyze → visualize → risk check → optional AI tip

## Data Models

### Student Data

| Attribute | Type | Constraints |
|-----------|------|-------------|
| name | str | Non-empty |
| course | str | Non-empty |
| target_weekly_hours | float | Positive (> 0) |
| __total_hours | float | >= 0, private with property getter/setter |

### Session Data

| Attribute | Type | Constraints |
|-----------|------|-------------|
| date | str | Valid date format (YYYY-MM-DD) |
| duration_hours | float | Positive (> 0) |
| topic | str | Non-empty |

### Pandas DataFrame Schema

| Column | Type | Source |
|--------|------|--------|
| date | str | Session.date |
| duration_hours | float | Session.duration_hours |
| topic | str | Session.topic |

### Test Data Structure

```python
{
    "student": {"name": str, "course": str, "target_weekly_hours": float},
    "sessions": [{"date": str, "duration_hours": float, "topic": str}, ...]
}
```

A single record with 5 sessions for one user.

### SVM Synthetic Dataset

| Feature | Type | Description |
|---------|------|-------------|
| hours_per_week | float | Simulated weekly study hours |
| label | str | "on track" or "behind" |

20 rows generated with a clear decision boundary (e.g., hours >= target → "on track").


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Student attribute preservation

*For any* valid name (non-empty string), course (non-empty string), and target_weekly_hours (positive float), creating a Student object and reading back its attributes (including the private `__total_hours` via the `total_hours` property) should return the original values, with `total_hours` initialized to 0.0.

**Validates: Requirements 1.5, 4.1, 4.4**

### Property 2: Session attribute preservation

*For any* valid date string (YYYY-MM-DD format), duration_hours (positive float), and topic (non-empty string), creating a Session object and reading back its attributes should return the original values.

**Validates: Requirements 2.6, 4.3**

### Property 3: Non-numeric target hours rejection

*For any* string that cannot be parsed as a float, the target weekly hours validation function should reject it. Additionally, for any non-positive number (zero or negative), the validation should also reject it.

**Validates: Requirements 1.2, 1.3**

### Property 4: Invalid date rejection

*For any* string that does not match the YYYY-MM-DD date format or represents an invalid calendar date, the date validation function should reject it.

**Validates: Requirements 2.3, 2.4**

### Property 5: Student summary contains all fields

*For any* Student object with arbitrary name, course, and target_weekly_hours, calling `summary()` should return a string that contains the student's name, course, and a string representation of the target weekly hours.

**Validates: Requirements 4.2, 4.5**

### Property 6: Test data loader invariants

*For any* invocation of the test data loader, the result should contain exactly one user with valid student info (non-empty name, non-empty course, positive target hours), and that user should have between 3 and 5 study sessions (inclusive), each with a valid date, positive duration, and non-empty topic.

**Validates: Requirements 3.2, 3.3**

### Property 7: DataFrame statistics correctness

*For any* non-empty list of Session objects, storing them in a DataFrame and computing total hours and average session length should produce values equal to the simple arithmetic sum and mean of the duration_hours values.

**Validates: Requirements 5.1, 5.2, 5.3**

### Property 8: Rule-based risk assessment correctness

*For any* pair of positive floats (total_hours, target_hours), the rule-based risk checker should return "You might be behind on your goal." when total_hours < target_hours, and "You are on track!" when total_hours >= target_hours.

**Validates: Requirements 7.1, 7.2**

### Property 9: SVM synthetic dataset structure

*For any* invocation of the synthetic dataset generator, the result should contain exactly 20 rows, have an `hours_per_week` numeric feature column, and a `label` column with only the values "on track" or "behind".

**Validates: Requirements 7.4**

## Error Handling

| Scenario | Handling Strategy |
|----------|-------------------|
| Non-numeric input for target weekly hours | Catch `ValueError`, display error message, re-prompt in loop |
| Negative/zero target weekly hours | Check value after parsing, display error message, re-prompt |
| Invalid date format | Attempt `datetime.strptime()` parse, catch `ValueError`, re-prompt |
| Non-numeric/negative session duration | Catch `ValueError` or check value, display error, re-prompt |
| Empty string for name/course/topic | Check `strip()` result, display error, re-prompt |
| Missing OPENAI_API_KEY | Check `os.environ.get()` and dotenv, print skip message, continue |
| LangChain API error | Wrap in try/except, print error message, continue execution |
| Matplotlib display issues | Wrap `plt.show()` in try/except to prevent crash |
| Setting negative total_hours via property | Raise `ValueError` in setter |

All error handling follows the principle of graceful degradation: the application should never crash due to user input or missing optional dependencies.

## Testing Strategy

### Testing Framework

- **Unit tests**: `pytest` for specific examples, edge cases, and error conditions
- **Property-based tests**: `hypothesis` library for universal property verification
- **Minimum iterations**: Each property-based test should run at least 100 examples

### Unit Tests

Unit tests should cover:
- Specific example inputs for Student and Session creation
- Edge cases: empty strings, boundary values (0, negative numbers)
- Error conditions: missing API key behavior, invalid inputs
- Chart creation (verify axes labels and title exist)
- SVM model training produces valid accuracy (0-1 range)
- SVM prediction returns valid label
- Module docstring existence and content

### Property-Based Tests

Each correctness property (Properties 1-9) should be implemented as a separate property-based test using `hypothesis`. Each test must:
- Run a minimum of 100 iterations
- Include a comment tag referencing the design property
- Tag format: **Feature: study-habit-tracker, Property {number}: {property_title}**

Example test structure:
```python
from hypothesis import given, strategies as st, settings

# Feature: study-habit-tracker, Property 1: Student attribute preservation
@settings(max_examples=100)
@given(
    name=st.text(min_size=1),
    course=st.text(min_size=1),
    target=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False)
)
def test_student_attribute_preservation(name, course, target):
    student = Student(name, course, target)
    assert student.name == name
    assert student.course == course
    assert student.target_weekly_hours == target
    assert student.total_hours == 0.0
```

### Test Organization

All tests should be in a separate test file (`test_basic_study_tracker.py`) that imports from the main script. Tests are organized by component:
1. Student class tests (Properties 1, 5)
2. Session class tests (Property 2)
3. Input validation tests (Properties 3, 4)
4. Test data loader tests (Property 6)
5. Pandas analysis tests (Property 7)
6. Risk assessment tests (Properties 8, 9)
7. LangChain helper tests (example-based)
