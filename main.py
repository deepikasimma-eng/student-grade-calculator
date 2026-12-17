

subjects = ("Python", "Mathematics", "English",
            "Physics", "Data Analytics")
students = {}


def calculate_grade(average):

    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    else:
        return "F"


def calculate_result(marks):

    total = sum(marks)
    average = total / len(marks)
    highest = max(marks)
    lowest = min(marks)

    grade = calculate_grade(average)

    if all(mark >= 40 for mark in marks):
        status = "PASS"
    else:
        status = "FAIL"

    return {
        "total": total,
        "average": average,
        "highest": highest,
        "lowest": lowest,
        "grade": grade,
        "status": status
    }


def add_student():

    try:
        number = int(input("How many students do you want to add? "))

        if number <= 0:
            print("Enter a number greater than zero.")
            return

        for i in range(number):

            print("\nEnter Details of Student", i + 1)

            try:
                roll = int(input("Enter Roll Number: "))

                if roll in students:
                    print("Roll Number Already Exists!")
                    continue

                name = input("Enter Student Name: ").strip()

                if name == "":
                    print("Name cannot be empty!")
                    continue

                marks = []

                for subject in subjects:

                    while True:
                        try:
                            mark = int(input("Enter " + subject + " Marks: "))

                            if 0 <= mark <= 100:
                                marks.append(mark)
                                break
                            else:
                                print("Marks must be between 0 and 100.")

                        except ValueError:
                            print("Please enter numbers only.")

                students[roll] = {
                    "name": name,
                    "marks": marks
                }

                print("Student Added Successfully!")

            except ValueError:
                print("Invalid Roll Number. Skipping this student.")

    except ValueError:
        print("Please enter a valid number.")


def display_student():

    try:
        roll = int(input("Enter Roll Number: "))

        if roll not in students:
            print("Student Not Found!")
            return

        student = students[roll]
        marks = student["marks"]
        result = calculate_result(marks)

        print("\n========== STUDENT RESULT ==========")
        print("Roll Number :", roll)
        print("Name        :", student["name"])

        print("\nSubject-wise Marks:")

        for subject, mark in zip(subjects, marks):
            print(subject, ":", mark)

        print("------------------------------------")
        print("Total Marks :", result["total"], "/ 500")
        print("Average     :", result["average"])
        print("Highest     :", result["highest"])
        print("Lowest      :", result["lowest"])
        print("Grade       :", result["grade"])
        print("Result      :", result["status"])
        print("====================================")

    except ValueError:
        print("Enter a valid roll number.")


def display_all_students():

    if len(students) == 0:
        print("No Student Records Found!")
        return

    print("\n========== ALL STUDENTS ==========")
    print("Roll No | Name | Average | Grade | Status")

    for roll, student in students.items():

        result = calculate_result(student["marks"])

        print(roll, "|", student["name"], "|",
              result["average"], "|",
              result["grade"], "|",
              result["status"])


def class_analysis():

    if len(students) == 0:
        print("No Student Records Found!")
        return

    averages = []
    passed = 0
    failed = 0

    for student in students.values():

        result = calculate_result(student["marks"])
        averages.append(result["average"])

        if result["status"] == "PASS":
            passed += 1
        else:
            failed += 1

    count = len(students)

    class_average = sum(averages) / count
    highest_average = max(averages)
    lowest_average = min(averages)

    pass_percentage = (passed / count) * 100

    print("\n======= CLASS PERFORMANCE =======")
    print("Total Students    :", count)
    print("Class Average     :", round(class_average, 2))
    print("Highest Average   :", highest_average)
    print("Lowest Average    :", lowest_average)
    print("Passed Students   :", passed)
    print("Failed Students   :", failed)
    print("Pass Percentage   :", round(pass_percentage, 2), "%")
    print("=================================")


def find_topper():

    if len(students) == 0:
        print("No Student Records Found!")
        return

    topper_roll = None
    topper_average = -1

    for roll, student in students.items():

        result = calculate_result(student["marks"])

        if result["average"] > topper_average:
            topper_average = result["average"]
            topper_roll = roll

    topper = students[topper_roll]
    result = calculate_result(topper["marks"])

    print("\n========== CLASS TOPPER ==========")
    print("Name    :", topper["name"])
    print("Roll No :", topper_roll)
    print("Average :", result["average"])
    print("Grade   :", result["grade"])
    print("=================================")


def delete_student():

    try:
        roll = int(input("Enter Roll Number to Delete: "))

        if roll in students:
            del students[roll]
            print("Student Deleted Successfully!")
        else:
            print("Student Not Found!")

    except ValueError:
        print("Enter a valid roll number.")


def main():

    while True:

        print("\n========================================")
        print("       STUDENT GRADE CALCULATOR")
        print("========================================")
        print("1. Add Student")
        print("2. Display Student Result")
        print("3. Display All Students")
        print("4. Class Performance Analysis")
        print("5. Find Class Topper")
        print("6. Delete Student")
        print("7. Exit")
        print("========================================")

        try:
            choice = int(input("Enter Your Choice: "))

            if choice == 1:
                add_student()

            elif choice == 2:
                display_student()

            elif choice == 3:
                display_all_students()

            elif choice == 4:
                class_analysis()

            elif choice == 5:
                find_topper()

            elif choice == 6:
                delete_student()

            elif choice == 7:
                print("Thank You for Using Student Grade Calculator!")
                break

            else:
                print("Invalid Choice! Select 1 to 7.")

        except ValueError:
            print("Please Enter Numbers Only!")


main()

