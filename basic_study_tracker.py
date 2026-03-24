"""
Study Habit Tracker
===================

Run with: python basic_study_tracker.py

This application helps students monitor their study habits by collecting study
session data, analyzing it with Pandas, and visualizing progress with Matplotlib.
It includes both rule-based and SVM-b2ased risk assessment to determine if you are
on track with your study go2als, and can optionally provide AI-powered study tips.

The LangChain Q&A feature is optional and requires an OPENAI_API_KEY environment
variable (or set in a .env file).
"""

import os
os.environ.setdefault("LANGCHAIN_TRACING_V2", "false")
from datetime import datetime

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.svm import SVC


def validate_positive_float(value_str: str) -> float:
    """Parse a string to a positive float.

    Raises ValueError if the string is not a valid number or if the value is
    zero, negative, NaN, or infinite.
    """
    import math

    try:
        value = float(value_str)
    except (ValueError, TypeError):
        raise ValueError("Please enter a valid number.")
    if math.isnan(value) or math.isinf(value):
        raise ValueError("Please enter a valid number.")
    if value <= 0:
        raise ValueError("Value must be a positive number.")
    return value


def validate_date(date_str: str) -> str:
    """Validate that a string is a valid YYYY-MM-DD calendar date.

    Raises ValueError if the format is wrong or the date is not a real
    calendar date.  Returns the date string unchanged when valid.
    """
    if not isinstance(date_str, str):
        raise ValueError("Date must be a string.")
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Invalid date format. Please use YYYY-MM-DD.")
    return date_str


class Student:
    """Represents a student with study goal information."""

    def __init__(self, name: str, course: str, target_weekly_hours: float):
        self.name = name
        self.course = course
        self.target_weekly_hours = target_weekly_hours
        self.__total_hours = 0.0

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


class Session:
    """Represents a single study session."""

    def __init__(self, date: str, duration_hours: float, topic: str):
        self.date = date
        self.duration_hours = duration_hours
        self.topic = topic


def get_student_info() -> Student:
    """Prompts user for name, course, target weekly hours with validation."""
    name = ""
    while not name:
        name = input("Enter your name: ").strip()
        if not name:
            print("Error: Name cannot be empty.")

    course = ""
    while not course:
        course = input("Enter your course: ").strip()
        if not course:
            print("Error: Course cannot be empty.")

    target_weekly_hours = None
    while target_weekly_hours is None:
        raw = input("Enter your target weekly study hours: ")
        try:
            target_weekly_hours = validate_positive_float(raw)
        except ValueError:
            print("Error: Target weekly hours must be a positive number.")
            target_weekly_hours = None

    return Student(name, course, target_weekly_hours)


def get_sessions() -> list[Session]:
    """Prompts user for 3-5 study sessions with validation."""
    sessions: list[Session] = []
    min_sessions = 3
    max_sessions = 5

    for i in range(1, max_sessions + 1):
        print(f"\n--- Session {i} ---")

        # Validate date
        date_str = None
        while date_str is None:
            raw = input("Enter date (YYYY-MM-DD): ").strip()
            try:
                date_str = validate_date(raw)
            except ValueError:
                print("Error: Invalid date format. Please use YYYY-MM-DD.")

        # Validate duration
        duration = None
        while duration is None:
            raw = input("Enter duration in hours: ")
            try:
                duration = validate_positive_float(raw)
            except ValueError:
                print("Error: Duration must be a positive number.")

        # Validate topic
        topic = ""
        while not topic:
            topic = input("Enter topic: ").strip()
            if not topic:
                print("Error: Topic cannot be empty.")

        sessions.append(Session(date_str, duration, topic))

        # After 3 sessions, offer to stop
        if i >= min_sessions and i < max_sessions:
            more = input("Add another session? (y/n): ").strip().lower()
            if more != "y":
                break

    return sessions


import random

_TEST_USERS = [
    {
        "student": {"name": "Alice Johnson", "course": "Computer Science 101", "target_weekly_hours": 10.0},
        "sessions": [
            {"date": "2025-01-06", "duration_hours": 2.0, "topic": "Python Basics"},
            {"date": "2025-01-07", "duration_hours": 1.5, "topic": "Data Structures"},
            {"date": "2025-01-08", "duration_hours": 3.0, "topic": "Algorithms"},
            {"date": "2025-01-09", "duration_hours": 0.5, "topic": "Database Design"},
            {"date": "2025-01-10", "duration_hours": 4.0, "topic": "Web Development"},
        ],
    },
    {
        "student": {"name": "Bob Martinez", "course": "Data Science 200", "target_weekly_hours": 12.0},
        "sessions": [
            {"date": "2025-02-03", "duration_hours": 3.0, "topic": "Statistics Review"},
            {"date": "2025-02-04", "duration_hours": 2.5, "topic": "Linear Regression"},
            {"date": "2025-02-05", "duration_hours": 1.0, "topic": "Pandas DataFrames"},
            {"date": "2025-02-06", "duration_hours": 2.0, "topic": "Data Cleaning"},
        ],
    },
    {
        "student": {"name": "Carol Chen", "course": "Mathematics 150", "target_weekly_hours": 8.0},
        "sessions": [
            {"date": "2025-03-10", "duration_hours": 1.5, "topic": "Calculus Integration"},
            {"date": "2025-03-11", "duration_hours": 2.0, "topic": "Linear Algebra"},
            {"date": "2025-03-12", "duration_hours": 1.0, "topic": "Probability Theory"},
        ],
    },
]


def load_test_data() -> dict:
    """Randomly selects and returns test data for one user.

    Returns a dictionary containing student info and their sessions (3-5),
    allowing the user to skip manual data entry. A different user may be
    selected each time the application is run.
    """
    data = random.choice(_TEST_USERS)
    print(f"Randomly selected test user: {data['student']['name']}")
    return data


def analyze_sessions(sessions: list[Session]) -> pd.DataFrame:
    """Stores sessions in a DataFrame, computes and prints total hours and average session length.

    Returns the DataFrame for use by visualization.
    """
    df = pd.DataFrame(
        [{"date": s.date, "duration_hours": s.duration_hours, "topic": s.topic} for s in sessions]
    )
    total_hours = df["duration_hours"].sum()
    avg_length = df["duration_hours"].mean()
    print(f"Total hours studied: {total_hours:.2f}")
    print(f"Average session length: {avg_length:.2f} hours")
    return df


def plot_sessions(df: pd.DataFrame):
    """Creates and displays a bar chart of hours per session."""
    plt.figure()
    plt.bar(range(len(df)), df["duration_hours"])
    plt.xlabel("Session")
    plt.ylabel("Hours Studied")
    plt.title("Study Sessions Overview")
    try:
        plt.savefig("study_sessions.png")
        print("Chart saved to study_sessions.png")
    except Exception:
        pass
    try:
        plt.show()
    except Exception:
        pass
    finally:
        plt.close("all")


def check_risk_rule_based(total_hours: float, target_hours: float) -> str:
    """Rule-based risk check comparing total vs target hours."""
    if total_hours < target_hours:
        return "You might be behind on your goal."
    return "You are on track!"


def build_svm_dataset(target_hours: float) -> pd.DataFrame:
    """Build a synthetic dataset for SVM training.

    Returns a DataFrame with 20 rows, an 'hours_per_week' numeric column,
    and a 'label' column containing only "on track" or "behind".
    """
    np.random.seed(42)
    hours_per_week = np.random.uniform(0, target_hours * 2, 20)
    labels = np.array(["on track" if h >= target_hours else "behind" for h in hours_per_week])
    return pd.DataFrame({"hours_per_week": hours_per_week, "label": labels})


def check_risk_svm(total_hours: float, target_hours: float):
    """SVM-based risk check using synthetic training data."""
    df = build_svm_dataset(target_hours)

    # Train SVC model
    X_train = df["hours_per_week"].values.reshape(-1, 1)
    model = SVC(kernel="linear")
    model.fit(X_train, df["label"].values)

    # Print accuracy on training data
    predictions = model.predict(X_train)
    acc = accuracy_score(df["label"].values, predictions)
    print(f"SVM Accuracy: {acc:.2f}")

    # Predict current student status
    prediction = model.predict([[total_hours]])[0]
    print(f"SVM Prediction: {prediction}")


def langchain_study_tip():
    """Uses LangChain to generate a study tip if OPENAI_API_KEY is available."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except Exception:
        pass

    try:
        from langchain.chains import LLMChain
        from langchain.prompts import PromptTemplate
        from langchain_openai import OpenAI
    except Exception:
        print("Skipping LangChain Q&A: langchain is not installed.")
        return

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Skipping LangChain Q&A: OPENAI_API_KEY not found.")
        return

    try:
        prompt = PromptTemplate(
            input_variables=["question"],
            template="{question}",
        )
        llm = OpenAI(openai_api_key=api_key)
        chain = LLMChain(llm=llm, prompt=prompt)
        response = chain.run("Give me one study tip to stay consistent.")
        print(f"Study Tip: {response}")
    except ConnectionRefusedError:
        print("Skipping LangChain Q&A: could not connect to OpenAI API.")
    except Exception as e:
        print(f"LangChain error: {e}")


def main():
    """Main function orchestrating the full tracker pipeline."""
    print("=== Study Habit Tracker ===\n")
    print("Choose an option:")
    print("1. Enter data manually")
    print("2. Load test data")

    choice = input("\nYour choice (1 or 2): ").strip()

    if choice == "2":
        data = load_test_data()
        student = Student(
            data["student"]["name"],
            data["student"]["course"],
            data["student"]["target_weekly_hours"],
        )
        sessions = [
            Session(s["date"], s["duration_hours"], s["topic"])
            for s in data["sessions"]
        ]
        print("Test data loaded.\n")
    else:
        student = get_student_info()
        sessions = get_sessions()

    print(f"\n{student.summary()}\n")

    df = analyze_sessions(sessions)
    total_hours = df["duration_hours"].sum()

    plot_sessions(df)

    print(f"\n--- Rule-Based Risk Assessment ---")
    result = check_risk_rule_based(total_hours, student.target_weekly_hours)
    print(result)

    print(f"\n--- SVM-Based Risk Assessment ---")
    check_risk_svm(total_hours, student.target_weekly_hours)

    print(f"\n--- LangChain Study Tip ---")
    langchain_study_tip()


if __name__ == "__main__":
    main()
