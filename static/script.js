const authSection = document.getElementById("authSection");
const appSection = document.getElementById("appSection");
const userBar = document.getElementById("userBar");
const userGreeting = document.getElementById("userGreeting");
const logoutBtn = document.getElementById("logoutBtn");

const loginTabBtn = document.getElementById("loginTabBtn");
const registerTabBtn = document.getElementById("registerTabBtn");
const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");
const loginBtn = document.getElementById("loginBtn");
const registerBtn = document.getElementById("registerBtn");
const loginError = document.getElementById("loginError");
const registerError = document.getElementById("registerError");

const dropZone = document.getElementById("dropZone");
const fileInput = document.getElementById("fileInput");
const browseBtn = document.getElementById("browseBtn");
const uploadStatus = document.getElementById("uploadStatus");
const resultsSection = document.getElementById("resultsSection");
const statsBox = document.getElementById("statsBox");
const summaryBox = document.getElementById("summaryBox");
const keywordsBox = document.getElementById("keywordsBox");
const searchInput = document.getElementById("searchInput");
const searchBtn = document.getElementById("searchBtn");
const searchResults = document.getElementById("searchResults");
const downloadBtn = document.getElementById("downloadBtn");
const loadHistoryBtn = document.getElementById("loadHistoryBtn");
const historyBody = document.getElementById("historyBody");

let currentAnalysisId = null;

/* ---------- AUTH ---------- */

async function checkSession() {
  try {
    const res = await fetch("/me");
    const data = await res.json();
    if (data.authenticated) {
      showApp(data.user);
    } else {
      showAuth();
    }
  } catch (err) {
    showAuth();
  }
}

function showApp(user) {
  authSection.classList.add("hidden");
  appSection.classList.remove("hidden");
  userBar.classList.remove("hidden");
  userGreeting.textContent = `👤 ${user.username}`;
}

function showAuth() {
  authSection.classList.remove("hidden");
  appSection.classList.add("hidden");
  userBar.classList.add("hidden");
}

loginTabBtn.addEventListener("click", () => {
  loginTabBtn.classList.add("tab-active");
  registerTabBtn.classList.remove("tab-active");
  loginForm.classList.remove("hidden");
  registerForm.classList.add("hidden");
});

registerTabBtn.addEventListener("click", () => {
  registerTabBtn.classList.add("tab-active");
  loginTabBtn.classList.remove("tab-active");
  registerForm.classList.remove("hidden");
  loginForm.classList.add("hidden");
});

loginBtn.addEventListener("click", async () => {
  const username = document.getElementById("loginUsername").value.trim();
  const password = document.getElementById("loginPassword").value;
  loginError.textContent = "";

  if (!username || !password) {
    loginError.textContent = "Please fill all fields";
    return;
  }

  try {
    const res = await fetch("/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    });
    const data = await res.json();

    if (!res.ok) {
      loginError.textContent = data.error || "Login failed";
      return;
    }
    showApp(data.user);
  } catch (err) {
    loginError.textContent = "Login failed: " + err.message;
  }
});

registerBtn.addEventListener("click", async () => {
  const username = document.getElementById("regUsername").value.trim();
  const email = document.getElementById("regEmail").value.trim();
  const password = document.getElementById("regPassword").value;
  registerError.textContent = "";

  if (!username || !email || !password) {
    registerError.textContent = "Please fill all fields";
    return;
  }

  try {
    const res = await fetch("/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, email, password })
    });
    const data = await res.json();

    if (!res.ok) {
      registerError.textContent = data.error || "Registration failed";
      return;
    }
    showApp(data.user);
  } catch (err) {
    registerError.textContent = "Registration failed: " + err.message;
  }
});

logoutBtn.addEventListener("click", async () => {
  try {
    await fetch("/logout", { method: "POST" });
  } catch (err) {}
  resultsSection.classList.add("hidden");
  currentAnalysisId = null;
  showAuth();
});

/* ---------- PDF UPLOAD ---------- */

browseBtn.addEventListener("click", () => fileInput.click());
dropZone.addEventListener("click", () => fileInput.click());

dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.style.background = "#243447";
});
dropZone.addEventListener("dragleave", () => {
  dropZone.style.background = "";
});
dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.style.background = "";
  if (e.dataTransfer.files.length) {
    uploadFile(e.dataTransfer.files[0]);
  }
});

fileInput.addEventListener("change", () => {
  if (fileInput.files.length) {
    uploadFile(fileInput.files[0]);
  }
});

async function uploadFile(file) {
  if (!file.name.toLowerCase().endsWith(".pdf")) {
    uploadStatus.textContent = "Only PDF files are allowed.";
    return;
  }

  uploadStatus.textContent = "Uploading & Analyzing...";
  resultsSection.classList.add("hidden");

  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetch("/upload", { method: "POST", body: formData });
    const data = await res.json();

    if (!res.ok) {
      uploadStatus.textContent = "Error: " + (data.error || "Upload failed");
      if (res.status === 401) showAuth();
      return;
    }

    currentAnalysisId = data.id;
    uploadStatus.textContent = "✅ Analysis complete: " + data.filename;
    renderResults(data);
  } catch (err) {
    uploadStatus.textContent = "Upload failed: " + err.message;
  }
}

function renderResults(data) {
  resultsSection.classList.remove("hidden");

  const stats = data.stats;
  statsBox.innerHTML = `
    <div class="stat-item"><div class="value">${stats.page_count}</div><div class="label">Pages</div></div>
    <div class="stat-item"><div class="value">${stats.word_count}</div><div class="label">Words</div></div>
    <div class="stat-item"><div class="value">${stats.char_count}</div><div class="label">Characters</div></div>
    <div class="stat-item"><div class="value">${stats.sentence_count}</div><div class="label">Sentences</div></div>
    <div class="stat-item"><div class="value">${stats.file_size_kb} KB</div><div class="label">File Size</div></div>
  `;

  summaryBox.textContent = data.summary;

  keywordsBox.innerHTML = "";
  data.keywords.forEach((kw) => {
    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = kw;
    keywordsBox.appendChild(tag);
  });

  searchResults.innerHTML = "";
}

/* ---------- SEARCH ---------- */

searchBtn.addEventListener("click", performSearch);
searchInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter") performSearch();
});

async function performSearch() {
  const query = searchInput.value.trim();
  if (!query || !currentAnalysisId) return;

  searchResults.innerHTML = "Searching...";

  try {
    const res = await fetch("/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id: currentAnalysisId, query })
    });
    const data = await res.json();

    if (!res.ok) {
      searchResults.innerHTML = `<div>${data.error || "Search failed"}</div>`;
      return;
    }

    if (data.matches.length === 0) {
      searchResults.innerHTML = "<div>No matches found.</div>";
      return;
    }

    searchResults.innerHTML = data.matches
      .map((m) => `<div>${highlight(m, query)}</div>`)
      .join("");
  } catch (err) {
    searchResults.innerHTML = "<div>Search failed.</div>";
  }
}

function highlight(text, query) {
  const regex = new RegExp(`(${query})`, "gi");
  return text.replace(regex, '<span class="highlight">$1</span>');
}

/* ---------- DOWNLOAD / HISTORY ---------- */

downloadBtn.addEventListener("click", () => {
  if (!currentAnalysisId) return;
  window.location.href = `/download/${currentAnalysisId}`;
});

loadHistoryBtn.addEventListener("click", async () => {
  try {
    const res = await fetch("/history");
    const data = await res.json();

    if (!res.ok) {
      if (res.status === 401) showAuth();
      return;
    }

    historyBody.innerHTML = data
      .map(
        (item) => `
        <tr>
          <td>${item.id}</td>
          <td>${item.filename}</td>
          <td>${item.word_count}</td>
          <td>${item.page_count}</td>
          <td>${new Date(item.created_at).toLocaleString()}</td>
          <td><button onclick="downloadHistorySummary(${item.id})">⬇</button></td>
        </tr>
      `
      )
      .join("");
  } catch (err) {
    historyBody.innerHTML = "<tr><td colspan='6'>Failed to load history.</td></tr>";
  }
});

function downloadHistorySummary(id) {
  window.location.href = `/download/${id}`;
}

/* ---------- INIT ---------- */
checkSession();