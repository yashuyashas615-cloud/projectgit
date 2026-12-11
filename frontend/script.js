const studentForm = document.querySelector("#student-form");
const studentList = document.querySelector("#student-list");
const studentCount = document.querySelector("#student-count");
const searchInput = document.querySelector("#student-search");
const emptyState = document.querySelector("#empty-state");
const noResults = document.querySelector("#no-results");
const statusMessage = document.querySelector("#status-message");
const formMessage = document.querySelector("#form-message");
const formTitle = document.querySelector("#form-title");
const submitButton = document.querySelector("#submit-button");
const cancelEditButton = document.querySelector("#cancel-edit");

let students = [];
let editingStudentId = null;

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const result = await response.json();
  if (!response.ok) {
    throw new Error(result.error || "The request could not be completed.");
  }
  return result;
}

function setStatus(message, kind = "") {
  statusMessage.textContent = message;
  statusMessage.className = `status-message ${kind}`;
}

function makeCell(value, className = "") {
  const cell = document.createElement("td");
  if (className) cell.className = className;
  cell.textContent = value;
  return cell;
}

function renderStudents() {
  const query = searchInput.value.trim().toLowerCase();
  const visibleStudents = students.filter((student) =>
    [student.name, student.usn, student.email, student.department, student.phone]
      .some((value) => value.toLowerCase().includes(query)),
  );

  studentList.replaceChildren();
  studentCount.textContent = students.length;
  emptyState.classList.toggle("hidden", students.length > 0);
  noResults.classList.toggle("hidden", students.length === 0 || visibleStudents.length > 0);

  visibleStudents.forEach((student) => {
    const row = document.createElement("tr");
    const studentCell = document.createElement("td");
    studentCell.className = "student-cell";
    const name = document.createElement("strong");
    name.textContent = student.name;
    const email = document.createElement("span");
    email.textContent = student.email;
    studentCell.append(name, email);

    row.append(
      studentCell,
      makeCell(student.usn, "usn-cell"),
      makeCell(student.department),
      makeCell(`Sem ${student.semester}`, "semester-cell"),
      makeCell(student.phone),
    );

    const actions = document.createElement("td");
    actions.className = "action-cell";
    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.className = "text-button edit-button";
    editButton.dataset.action = "edit";
    editButton.dataset.id = student.id;
    editButton.textContent = "Edit";
    editButton.setAttribute("aria-label", `Edit ${student.name}`);
    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "text-button delete-button";
    deleteButton.dataset.action = "delete";
    deleteButton.dataset.id = student.id;
    deleteButton.textContent = "Delete";
    deleteButton.setAttribute("aria-label", `Delete ${student.name}`);
    actions.append(editButton, deleteButton);
    row.append(actions);
    studentList.append(row);
  });
}

async function loadStudents() {
  try {
    students = await apiRequest("/api/students");
    renderStudents();
  } catch (error) {
    setStatus(error.message, "error");
  }
}

function startEditing(student) {
  editingStudentId = student.id;
  studentForm.elements.name.value = student.name;
  studentForm.elements.usn.value = student.usn;
  studentForm.elements.email.value = student.email;
  studentForm.elements.department.value = student.department;
  studentForm.elements.semester.value = student.semester;
  studentForm.elements.phone.value = student.phone;
  formTitle.textContent = "Edit student";
  submitButton.textContent = "Save changes";
  cancelEditButton.classList.remove("hidden");
  formMessage.textContent = "";
  studentForm.elements.name.focus();
}

function resetForm() {
  studentForm.reset();
  editingStudentId = null;
  formTitle.textContent = "Add a student";
  submitButton.textContent = "Add student";
  cancelEditButton.classList.add("hidden");
  formMessage.textContent = "";
}

studentForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  formMessage.textContent = "";
  submitButton.disabled = true;
  const student = Object.fromEntries(new FormData(studentForm).entries());
  const isEditing = editingStudentId !== null;
  const url = isEditing ? `/api/students/${editingStudentId}` : "/api/students";

  try {
    await apiRequest(url, {
      method: isEditing ? "PUT" : "POST",
      body: JSON.stringify(student),
    });
    resetForm();
    await loadStudents();
    setStatus(isEditing ? "Student details updated." : "Student added successfully.", "success");
  } catch (error) {
    formMessage.textContent = error.message;
  } finally {
    submitButton.disabled = false;
  }
});

studentList.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;

  const student = students.find((item) => item.id === Number(button.dataset.id));
  if (!student) return;
  if (button.dataset.action === "edit") {
    startEditing(student);
    return;
  }

  if (!window.confirm(`Delete ${student.name} from the directory?`)) return;
  try {
    await apiRequest(`/api/students/${student.id}`, { method: "DELETE" });
    if (editingStudentId === student.id) resetForm();
    await loadStudents();
    setStatus("Student deleted.", "success");
  } catch (error) {
    setStatus(error.message, "error");
  }
});

searchInput.addEventListener("input", renderStudents);
cancelEditButton.addEventListener("click", resetForm);
loadStudents();
