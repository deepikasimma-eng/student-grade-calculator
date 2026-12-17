import json
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote

students = {}

SUBJECTS = [
    "Python", "Mathematics", "English",
    "Physics", "Data Analytics"
]

HTML = r"""
<!DOCTYPE html>
<html>
<head>
<title>Student Grade Calculator</title>

<style>
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: Arial, sans-serif;
    background: #eef1ff;
    color: #25264b;
}

header {
    background: linear-gradient(120deg, #25245e, #7259d9);
    color: white;
    text-align: center;
    padding: 35px 15px;
}

header h1 {
    font-size: 30px;
    margin-bottom: 10px;
}

header p {
    color: #e5e0ff;
}

.container {
    max-width: 1100px;
    width: 94%;
    margin: 25px auto;
}

.stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
    margin-bottom: 22px;
}

.card, .panel {
    background: white;
    padding: 22px;
    border-radius: 14px;
    box-shadow: 0 5px 18px #25245e12;
}

.card {
    text-align: center;
    border-bottom: 4px solid #7159d5;
}

.card h3 {
    color: #777894;
    font-size: 15px;
}

.card p {
    font-size: 29px;
    color: #5b48bf;
    font-weight: bold;
    margin-top: 12px;
}

.panel {
    margin-bottom: 22px;
}

h2 {
    color: #38356f;
    margin-bottom: 18px;
}

input {
    width: 100%;
    padding: 12px;
    margin: 7px 0;
    border: 1px solid #d8d8eb;
    border-radius: 8px;
    font-size: 14px;
}

input:focus {
    outline: 2px solid #a69aff;
}

.marks {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    margin: 8px 0;
}

button {
    background: #5d4bc4;
    color: white;
    padding: 11px 18px;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    margin-top: 10px;
    font-weight: bold;
}

button:hover {
    background: #372b91;
}

.delete {
    background: #e34c65;
    margin: 0;
    padding: 8px 12px;
}

#message {
    margin-top: 12px;
    font-weight: bold;
}

.output {
    margin-top: 15px;
    line-height: 2;
    background: #f5f3ff;
    padding: 15px;
    border-radius: 10px;
}

.table-wrap {
    overflow-x: auto;
}

table {
    width: 100%;
    min-width: 650px;
    border-collapse: collapse;
    margin-top: 15px;
}

th {
    background: #5143a9;
    color: white;
}

th, td {
    padding: 13px 9px;
    text-align: center;
    border-bottom: 1px solid #e5e5ef;
}

tr:nth-child(even) {
    background: #f5f4ff;
}

.pass {
    color: #15945b;
    font-weight: bold;
}

.fail {
    color: #d83d51;
    font-weight: bold;
}

.analysis-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
}

.analysis-grid p {
    background: #f0eeff;
    padding: 13px;
    border-radius: 8px;
}

.bar {
    height: 15px;
    background: #e3e0f7;
    border-radius: 20px;
    overflow: hidden;
    margin-top: 12px;
}

.bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #6553c8, #9d83ff);
}

footer {
    background: #25245e;
    color: white;
    text-align: center;
    padding: 20px;
}

@media(max-width: 650px) {
    .stats, .marks, .analysis-grid {
        grid-template-columns: 1fr;
    }

    header h1 {
        font-size: 23px;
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

    <section class="stats">
        <div class="card">
            <h3>Total Students</h3>
            <p id="total">0</p>
        </div>

        <div class="card">
            <h3>Class Average</h3>
            <p id="average">0</p>
        </div>

        <div class="card">
            <h3>Pass Percentage</h3>
            <p id="passrate">0%</p>
        </div>
    </section>

    <section class="panel">
        <h2>➕ Add New Student</h2>

        <form id="studentForm">
            <input id="roll" placeholder="Enter Roll Number" required>
            <input id="name" placeholder="Enter Student Name" required>

            <div class="marks">
                <input id="Python" type="number" min="0" max="100" placeholder="Python Marks" required>
                <input id="Mathematics" type="number" min="0" max="100" placeholder="Mathematics Marks" required>
                <input id="English" type="number" min="0" max="100" placeholder="English Marks" required>
                <input id="Physics" type="number" min="0" max="100" placeholder="Physics Marks" required>
                <input id="Data Analytics" type="number" min="0" max="100" placeholder="Data Analytics Marks" required>
            </div>

            <button type="submit">Add Student</button>
        </form>

        <p id="message"></p>
    </section>

    <section class="panel">
        <h2>🔍 Individual Student Result</h2>
        <input id="searchRoll" placeholder="Enter Roll Number">
        <button onclick="searchStudent()">Search Result</button>
        <div id="studentResult"></div>
    </section>

    <section class="panel">
        <h2>🏆 Class Topper</h2>
        <button onclick="showTopper()">Find Topper</button>
        <div id="topper"></div>
    </section>

    <section class="panel">
        <h2>📊 Class Analysis</h2>
        <button onclick="showAnalysis()">Analyze Class</button>
        <div id="analysis"></div>
    </section>

    <section class="panel">
        <h2>📋 All Student Records</h2>
        <button onclick="loadStudents()">Refresh Records</button>

        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>Roll No.</th>
                        <th>Name</th>
                        <th>Total</th>
                        <th>Average</th>
                        <th>Grade</th>
                        <th>Result</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody id="records"></tbody>
            </table>
        </div>
    </section>

</div>

<footer>
    ✨ Student Grade Calculator | Academic Dashboard
</footer>

<script>
async function api(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Something went wrong");
    }

    return data;
}

function safe(value) {
    return String(value).replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[c]);
}

function message(text, error = false) {
    const el = document.getElementById("message");
    el.textContent = text;
    el.style.color = error ? "#d83d51" : "#15945b";
}

document.getElementById("studentForm").addEventListener("submit",
async function(event) {
    event.preventDefault();

    const marks = {};

    ["Python", "Mathematics", "English",
     "Physics", "Data Analytics"].forEach(subject => {
        marks[subject] = Number(
            document.getElementById(subject).value
        );
    });

    try {
        const data = await api("/api/students", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                roll: document.getElementById("roll").value,
                name: document.getElementById("name").value,
                marks: marks
            })
        });

        message(data.message);
        this.reset();
        loadStudents();

    } catch(error) {
        message(error.message, true);
    }
});

async function loadStudents() {
    try {
        const data = await api("/api/students");

        document.getElementById("records").innerHTML =
            data.map(s => `
                <tr>
                    <td>${safe(s.roll)}</td>
                    <td>${safe(s.name)}</td>
                    <td>${s.total}</td>
                    <td>${s.average}%</td>
                    <td>${s.grade}</td>
                    <td class="${s.result === "PASS" ? "pass" : "fail"}">${s.result}</td>
                    <td>
                        <button class="delete"
                        onclick="deleteStudent('${encodeURIComponent(s.roll)}')">
                        Delete
                        </button>
                    </td>
                </tr>
            `).join("");

        document.getElementById("total").textContent = data.length;

        if (data.length > 0) {
            const avg = data.reduce((sum, s) => sum + s.average, 0) / data.length;
            const passed = data.filter(s => s.result === "PASS").length;

            document.getElementById("average").textContent = avg.toFixed(2);
            document.getElementById("passrate").textContent =
                (passed / data.length * 100).toFixed(1) + "%";
        } else {
            document.getElementById("average").textContent = "0";
            document.getElementById("passrate").textContent = "0%";
        }

    } catch(error) {
        message(error.message, true);
    }
}

async function searchStudent() {
    const roll = document.getElementById("searchRoll").value.trim();
    const output = document.getElementById("studentResult");

    if (!roll) {
        output.textContent = "Please enter a roll number.";
        return;
    }

    try {
        const s = await api("/api/student?roll=" + encodeURIComponent(roll));

        output.innerHTML = `
            <div class="output">
                <h3>🎓 ${safe(s.name)}</h3>
                <p>Roll Number: ${safe(s.roll)}</p>
                ${Object.entries(s.marks).map(([k,v]) =>
                    `<p>${safe(k)}: ${v}</p>`).join("")}
                <hr>
                <p>Total: ${s.total} / 500</p>
                <p>Average: ${s.average}%</p>
                <p>Grade: ${s.grade}</p>
                <p class="${s.result === "PASS" ? "pass" : "fail"}">
                    Result: ${s.result}
                </p>
            </div>
        `;

    } catch(error) {
        output.textContent = error.message;
    }
}

async function showTopper() {
    const output = document.getElementById("topper");

    try {
        const s = await api("/api/topper");

        output.innerHTML = `
            <div class="output">
                <h2>🥇 ${safe(s.name)}</h2>
                <p>Roll Number: ${safe(s.roll)}</p>
                <p>Total Marks: ${s.total} / 500</p>
                <p>Average: ${s.average}%</p>
                <p>Grade: ${s.grade}</p>
            </div>
        `;

    } catch(error) {
        output.textContent = error.message;
    }
}

async function showAnalysis() {
    const output = document.getElementById("analysis");

    try {
        const a = await api("/api/analysis");

        output.innerHTML = `
            <div class="output">
                <div class="analysis-grid">
                    <p>Total Students: <b>${a.total_students}</b></p>
                    <p>Class Average: <b>${a.class_average}%</b></p>
                    <p>Highest Average: <b>${a.highest_average}%</b></p>
                    <p>Lowest Average: <b>${a.lowest_average}%</b></p>
                    <p>Passed: <b class="pass">${a.pass_count}</b></p>
                    <p>Failed: <b class="fail">${a.fail_count}</b></p>
                </div>

                <p>Pass Percentage: ${a.pass_percentage}%</p>
                <div class="bar">
                    <div class="bar-fill"
                    style="width:${a.pass_percentage}%"></div>
                </div>
            </div>
        `;

    } catch(error) {
        output.textContent = error.message;
    }
}

async function deleteStudent(roll) {
    if (!confirm("Do you want to delete this student?")) return;

    try {
        const data = await api(
            "/api/students/" + roll,
            {method: "DELETE"}
        );

        message(data.message);
        loadStudents();

    } catch(error) {
        message(error.message, true);
    }
}

loadStudents();
</script>

</body>
</html>
"""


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
    return "F"


def calculate_result(marks):
    total = sum(marks.values())
    average = total / len(SUBJECTS)

    return {
        "total": total,
        "average": round(average, 2),
        "highest": max(marks.values()),
        "lowest": min(marks.values()),
        "grade": calculate_grade(average),
        "result": "PASS" if all(m >= 40 for m in marks.values()) else "FAIL"
    }


class GradeServer(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        response = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/":
            response = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)
            return

        if path == "/api/students":
            records = []

            for roll, student in students.items():
                result = calculate_result(student["marks"])
                records.append({
                    "roll": roll,
                    "name": student["name"],
                    "marks": student["marks"],
                    **result
                })

            self.send_json(records)
            return

        if path == "/api/student":
            query = parse_qs(urlparse(self.path).query)
            roll = query.get("roll", [""])[0]

            if roll not in students:
                self.send_json({"error": "Student not found"}, 404)
                return

            student = students[roll]

            self.send_json({
                "roll": roll,
                "name": student["name"],
                "marks": student["marks"],
                **calculate_result(student["marks"])
            })
            return

        if path == "/api/topper":
            if not students:
                self.send_json({"error": "No student records available"}, 400)
                return

            roll = max(
                students,
                key=lambda r: calculate_result(students[r]["marks"])["average"]
            )

            student = students[roll]

            self.send_json({
                "roll": roll,
                "name": student["name"],
                **calculate_result(student["marks"])
            })
            return

        if path == "/api/analysis":
            if not students:
                self.send_json({"error": "No student records available"}, 400)
                return

            averages = [
                calculate_result(s["marks"])["average"]
                for s in students.values()
            ]

            passed = sum(
                1 for s in students.values()
                if calculate_result(s["marks"])["result"] == "PASS"
            )

            self.send_json({
                "total_students": len(students),
                "class_average": round(sum(averages) / len(averages), 2),
                "highest_average": max(averages),
                "lowest_average": min(averages),
                "pass_count": passed,
                "fail_count": len(students) - passed,
                "pass_percentage": round(passed / len(students) * 100, 2)
            })
            return

        self.send_json({"error": "Page not found"}, 404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/students":
            self.send_json({"error": "Invalid request"}, 404)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length).decode("utf-8"))

            roll = str(data["roll"]).strip()
            name = str(data["name"]).strip()
            marks = data["marks"]

            if not roll or not name:
                raise ValueError("Enter roll number and student name.")

            if roll in students:
                raise ValueError("Roll number already exists.")

            if not isinstance(marks, dict):
                raise ValueError("Invalid marks.")

            clean_marks = {}

            for subject in SUBJECTS:
                if subject not in marks:
                    raise ValueError("Enter all five subject marks.")

                mark = int(marks[subject])

                if not 0 <= mark <= 100:
                    raise ValueError("Marks must be between 0 and 100.")

                clean_marks[subject] = mark

            students[roll] = {
                "name": name,
                "marks": clean_marks
            }

            self.send_json(
                {"message": "Student added successfully!"},
                201
            )

        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            self.send_json({"error": str(error)}, 400)

    def do_DELETE(self):
        path = urlparse(self.path).path
        roll = unquote(path.removeprefix("/api/students/"))

        if roll not in students:
            self.send_json({"error": "Student not found"}, 404)
            return

        del students[roll]
        self.send_json({"message": "Student deleted successfully!"})


if __name__ == "__main__":

    server = HTTPServer(("localhost", 8000), GradeServer)

    print("=" * 55)
    print("          STUDENT GRADE CALCULATOR")
    print("=" * 55)
    print("Dashboard: http://localhost:8000")
    print("Server started successfully!")
    print("Press CTRL + C to exit.")
    print("=" * 55)

    webbrowser.open("http://localhost:8000")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped successfully.")
        server.server_close()