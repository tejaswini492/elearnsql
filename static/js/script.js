/* ==========================================================================
   E-Learn Client Helpers (Modals, Confirmations, Live SQL Report Runner)
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  // Mobile sidebar toggle
  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (menuToggle && sidebar) {
    menuToggle.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  // Default today's date on enrollment date picker if empty
  const enrollDateInput = document.getElementById("enroll_date");
  if (enrollDateInput && !enrollDateInput.value) {
    enrollDateInput.value = new Date().toISOString().split("T")[0];
  }
});

function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.add("open");
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.remove("open");
}

function openEditStudentModal(id, name, email, dept) {
  const form = document.getElementById("editStudentForm");
  form.action = `/students/update/${id}`;
  document.getElementById("edit_student_name").value = name;
  document.getElementById("edit_student_email").value = email;
  document.getElementById("edit_student_dept").value = dept;
  openModal("editStudentModal");
}

function openEditCourseModal(id, title, instructor, duration) {
  const form = document.getElementById("editCourseForm");
  form.action = `/courses/update/${id}`;
  document.getElementById("edit_course_title").value = title;
  document.getElementById("edit_course_instructor").value = instructor;
  document.getElementById("edit_course_duration").value = duration;
  openModal("editCourseModal");
}

function escapeHtml(value) {
  if (value === null || value === undefined) {
    return '<span class="badge badge-null">NULL</span>';
  }
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

async function runReport(reportId) {
  const resultBox = document.getElementById(`result-box-${reportId}`);
  const btn = document.getElementById(`run-btn-${reportId}`);
  if (!resultBox) return;

  const payload = {};
  if (reportId === "1") {
    const courseSelect = document.getElementById("report1-course-select");
    if (courseSelect) {
      payload.course_id = courseSelect.value;
    }
  }

  if (btn) {
    btn.disabled = true;
    btn.textContent = "Running...";
  }

  try {
    const response = await fetch(`/api/reports/${reportId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();

    if (!response.ok || data.error) {
      resultBox.innerHTML = `<div class="alert alert-error">${escapeHtml(
        data.error || "Query failed."
      )}</div>`;
      return;
    }

    if (data.rows.length === 0) {
      resultBox.innerHTML = `
        <div class="report-meta">
          <span>Query executed against SQLite database</span>
          <strong>0 rows returned</strong>
        </div>
        <div class="helper-text">No matching rows found for this query.</div>
      `;
      return;
    }

    const headers = data.columns.map((col) => `<th>${escapeHtml(col)}</th>`).join("");
    const bodyRows = data.rows
      .map((row) => {
        const cells = row.map((cell) => `<td>${escapeHtml(cell)}</td>`).join("");
        return `<tr>${cells}</tr>`;
      })
      .join("");

    resultBox.innerHTML = `
      <div class="report-meta">
        <span>Executed live on SQLite (<code>elearning.db</code>)</span>
        <strong>${data.row_count} row${data.row_count === 1 ? "" : "s"} returned</strong>
      </div>
      <div class="table-responsive">
        <table>
          <thead><tr>${headers}</tr></thead>
          <tbody>${bodyRows}</tbody>
        </table>
      </div>
    `;
  } catch (err) {
    resultBox.innerHTML = `<div class="alert alert-error">Network error while running query: ${escapeHtml(
      err.message
    )}</div>`;
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Run Query";
    }
  }
}

async function runAllReports() {
  const reportIds = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "bonus"];
  for (const id of reportIds) {
    await runReport(id);
  }
}
