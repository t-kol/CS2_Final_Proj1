from PyQt6.QtWidgets import *
from gui import *
import statistics
import csv
import os
import sys
import subprocess

class Logic(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.submit_button.clicked.connect(lambda: self.submit())
        self.clear_button.clicked.connect(lambda : self.clear())
        self.input_num_attempts.textChanged.connect(lambda: self.update_boxes())
        self.grades_button.clicked.connect(lambda: self.access_gradebook())

        inputs = [self.score_input_2, self.score_input_3, self.score_input_4]
        labels = [self.score_label_2, self.score_label_3, self.score_label_4]

        for i in range(3):
            inputs[i].setVisible(False)
            labels[i].setVisible(False)

    def submit(self) -> None:
        """
        Takes in all inputs from the GUI and validates them to produce an output reading to the user and then
        writes them to a CSV file
        :return: None
        """
        # Gathering the student and exam name
        student_name, exam_name = "", ""
        students = []
        try:
            if self.input_student_name.text() == "" or self.input_exam_name.text() == "":
                raise ValueError
            else:
                student_name = self.input_student_name.text()
                exam_name = self.input_exam_name.text()
        except ValueError:
            self.user_instructions.setText("Please include a valid student name and exam name.")
            self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            return

        # Gathering the score data to find mean, median, quartiles, low, and high
        try:
            inputs = [self.score_input_1, self.score_input_2, self.score_input_3, self.score_input_4]
            for i in range(len(inputs)):
                score = inputs[i].text().strip()
                if score == "":
                    continue
                score = int(score)
                if not 0 <= score <= 100:
                    raise ValueError
                students.append(score)

            if not students:
                raise ValueError

        except ValueError:
            self.user_instructions.setText("Please include valid scores (0 - 100).")
            self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            return

        # Validates inputs and provides some statistics
        try:
            num_attempts = int(self.input_num_attempts.text().strip())
            if num_attempts <= 0 or num_attempts != len(students):
                raise ValueError

            if len(students) > 1:
                mean = float(statistics.mean(students))
                quartiles = statistics.quantiles(students, n=4, method="inclusive")
                median = quartiles[1]
            else:
                mean = students[0]
                median = students[0]
            highest = max(students)
            lowest = min(students)

            # Generating text for output
            output_text = f'Student: {student_name}\nExam: {exam_name}\nAttempts: {num_attempts}\n'
            for i in range(len(students)):
                letter_grade = self.grade_calculation(students[i])
                output_text += f'\nAttempt {i + 1}: {students[i]} --> {letter_grade}'
            output_text += f'\n-----------------------------------------'
            if len(students) > 1:
                output_text += f'\nAverage grade is ' + "{:.2f}".format(mean) + ", a grade of " + self.grade_calculation(mean)
                if len(students) > 2:
                    output_text += f'\nLow: {lowest}, Median: {median}, High: {highest}'
            self.score_browser.setText(output_text)
            self.user_instructions.setText('Score distribution calculations successful!')
            self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

            # Adds None value to nonexistent test scores
            while len(students) < len(inputs):
                students.append(None)

            # Writes to CSV file
            file_exists = os.path.isfile("gradebook.csv")
            with open("gradebook.csv", "a", newline='') as scoresCSV:
                headers = ['Student Name', 'Exam Name', 'Number of Attempts', 'Score 1', 'Score 2', 'Score 3',
                           'Score 4','Average Grade']
                write = csv.DictWriter(scoresCSV, headers)
                if not file_exists:
                    write.writeheader()
                write.writerow({'Student Name': student_name, 'Exam Name': exam_name, 'Number of Attempts': num_attempts,
                                'Score 1': students[0], 'Score 2': students[1], 'Score 3': students[2],
                                'Score 4': students[3],'Average Grade': mean})

        except (TypeError, UnboundLocalError):
            self.user_instructions.setText("Please include a valid number of attempts.")
            self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        except ValueError:
            self.user_instructions.setText("Please input all scores.")
            self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

    def clear(self) -> None:
        """
        Removes all user inputs and restores the GUI to the default state
        :return: None
        """
        self.input_student_name.clear()
        self.input_exam_name.clear()
        self.score_browser.clear()
        self.input_num_attempts.clear()
        self.score_input_1.clear()
        self.score_input_2.clear()
        self.score_input_3.clear()
        self.score_input_4.clear()
        self.user_instructions.setText("Please input the proper number of attempts for the exam and ensure that the score is between 0 and 100.")
        self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

    def grade_calculation(self, grade) -> str:
        """
        Uses a predetermined scale to return the grade value achieved
        :param grade: int
        :return: str
        """
        if grade >= 90:
            return 'A'
        elif grade >= 80:
            return 'B'
        elif grade >= 70:
            return 'C'
        elif grade >= 65:
            return 'D'
        else:
            return 'F'

    # Claude AI showed me that I can update their visibility status to achieve the minimum requirements
    def update_boxes(self):
        """
        Sets default save state of boxes and updates them based on num_attempts
        :return: None
        """
        # Updating the score labels and inputs to default state of only first input and label visible
        inputs = [self.score_input_2, self.score_input_3, self.score_input_4]
        labels = [self.score_label_2, self.score_label_3, self.score_label_4]
        for i in range(3):
            inputs[i].setVisible(False)
            labels[i].setVisible(False)

        # Ensures that the number of attempts entered is valid
        try:
            num_boxes = int(self.input_num_attempts.text())
            if num_boxes <= 0 or num_boxes > 4:
                raise ValueError
            self.user_instructions.setText("Please input the proper number of attempts for the exam and "
                                           "ensure that the score is between 0 and 100.")
            self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        except (ValueError, TypeError):
            num_boxes = 0
            self.user_instructions.setText("Please include a valid number of attempts.")
            self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        # Uses number of attempts to show that many boxes, subtracting 1 to account for accessing objects in the list
        num_boxes -= 1
        for i in range(num_boxes):
            inputs[i].setVisible(True)
            labels[i].setVisible(True)

    # Used Claude AI to help with the generation of this function, couldn't figure out how to access files
    # It provided me with the correct packages and helped me work through the syntax
    def access_gradebook(self) -> None:
        """
        Opens the file used to store grades ('gradebook.csv')
        """
        path = "gradebook.csv"
        if not os.path.exists(path):
            self.user_instructions.setText("No gradebook found. Submit a score first.")
            self.user_instructions.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            return
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])

