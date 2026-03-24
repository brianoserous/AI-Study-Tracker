"""Property-based tests for Student and Session classes in the Study Habit Tracker."""

from datetime import datetime
from hypothesis import given, strategies as st, settings
from basic_study_tracker import Student, Session


# Feature: study-habit-tracker, Property 1: Student attribute preservation
@settings(max_examples=100)
@given(
    name=st.text(min_size=1),
    course=st.text(min_size=1),
    target=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False),
)
def test_student_attribute_preservation(name, course, target):
    """For any valid name, course, and target_weekly_hours, creating a Student
    and reading back attributes returns original values with total_hours
    initialized to 0.0.

    **Validates: Requirements 1.5, 4.1, 4.4**
    """
    student = Student(name, course, target)
    assert student.name == name
    assert student.course == course
    assert student.target_weekly_hours == target
    assert student.total_hours == 0.0


# Feature: study-habit-tracker, Property 2: Session attribute preservation
@settings(max_examples=100)
@given(
    date=st.dates().map(lambda d: d.strftime("%Y-%m-%d")),
    duration=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False),
    topic=st.text(min_size=1),
)
def test_session_attribute_preservation(date, duration, topic):
    """For any valid date, duration_hours, and topic, creating a Session
    and reading back attributes returns original values.

    **Validates: Requirements 2.6, 4.3**
    """
    session = Session(date, duration, topic)
    assert session.date == date
    assert session.duration_hours == duration
    assert session.topic == topic


# Feature: study-habit-tracker, Property 5: Student summary contains all fields
@settings(max_examples=100)
@given(
    name=st.text(min_size=1),
    course=st.text(min_size=1),
    target=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False),
)
def test_student_summary_contains_all_fields(name, course, target):
    """For any Student, summary() returns a string containing name, course,
    and target weekly hours.

    **Validates: Requirements 4.2, 4.5**
    """
    student = Student(name, course, target)
    result = student.summary()
    assert name in result
    assert course in result
    assert str(target) in result


# --- Unit tests for get_student_info() ---
from unittest.mock import patch
from basic_study_tracker import get_student_info


class TestGetStudentInfo:
    """Unit tests for the get_student_info() function."""

    @patch("builtins.input", side_effect=["Alice", "Math 101", "10"])
    def test_valid_input_returns_student(self, mock_input):
        student = get_student_info()
        assert student.name == "Alice"
        assert student.course == "Math 101"
        assert student.target_weekly_hours == 10.0

    @patch("builtins.input", side_effect=["Bob", "CS 200", "5.5"])
    def test_float_target_hours(self, mock_input):
        student = get_student_info()
        assert student.target_weekly_hours == 5.5

    @patch("builtins.input", side_effect=["", "Alice", "Math", "10"])
    @patch("builtins.print")
    def test_empty_name_reprompts(self, mock_print, mock_input):
        student = get_student_info()
        mock_print.assert_any_call("Error: Name cannot be empty.")
        assert student.name == "Alice"

    @patch("builtins.input", side_effect=["Alice", "", "Math", "10"])
    @patch("builtins.print")
    def test_empty_course_reprompts(self, mock_print, mock_input):
        student = get_student_info()
        mock_print.assert_any_call("Error: Course cannot be empty.")
        assert student.course == "Math"

    @patch("builtins.input", side_effect=["Alice", "Math", "abc", "10"])
    @patch("builtins.print")
    def test_non_numeric_hours_reprompts(self, mock_print, mock_input):
        student = get_student_info()
        mock_print.assert_any_call("Error: Target weekly hours must be a positive number.")
        assert student.target_weekly_hours == 10.0

    @patch("builtins.input", side_effect=["Alice", "Math", "-5", "10"])
    @patch("builtins.print")
    def test_negative_hours_reprompts(self, mock_print, mock_input):
        student = get_student_info()
        mock_print.assert_any_call("Error: Target weekly hours must be a positive number.")
        assert student.target_weekly_hours == 10.0

    @patch("builtins.input", side_effect=["Alice", "Math", "0", "10"])
    @patch("builtins.print")
    def test_zero_hours_reprompts(self, mock_print, mock_input):
        student = get_student_info()
        mock_print.assert_any_call("Error: Target weekly hours must be a positive number.")
        assert student.target_weekly_hours == 10.0

    @patch("builtins.input", side_effect=["Alice", "Math", "", "not", "-1", "0", "7"])
    @patch("builtins.print")
    def test_multiple_invalid_hours_before_valid(self, mock_print, mock_input):
        student = get_student_info()
        assert student.target_weekly_hours == 7.0


# --- Property-based tests for input validation ---
import math
import pytest
from basic_study_tracker import validate_positive_float, validate_date


# Feature: study-habit-tracker, Property 3: Non-numeric target hours rejection
@settings(max_examples=100)
@given(
    value=st.text().filter(
        lambda s: _cannot_parse_as_positive_float(s)
    ),
)
def test_non_numeric_strings_rejected_by_validate_positive_float(value):
    """For any string that cannot be parsed as a positive float,
    validate_positive_float raises ValueError.

    **Validates: Requirements 1.2, 1.3**
    """
    with pytest.raises(ValueError):
        validate_positive_float(value)


# Feature: study-habit-tracker, Property 3: Non-numeric target hours rejection (non-positive numbers)
@settings(max_examples=100)
@given(
    value=st.one_of(
        st.floats(max_value=0.0, allow_infinity=True),
        st.just(float("nan")),
        st.just(float("inf")),
    ),
)
def test_non_positive_numbers_rejected_by_validate_positive_float(value):
    """For any non-positive number (zero, negative, NaN),
    validate_positive_float raises ValueError when given as a string.

    **Validates: Requirements 1.2, 1.3**
    """
    with pytest.raises(ValueError):
        validate_positive_float(str(value))


def _cannot_parse_as_positive_float(s: str) -> bool:
    """Return True if s cannot be parsed as a positive float."""
    try:
        v = float(s)
    except (ValueError, TypeError):
        return True
    if math.isnan(v) or v <= 0:
        return True
    return False


# Feature: study-habit-tracker, Property 4: Invalid date rejection
@settings(max_examples=100)
@given(
    value=st.text().filter(lambda s: not _is_valid_yyyy_mm_dd(s)),
)
def test_invalid_date_strings_rejected_by_validate_date(value):
    """For any string that does not match YYYY-MM-DD or represents an
    invalid calendar date, validate_date raises ValueError.

    **Validates: Requirements 2.3, 2.4**
    """
    with pytest.raises(ValueError):
        validate_date(value)


def _is_valid_yyyy_mm_dd(s: str) -> bool:
    """Return True if s is a valid YYYY-MM-DD calendar date."""
    from datetime import datetime as dt
    try:
        dt.strptime(s, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


# --- Property-based test for test data loader ---
from basic_study_tracker import load_test_data


# Feature: study-habit-tracker, Property 6: Test data loader invariants
@settings(max_examples=100)
@given(st.just(None))
def test_load_test_data_invariants(_):
    """For any invocation of the test data loader, the result should contain
    exactly one user with valid student info (non-empty name, non-empty course,
    positive target hours), and between 3 and 5 study sessions with valid fields.

    **Validates: Requirements 3.2, 3.3**
    """
    data = load_test_data()

    # Validate top-level keys
    assert "student" in data
    assert "sessions" in data

    # Validate student info
    student = data["student"]
    assert isinstance(student["name"], str) and len(student["name"].strip()) > 0
    assert isinstance(student["course"], str) and len(student["course"].strip()) > 0
    assert isinstance(student["target_weekly_hours"], (int, float))
    assert student["target_weekly_hours"] > 0

    # Validate sessions count (between 3 and 5 inclusive)
    sessions = data["sessions"]
    assert 3 <= len(sessions) <= 5

    # Validate each session
    for session in sessions:
        # Valid date in YYYY-MM-DD format
        assert isinstance(session["date"], str)
        datetime.strptime(session["date"], "%Y-%m-%d")

        # Positive duration
        assert isinstance(session["duration_hours"], (int, float))
        assert session["duration_hours"] > 0

        # Non-empty topic
        assert isinstance(session["topic"], str) and len(session["topic"].strip()) > 0


# --- Property-based test for DataFrame statistics ---
from basic_study_tracker import analyze_sessions


# Feature: study-habit-tracker, Property 7: DataFrame statistics correctness
@settings(max_examples=100)
@given(
    sessions=st.lists(
        st.builds(
            Session,
            date=st.dates().map(lambda d: d.strftime("%Y-%m-%d")),
            duration_hours=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False),
            topic=st.text(min_size=1),
        ),
        min_size=1,
    ),
)
def test_dataframe_statistics_correctness(sessions):
    """For any non-empty list of Sessions, total and average from DataFrame
    match simple arithmetic sum and mean.

    **Validates: Requirements 5.1, 5.2, 5.3**
    """
    df = analyze_sessions(sessions)

    expected_total = sum(s.duration_hours for s in sessions)
    expected_mean = expected_total / len(sessions)

    assert df["duration_hours"].sum() == pytest.approx(expected_total)
    assert df["duration_hours"].mean() == pytest.approx(expected_mean)


# --- Property-based test for rule-based risk assessment ---
from basic_study_tracker import check_risk_rule_based


# Feature: study-habit-tracker, Property 8: Rule-based risk assessment correctness
@settings(max_examples=100)
@given(
    total_hours=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False),
    target_hours=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False),
)
def test_rule_based_risk_assessment_correctness(total_hours, target_hours):
    """For any positive total_hours and target_hours, the rule-based risk checker
    returns the correct message based on the comparison result.

    **Validates: Requirements 7.1, 7.2**
    """
    result = check_risk_rule_based(total_hours, target_hours)
    if total_hours < target_hours:
        assert result == "You might be behind on your goal."
    else:
        assert result == "You are on track!"


# --- Property-based test for SVM synthetic dataset ---
import pandas as pd
from basic_study_tracker import build_svm_dataset


# Feature: study-habit-tracker, Property 9: SVM synthetic dataset structure
@settings(max_examples=100)
@given(
    target_hours=st.floats(min_value=0.01, max_value=1000.0, allow_nan=False),
)
def test_svm_synthetic_dataset_structure(target_hours):
    """For any invocation, the synthetic dataset has exactly 20 rows,
    an hours_per_week numeric column, and a label column with only
    "on track" or "behind" values.

    **Validates: Requirements 7.4**
    """
    df = build_svm_dataset(target_hours)

    # Exactly 20 rows
    assert len(df) == 20

    # hours_per_week column exists and is numeric
    assert "hours_per_week" in df.columns
    assert pd.api.types.is_numeric_dtype(df["hours_per_week"])

    # label column exists and contains only valid values
    assert "label" in df.columns
    assert set(df["label"].unique()).issubset({"on track", "behind"})
