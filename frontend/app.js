let sessionId = "";

function showStatus(label, status, data) {
  const el = document.getElementById("status-log");
  el.textContent = `${label}: HTTP ${status}\n${JSON.stringify(data, null, 2)}`;
}

async function registerUser(username, name, password) {
  const res = await fetch("/api/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, full_name: name, password }),
  });
  const data = await res.json();
  showStatus("Register", res.status, data);
  return { status: res.status, data };
}

async function loginUser(username, password) {
  const res = await fetch("/api/signin", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  const data = await res.json();
  if (res.ok && data.session_id) {
    sessionId = data.session_id;
  }
  showStatus("Login", res.status, data);
  return { status: res.status, data };
}

async function viewProfile() {
  const res = await fetch("/api/profile", {
    method: "GET",
    headers: { "X-Demo-Session": sessionId },
  });
  const data = await res.json();
  document.getElementById("profile-output").textContent = res.ok
    ? `${data.username} (${data.name})`
    : `Error (${res.status})`;
  showStatus("View Profile", res.status, data);
  return { status: res.status, data };
}

async function updateName(name) {
  const res = await fetch("/api/profile", {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      "X-Demo-Session": sessionId,
    },
    body: JSON.stringify({ name }),
  });
  const data = await res.json();
  if (res.ok) {
    document.getElementById("profile-output").textContent = `${data.username} (${data.name})`;
  }
  showStatus("Update Name", res.status, data);
  return { status: res.status, data };
}

async function logoutUser() {
  const res = await fetch("/api/logout", {
    method: "POST",
    headers: { "X-Demo-Session": sessionId },
  });
  const data = await res.json();
  if (res.ok) {
    sessionId = "";
    document.getElementById("profile-output").textContent = "Logged out";
  }
  showStatus("Logout", res.status, data);
  return { status: res.status, data };
}

document.getElementById("register-form").addEventListener("submit", (e) => {
  e.preventDefault();
  registerUser(
    document.getElementById("reg-username").value,
    document.getElementById("reg-name").value,
    document.getElementById("reg-password").value
  );
});

document.getElementById("login-form").addEventListener("submit", (e) => {
  e.preventDefault();
  loginUser(
    document.getElementById("login-username").value,
    document.getElementById("login-password").value
  );
});

document.getElementById("view-profile-btn").addEventListener("click", () => {
  viewProfile();
});

document.getElementById("update-name-form").addEventListener("submit", (e) => {
  e.preventDefault();
  updateName(document.getElementById("new-name").value);
});

document.getElementById("logout-btn").addEventListener("click", () => {
  logoutUser();
});
