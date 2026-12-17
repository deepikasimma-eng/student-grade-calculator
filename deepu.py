
import csv
import io
import json
import os
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler

# ==========================================
#       STUDENT GRADE CALCULATOR
# ==========================================

SUBJECTS = [
    "Python",
    "Mathematics",
    "English",
    "Physics",
    "Data Analytics"
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "student.csv")

students = []


# ==========================================
#          CSV SAVE AND LOAD
# ==========================================

def save_students():
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["Roll", "Name"] + SUBJECTS
        )
        writer.writeheader()
        writer.writerows(students)


def load_students():
    global students

    if not os.path.exists(CSV_FILE):
        save_students()
        return

    try:
        with open(CSV_FILE, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for row in reader:
                student = {
                    "Roll": str(row["Roll"]).strip(),
                    "Name": str(row["Name"]).strip()
                }

                for subject in SUBJECTS:
                    student[subject] = int(row[subject])

                students.append(student)

    except (ValueError, KeyError, TypeError):
        print("Existing CSV could not be loaded. Starting with empty records.")
        students = []


# ==========================================
#             CALCULATIONS
# ==========================================

def calculate_total(student):
    return sum(student[subject] for subject in SUBJECTS)


def calculate_average(student):
    return round(calculate_total(student) / len(SUBJECTS), 2)


def calculate_result(student):
    if any(student[subject] < 35 for subject in SUBJECTS):
        return "Fail"
    return "Pass"


def student_details(student):
    total = calculate_total(student)
    average = calculate_average(student)

    return {
        **student,
        "Total": total,
        "Average": average,
        "Percentage": average,
        "Result": calculate_result(student)
    }


# ==========================================
#               CSV IMPORT
# ==========================================

def import_csv_data(csv_text):
    global students

    csv_text = csv_text.lstrip("\ufeff").strip()

    if not csv_text:
        raise ValueError("The CSV file is empty.")

    try:
        dialect = csv.Sniffer().sniff(
            csv_text[:2000],
            delimiters=",;\t"
        )
    except csv.Error:
        dialect = csv.excel

    reader = csv.DictReader(io.StringIO(csv_text), dialect=dialect)

    if not reader.fieldnames:
        raise ValueError("CSV headings are missing.")

    # Normalize column headings
    normalized_headers = {
        heading.strip().lower(): heading
        for heading in reader.fieldnames
        if heading
    }

    # Accepted heading variations
    aliases = {
        "roll": ["roll", "roll number", "roll no", "rollno", "id"],
        "name": ["name", "student name", "student"],
        "python": ["python"],
        "mathematics": ["mathematics", "maths", "math"],
        "english": ["english"],
        "physics": ["physics"],
        "data analytics": [
            "data analytics",
            "dataanalytics",
            "data analysis"
        ]
    }

    column_map = {}

    for standard, variations in aliases.items():
        for heading in variations:
            if heading in normalized_headers:
                column_map[standard] = normalized_headers[heading]
                break

    required = ["roll", "name"] + [
        subject.lower() for subject in SUBJECTS
    ]

    missing = [field for field in required if field not in column_map]

    if missing:
        raise ValueError(
            "Missing CSV columns: " + ", ".join(missing)
            + ". Required columns: Roll, Name, "
            + ", ".join(SUBJECTS)
        )

    existing_rolls = {student["Roll"] for student in students}
    imported = 0
    skipped = 0

    for row in reader:
        try:
            roll = str(row[column_map["roll"]]).strip()
            name = str(row[column_map["name"]]).strip()

            if not roll or not name or roll in existing_rolls:
                skipped += 1
                continue

            student = {
                "Roll": roll,
                "Name": name
            }

            for subject in SUBJECTS:
                value = str(
                    row[column_map[subject.lower()]]
                ).strip()

                mark = int(value)

                if mark < 0 or mark > 100:
                    raise ValueError("Marks must be between 0 and 100.")

                student[subject] = mark

            students.append(student)
            existing_rolls.add(roll)
            imported += 1

        except (ValueError, KeyError, TypeError):
            skipped += 1

    save_students()

    return {
        "imported": imported,
        "skipped": skipped
    }


# ==========================================
#                HTML PAGE
# ==========================================

HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Student Grade Calculator</title>

<style>
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    font-family: Arial, sans-serif;
}

body {
    background: #f1f5f9;
    color: #1e293b;
}

header {
    background: linear-gradient(120deg, #4338ca, #7c3aed);
    color: white;
    padding: 28px;
    text-align: center;
}

header h1 {
    margin-bottom: 8px;
}

.container {
    max-width: 1200px;
    margin: 25px auto;
    padding: 15px;
}

.cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 18px;
    margin-bottom: 25px;
}

.card {
    background: white;
    padding: 22px;
    border-radius: 12px;
    box-shadow: 0 3px 12px #00000012;
}

.card h3 {
    color: #64748b;
    font-size: 15px;
    margin-bottom: 12px;
}

.card h2 {
    color: #4338ca;
    font-size: 30px;
}

.panel {
    background: white;
    padding: 24px;
    border-radius: 12px;
    margin-bottom: 22px;
    box-shadow: 0 3px 12px #00000012;
}

.panel h2 {
    margin-bottom: 18px;
    color: #312e81;
}

input {
    padding: 12px;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    width: 100%;
    margin: 6px 0 12px;
}

button {
    padding: 11px 17px;
    background: #4f46e5;
    color: white;
    border: none;
    border-radius: 7px;
    cursor: pointer;
    margin: 5px 3px;
    font-size: 14px;
}

button:hover {
    background: #3730a3;
}

.secondary {
    background: #0f766e;
}

.danger {
    background: #dc2626;
}

.subjects {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 10px;
}

table {
    width: 100%;
    border-collapse: collapse;
    min-width: 850px;
}

th, td {
    padding: 12px;
    border-bottom: 1px solid #e2e8f0;
    text-align: center;
}

th {
    background: #eef2ff;
    color: #312e81;
}

.table-wrap {
    overflow-x: auto;
}

.result {
    margin-top: 15px;
    padding: 14px;
    background: #eef2ff;
    border-radius: 8px;
    line-height: 1.7;
}

footer {
    text-align: center;
    padding: 22px;
    color: #64748b;
}

@media(max-width: 600px) {
    header {
        padding: 22px 10px;
    }

    .panel {
        padding: 16px;
    }
}
</style>
</head>

<body>

<header>
    <h1>🎓 Student Grade Calculator</h1>
    <p>Smart Academic Performance Dashboard</p>
</header>

<div class="container">

    <div class="cards">
        <div class="card">
            <h3>Total Students</h3>
            <h2 id="totalStudents">0</h2>
        </div>

        <div class="card">
            <h3>Class Average</h3>
            <h2 id="classAverage">0%</h2>
        </div>

        <div class="card">
            <h3>Pass Percentage</h3>
            <h2 id="passPercentage">0%</h2>
        </div>

        <div class="card">
            <h3>Class Topper</h3>
            <h2 id="topperName" style="font-size:22px">-</h2>
        </div>
    </div>


    <div class="panel">
        <h2>➕ Add New Student</h2>

        <input id="roll" placeholder="Enter Roll Number">
        <input id="name" placeholder="Enter Student Name">

        <div class="subjects" id="subjectInputs"></div>

        <button onclick="addStudent()">Add Student</button>
    </div>


    <div class="panel">
        <h2>📁 Import Student CSV</h2>

        <p>Select your student.csv file to import student records.</p>

        <input type="file" id="csvFile" accept=".csv,text/csv">

        <button class="secondary" onclick="importCSV()">
            Import CSV
        </button>

        <p id="importMessage" class="result">
            CSV import status will appear here.
        </p>
    </div>


    <div class="panel">
        <h2>🔍 Individual Student Result</h2>

        <input id="searchRoll" placeholder="Enter Roll Number">

        <button onclick="searchStudent()">Search Student</button>

        <div id="searchResult" class="result">
            Search result will appear here.
        </div>
    </div>


    <div class="panel">
        <h2>🏆 Class Topper</h2>

        <button onclick="findTopper()">Find Topper</button>

        <div id="topperResult" class="result">
            Click the button to find the class topper.
        </div>
    </div>


    <div class="panel">
        <h2>📊 Class Analysis</h2>

        <button onclick="analyzeClass()">Analyze Class</button>

        <div id="analysisResult" class="result">
            Class analysis will appear here.
        </div>
    </div>


    <div class="panel">
        <h2>📋 All Student Records</h2>

        <button onclick="loadStudents()">Refresh Records</button>

        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>Roll</th>
                        <th>Name</th>
                        <th>Python</th>
                        <th>Mathematics</th>
                        <th>English</th>
                        <th>Physics</th>
                        <th>Data Analytics</th>
                        <th>Total</th>
                        <th>Average</th>
                        <th>Result</th>
                        <th>Action</th>
                    </tr>
                </thead>

                <tbody id="studentTable"></tbody>
            </table>
        </div>
    </div>

</div>

<footer>
    Student Grade Calculator | Python + HTML + CSS
</footer>


<script>

const subjects = [
    "Python",
    "Mathematics",
    "English",
    "Physics",
    "Data Analytics"
];

const subjectInputs = document.getElementById("subjectInputs");

subjects.forEach(subject => {
    const safeId = subject.replaceAll(" ", "");

    subjectInputs.innerHTML += `
        <div>
            <label>${subject}</label>
            <input type="number" id="${safeId}"
                   placeholder="Enter marks"
                   min="0" max="100">
        </div>
    `;
});


async function api(url, method = "GET", data = null) {
    const options = { method };

    if (data !== null) {
        options.headers = {"Content-Type": "application/json"};
        options.body = JSON.stringify(data);
    }

    const response = await fetch(url, options);
    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Something went wrong.");
    }

    return result;
}


async function loadStudents() {
    try {
        const data = await api("/api/students");

        const records = data.students;

        document.getElementById("totalStudents").innerText =
            records.length;

        if (records.length > 0) {
            const average = records.reduce(
                (sum, s) => sum + s.Average, 0
            ) / records.length;

            const passed = records.filter(
                s => s.Result === "Pass"
            ).length;

            document.getElementById("classAverage").innerText =
                average.toFixed(2) + "%";

            document.getElementById("passPercentage").innerText =
                ((passed / records.length) * 100).toFixed(2) + "%";

            const topper = [...records].sort(
                (a, b) => b.Total - a.Total
            )[0];

            document.getElementById("topperName").innerText =
                topper.Name;

        } else {
            document.getElementById("classAverage").innerText = "0%";
            document.getElementById("passPercentage").innerText = "0%";
            document.getElementById("topperName").innerText = "-";
        }

        const table = document.getElementById("studentTable");
        table.innerHTML = "";

        records.forEach(s => {
            table.innerHTML += `
                <tr>
                    <td>${escapeHTML(s.Roll)}</td>
                    <td>${escapeHTML(s.Name)}</td>
                    ${subjects.map(sub => `<td>${s[sub]}</td>`).join("")}
                    <td>${s.Total}</td>
                    <td>${s.Average}</td>
                    <td>${s.Result}</td>
                    <td>
                        <button class="danger"
                            onclick="deleteStudent('${encodeURIComponent(s.Roll)}')">
                            Delete
                        </button>
                    </td>
                </tr>
            `;
        });

    } catch (error) {
        alert(error.message);
    }
}


function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}


async function addStudent() {
    try {
        const student = {
            Roll: document.getElementById("roll").value.trim(),
            Name: document.getElementById("name").value.trim()
        };

        for (const subject of subjects) {
            const id = subject.replaceAll(" ", "");
            student[subject] = document.getElementById(id).value;
        }

        await api("/api/add", "POST", student);

        alert("Student added successfully!");

        document.getElementById("roll").value = "";
        document.getElementById("name").value = "";

        subjects.forEach(subject => {
            document.getElementById(
                subject.replaceAll(" ", "")
            ).value = "";
        });

        loadStudents();

    } catch (error) {
        alert(error.message);
    }
}


async function importCSV() {
    const file = document.getElementById("csvFile").files[0];

    if (!file) {
        alert("Please select a CSV file first.");
        return;
    }

    try {
        const csvText = await file.text();

        const result = await api(
            "/api/import",
            "POST",
            {csv_text: csvText}
        );

        document.getElementById("importMessage").innerText =
            "Successfully imported: " + result.imported +
            " | Skipped: " + result.skipped;

        alert("CSV import completed!");

        loadStudents();

    } catch (error) {
        document.getElementById("importMessage").innerText =
            error.message;

        alert(error.message);
    }
}


async function searchStudent() {
    try {
        const roll = document.getElementById("searchRoll").value.trim();

        if (!roll) {
            alert("Enter a roll number.");
            return;
        }

        const result = await api(
            "/api/search?roll=" + encodeURIComponent(roll)
        );

        const s = result.student;

        document.getElementById("searchResult").innerHTML = `
            <h3>${escapeHTML(s.Name)}</h3>
            Roll Number: ${escapeHTML(s.Roll)}<br>
            Total Marks: ${s.Total}<br>
            Average: ${s.Average}%<br>
            Result: ${s.Result}
        `;

    } catch (error) {
        document.getElementById("searchResult").innerText =
            error.message;
    }
}


async function findTopper() {
    try {
        const result = await api("/api/topper");
        const s = result.student;

        document.getElementById("topperResult").innerHTML = `
            🏆 <b>${escapeHTML(s.Name)}</b><br>
            Roll Number: ${escapeHTML(s.Roll)}<br>
            Total Marks: ${s.Total}<br>
            Average: ${s.Average}%<br>
            Result: ${s.Result}
        `;

    } catch (error) {
        document.getElementById("topperResult").innerText =
            error.message;
    }
}


async function analyzeClass() {
    try {
        const result = await api("/api/analysis");

        document.getElementById("analysisResult").innerHTML = `
            Total Students: ${result.total}<br>
            Class Average: ${result.average}%<br>
            Passed Students: ${result.passed}<br>
            Failed Students: ${result.failed}<br>
            Pass Percentage: ${result.pass_percentage}%
        `;

    } catch (error) {
        document.getElementById("analysisResult").innerText =
            error.message;
    }
}


async function deleteStudent(roll) {
    if (!confirm("Are you sure you want to delete this student?")) {
        return;
    }

    try {
        await api(
            "/api/delete",
            "POST",
            {Roll: decodeURIComponent(roll)}
        );

        alert("Student deleted successfully!");
        loadStudents();

    } catch (error) {
        alert(error.message);
    }
}


loadStudents();

</script>

</body>
</html>
"""


# ==========================================
#              SERVER HANDLER
# ==========================================

class StudentHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        self.wfile.write(response)

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        return json.loads(body)

    def do_GET(self):
        from urllib.parse import urlparse, parse_qs

        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/":
            page = HTML.encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()

            self.wfile.write(page)

        elif path == "/api/students":
            records = [student_details(s) for s in students]
            self.send_json({"students": records})

        elif path == "/api/search":
            query = parse_qs(parsed.query)
            roll = query.get("roll", [""])[0]

            for student in students:
                if student["Roll"] == roll:
                    self.send_json({
                        "student": student_details(student)
                    })
                    return

            self.send_json({"error": "Student not found."}, 404)

        elif path == "/api/topper":
            if not students:
                self.send_json({"error": "No student records available."}, 404)
                return

            topper = max(students, key=calculate_total)

            self.send_json({
                "student": student_details(topper)
            })

        elif path == "/api/analysis":
            total = len(students)

            if total == 0:
                self.send_json({
                    "total": 0,
                    "average": 0,
                    "passed": 0,
                    "failed": 0,
                    "pass_percentage": 0
                })
                return

            passed = sum(
                1 for s in students if calculate_result(s) == "Pass"
            )

            average = sum(
                calculate_average(s) for s in students
            ) / total

            self.send_json({
                "total": total,
                "average": round(average, 2),
                "passed": passed,
                "failed": total - passed,
                "pass_percentage": round((passed / total) * 100, 2)
            })

        else:
            self.send_json({"error": "Page not found."}, 404)

    def do_POST(self):

        try:
            data = self.read_json()

            if self.path == "/api/add":

                roll = str(data.get("Roll", "")).strip()
                name = str(data.get("Name", "")).strip()

                if not roll or not name:
                    raise ValueError("Enter Roll Number and Student Name.")

                if any(s["Roll"] == roll for s in students):
                    raise ValueError("This Roll Number already exists.")

                student = {
                    "Roll": roll,
                    "Name": name
                }

                for subject in SUBJECTS:
                    mark = int(data.get(subject, ""))

                    if mark < 0 or mark > 100:
                        raise ValueError(
                            subject + " marks must be between 0 and 100."
                        )

                    student[subject] = mark

                students.append(student)
                save_students()

                self.send_json({"message": "Student added successfully."})

            elif self.path == "/api/import":

                result = import_csv_data(data.get("csv_text", ""))

                self.send_json({
                    "message": "CSV imported successfully.",
                    "imported": result["imported"],
                    "skipped": result["skipped"]
                })

            elif self.path == "/api/delete":

                roll = str(data.get("Roll", "")).strip()

                original_count = len(students)

                students[:] = [
                    s for s in students if s["Roll"] != roll
                ]

                if len(students) == original_count:
                    self.send_json({"error": "Student not found."}, 404)
                    return

                save_students()

                self.send_json({"message": "Student deleted successfully."})

            else:
                self.send_json({"error": "Invalid request."}, 404)

        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            self.send_json({"error": str(error)}, 400)

        except Exception as error:
            self.send_json({"error": "Server error: " + str(error)}, 500)


# ==========================================
#               RUN PROJECT
# ==========================================

if __name__ == "__main__":

    load_students()

    server = HTTPServer(("localhost", 8000), StudentHandler)

    print("======================================")
    print("   STUDENT GRADE CALCULATOR RUNNING")
    print("======================================")
    print("Open: http://localhost:8000")
    print("Press CTRL + C to stop the server.")

    webbrowser.open("http://localhost:8000")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")

    server.server_close()
