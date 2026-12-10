
// Helper: safely display text from the database
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

function formatDate(value) {
    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return escapeHTML(value);
    }

    return new Intl.DateTimeFormat("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        timeZone: "UTC"
    }).format(date);
}

// ==============================
// LOGIN PAGE
// ==============================

const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;
        const role = document.getElementById("role").value;
        const message = document.getElementById("message");

        message.textContent = "Logging in...";
        message.style.color = "blue";

        try {
            const response = await fetch("/api/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ email, password, role })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Login failed");
            }

            window.location.href = "/dashboard.html";

        } catch (error) {
            message.style.color = "red";
            message.textContent = error.message;
        }
    });
}


// ==============================
// DASHBOARD PAGE
// ==============================

const studentDashboard = document.getElementById("studentDashboard");
const facultyDashboard = document.getElementById("facultyDashboard");

if (studentDashboard && facultyDashboard) {
    initializeDashboard();
}

async function initializeDashboard() {
    studentDashboard.hidden = true;
    facultyDashboard.hidden = true;

    try {
        const response = await fetch("/api/me");
        const user = await response.json();

        if (!response.ok) {
            window.location.href = "/";
            return;
        }

        
if (user.role === "student") {
    studentDashboard.hidden = false;

    document.getElementById("studentWelcome").textContent =
        `Welcome, ${user.name}!`;

    await loadAttendance();
    await loadCourses();
    await loadStudentLeaves();

} else if (user.role === "faculty") {
    facultyDashboard.hidden = false;

    document.getElementById("facultyWelcome").textContent =
        `Welcome, ${user.name}!`;

    await loadFacultyLeaves();
}


    } catch (error) {
        alert("Unable to load dashboard: " + error.message);
    }
}


// ==============================
// STUDENT ATTENDANCE
// ==============================

async function loadAttendance() {
    const response = await fetch("/api/attendance");
    const records = await response.json();

    const table = document.getElementById("attendanceTable");

    if (!response.ok) {
        throw new Error(records.error || "Unable to load attendance");
    }

    if (records.length === 0) {
        table.innerHTML =
            '<tr><td colspan="4">No attendance records found.</td></tr>';
        return;
    }

    table.innerHTML = records.map(item => `
        <tr>
            <td>${escapeHTML(item.course_name)}</td>
            <td>${item.total_classes}</td>
            <td>${item.present_classes}</td>
            <td>${item.percentage}%</td>
        </tr>
    `).join("");
}


async function loadCourses() {
    const response = await fetch("/api/courses");
    const courses = await response.json();

    const dropdown = document.getElementById("courseId");

    if (!response.ok) {
        throw new Error(courses.error || "Unable to load courses");
    }

    dropdown.innerHTML = '<option value="">Select a course</option>';

    courses.forEach(course => {
        const option = document.createElement("option");
        option.value = course.id;
        option.textContent = `${course.course_name} (${course.course_code})`;
        dropdown.appendChild(option);
    });
}



// ==============================
// STUDENT LEAVE REQUEST
// ==============================

const leaveForm = document.getElementById("leaveForm");

if (leaveForm) {
    leaveForm.addEventListener("submit", async function(event) {
        event.preventDefault();

        const course_id = document.getElementById("courseId").value;
        const from_date = document.getElementById("fromDate").value;
        const to_date = document.getElementById("toDate").value;
        const reason = document.getElementById("reason").value.trim();

        if (from_date > to_date) {
            alert("To date must be after or equal to From date.");
            return;
        }

        try {
            const response = await fetch("/api/leave-requests", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    course_id,
                    from_date,
                    to_date,
                    reason
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error);
            }

            alert("Leave request submitted successfully!");

            leaveForm.reset();
            await loadStudentLeaves();

        } catch (error) {
            alert(error.message);
        }
    });
}


// ==============================
// STUDENT LEAVE HISTORY
// ==============================

async function loadStudentLeaves() {
    const response = await fetch("/api/leave-requests");
    const records = await response.json();

    const table = document.getElementById("leaveTable");

    if (!response.ok) {
        throw new Error(records.error || "Unable to load leave history");
    }

    if (records.length === 0) {
        table.innerHTML =
            '<tr><td colspan="4">No leave requests submitted.</td></tr>';
        return;
    }

    table.innerHTML = records.map(item => `
        <tr>
            <td>${escapeHTML(item.course_code)}</td>
            <td>${formatDate(item.from_date)}</td>
            <td>${formatDate(item.to_date)}</td>
            <td>${escapeHTML(item.status)}</td>
        </tr>
    `).join("");
}


// ==============================
// FACULTY LEAVE REQUESTS
// ==============================

async function loadFacultyLeaves() {
    const response = await fetch("/api/faculty/leave-requests");
    const records = await response.json();

    const table = document.getElementById("facultyLeaveTable");

    if (!response.ok) {
        throw new Error(records.error || "Unable to load faculty requests");
    }

    if (records.length === 0) {
        table.innerHTML =
            '<tr><td colspan="6">No leave requests found.</td></tr>';
        return;
    }

    table.innerHTML = records.map(item => `
        <tr>
            <td>${escapeHTML(item.student_name)}</td>
            <td>${escapeHTML(item.course_name)}</td>
            <td>${formatDate(item.from_date)}</td>
            <td>${formatDate(item.to_date)}</td>
            <td>${escapeHTML(item.reason)}</td>
            <td>
                ${
                    item.status === "pending"
                    ? `
                    <button class="approve-btn" onclick="updateLeave(${item.id}, 'approved')">
                      Approve
                      </button>
                        <button class="reject-btn" onclick="updateLeave(${item.id}, 'rejected')">
                        Reject
                     </button>
                    `
                    : escapeHTML(item.status)
                }
            </td>
        </tr>
    `).join("");
}


// ==============================
// FACULTY APPROVE / REJECT
// ==============================

async function updateLeave(id, status) {
    try {
        const response = await fetch(
            `/api/faculty/leave-requests/${id}`,
            {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ status })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error);
        }

        alert(result.message);
        await loadFacultyLeaves();

    } catch (error) {
        alert(error.message);
    }
}


// ==============================
// LOGOUT
// ==============================

const logoutBtn = document.getElementById("logoutBtn");

if (logoutBtn) {
    logoutBtn.addEventListener("click", async function() {
        await fetch("/api/logout", {
            method: "POST"
        });

        window.location.href = "/";
    });
}
