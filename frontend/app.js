const DEFAULT_API = "http://localhost:3000/api/v1";

const state = {
  apiBaseUrl: localStorage.getItem("apiBaseUrl") || DEFAULT_API,
  users: [],
  tasks: [],
};

const els = {
  apiBaseUrl: document.querySelector("#apiBaseUrl"),
  message: document.querySelector("#appMessage"),
  usersBody: document.querySelector("#usersTableBody"),
  tasksBody: document.querySelector("#tasksTableBody"),
  userForm: document.querySelector("#userForm"),
  taskForm: document.querySelector("#taskForm"),
  taskUsersSelect: document.querySelector("#taskAssignedUsers"),
};

const homeEls = {
  users: document.querySelector("#homeUsersCount"),
  tasks: document.querySelector("#homeTasksCount"),
  done: document.querySelector("#homeTasksDone"),
  todo: document.querySelector("#homeTodo"),
  inProgress: document.querySelector("#homeInProgress"),
  doneInline: document.querySelector("#homeDone"),
};

function setMessage(text, isError = false) {
  els.message.textContent = text;
  els.message.style.color = isError ? "#be123c" : "#134e4a";
}

function getApi(path) {
  return `${state.apiBaseUrl}${path}`;
}

async function request(path, options = {}) {
  const response = await fetch(getApi(path), {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  const payload = await response.json().catch(() => ({}));

  if (!response.ok) {
    const message = payload?.message || "Erro na API";
    throw new Error(typeof message === "string" ? message : JSON.stringify(message));
  }

  return payload;
}

function renderUsers() {
  els.usersBody.innerHTML = "";

  for (const user of state.users) {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${user.name}</td>
      <td>${user.email}</td>
      <td>${user.role}</td>
      <td>${(user.permissions || []).join(", ")}</td>
      <td class="actions">
        <button class="btn subtle" data-action="edit-user" data-id="${user.id}">Editar</button>
        <button class="btn danger" data-action="delete-user" data-id="${user.id}">Excluir</button>
      </td>
    `;

    els.usersBody.appendChild(row);
  }
}

function renderTaskUserOptions() {
  els.taskUsersSelect.innerHTML = "";

  for (const user of state.users) {
    const option = document.createElement("option");
    option.value = user.id;
    option.textContent = `${user.name} (${user.role})`;
    els.taskUsersSelect.appendChild(option);
  }
}

function renderTasks() {
  els.tasksBody.innerHTML = "";

  for (const task of state.tasks) {
    const assignedNames = task.assigned_user_ids
      .map((id) => state.users.find((user) => user.id === id)?.name || id)
      .join(", ");

    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${task.title}</td>
      <td>${task.status}</td>
      <td>${assignedNames || "-"}</td>
      <td>${task.due_date ? new Date(task.due_date).toLocaleString("pt-BR") : "-"}</td>
      <td class="actions">
        <button class="btn subtle" data-action="edit-task" data-id="${task.id}">Editar</button>
        <button class="btn danger" data-action="delete-task" data-id="${task.id}">Excluir</button>
      </td>
    `;

    els.tasksBody.appendChild(row);
  }
}

async function loadUsers() {
  const data = await request("/users");
  state.users = data.items || [];
  renderUsers();
  renderTaskUserOptions();
}

async function loadTasks() {
  const data = await request("/tasks");
  state.tasks = data.items || [];
  renderTasks();
}

async function loadHome() {
  const data = await request("/home");
  homeEls.users.textContent = data.users_count;
  homeEls.tasks.textContent = data.tasks_count;
  homeEls.done.textContent = data.tasks_by_status?.done ?? 0;
  homeEls.todo.textContent = data.tasks_by_status?.todo ?? 0;
  homeEls.inProgress.textContent = data.tasks_by_status?.in_progress ?? 0;
  homeEls.doneInline.textContent = data.tasks_by_status?.done ?? 0;
}

async function createUser(event) {
  event.preventDefault();

  const formData = new FormData(els.userForm);
  const permissions = formData
    .get("permissions")
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);

  const payload = {
    name: formData.get("name"),
    email: formData.get("email"),
    role: formData.get("role"),
  };

  if (permissions.length > 0) {
    payload.permissions = permissions;
  }

  await request("/users", { method: "POST", body: JSON.stringify(payload) });
  els.userForm.reset();

  await Promise.all([loadUsers(), loadHome()]);
  setMessage("Usuário criado com sucesso.");
}

async function createTask(event) {
  event.preventDefault();

  const formData = new FormData(els.taskForm);
  const selectedUsers = Array.from(els.taskUsersSelect.selectedOptions).map((option) => option.value);

  const dueDate = formData.get("due_date");
  const payload = {
    title: formData.get("title"),
    description: formData.get("description") || null,
    status: formData.get("status"),
    assigned_user_ids: selectedUsers,
    due_date: dueDate ? new Date(dueDate).toISOString() : null,
  };

  await request("/tasks", { method: "POST", body: JSON.stringify(payload) });
  els.taskForm.reset();

  await Promise.all([loadTasks(), loadHome()]);
  setMessage("Task criada com sucesso.");
}

async function deleteUser(userId) {
  await request(`/users/${userId}`, { method: "DELETE" });
  await Promise.all([loadUsers(), loadTasks(), loadHome()]);
  setMessage("Usuário removido.");
}

async function deleteTask(taskId) {
  await request(`/tasks/${taskId}`, { method: "DELETE" });
  await Promise.all([loadTasks(), loadHome()]);
  setMessage("Task removida.");
}

async function editUser(userId) {
  const user = state.users.find((item) => item.id === userId);
  if (!user) {
    return;
  }

  const name = window.prompt("Novo nome:", user.name);
  if (!name) {
    return;
  }

  const role = window.prompt("Nova role (admin/manager/member):", user.role);
  if (!role) {
    return;
  }

  const payload = {
    name,
    role,
  };

  await request(`/users/${userId}`, { method: "PUT", body: JSON.stringify(payload) });
  await Promise.all([loadUsers(), loadTasks(), loadHome()]);
  setMessage("Usuário atualizado.");
}

async function editTask(taskId) {
  const task = state.tasks.find((item) => item.id === taskId);
  if (!task) {
    return;
  }

  const title = window.prompt("Novo título:", task.title);
  if (!title) {
    return;
  }

  const status = window.prompt("Novo status (todo/in_progress/done):", task.status);
  if (!status) {
    return;
  }

  const payload = { title, status };

  await request(`/tasks/${taskId}`, { method: "PUT", body: JSON.stringify(payload) });
  await Promise.all([loadTasks(), loadHome()]);
  setMessage("Task atualizada.");
}

function registerTabBehavior() {
  const tabs = document.querySelectorAll(".tab-button");
  const views = document.querySelectorAll(".view");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((item) => item.classList.remove("active"));
      views.forEach((view) => view.classList.remove("active"));

      tab.classList.add("active");
      document.querySelector(`#view-${tab.dataset.tab}`).classList.add("active");
    });
  });
}

function registerActions() {
  document.querySelector("#refreshUsers").addEventListener("click", () => runSafe(loadUsers));
  document.querySelector("#refreshTasks").addEventListener("click", () => runSafe(loadTasks));
  document.querySelector("#refreshHome").addEventListener("click", () => runSafe(loadHome));

  els.userForm.addEventListener("submit", (event) => runSafe(() => createUser(event)));
  els.taskForm.addEventListener("submit", (event) => runSafe(() => createTask(event)));

  els.usersBody.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) {
      return;
    }

    const userId = button.dataset.id;

    if (button.dataset.action === "delete-user") {
      runSafe(() => deleteUser(userId));
    }

    if (button.dataset.action === "edit-user") {
      runSafe(() => editUser(userId));
    }
  });

  els.tasksBody.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) {
      return;
    }

    const taskId = button.dataset.id;

    if (button.dataset.action === "delete-task") {
      runSafe(() => deleteTask(taskId));
    }

    if (button.dataset.action === "edit-task") {
      runSafe(() => editTask(taskId));
    }
  });

  els.apiBaseUrl.value = state.apiBaseUrl;
  els.apiBaseUrl.addEventListener("change", () => {
    state.apiBaseUrl = els.apiBaseUrl.value.replace(/\/$/, "");
    localStorage.setItem("apiBaseUrl", state.apiBaseUrl);
    runSafe(loadAll);
  });
}

async function loadAll() {
  await Promise.all([loadUsers(), loadTasks(), loadHome()]);
}

async function runSafe(fn) {
  try {
    await fn();
  } catch (error) {
    setMessage(error.message, true);
  }
}

registerTabBehavior();
registerActions();
runSafe(loadAll);
