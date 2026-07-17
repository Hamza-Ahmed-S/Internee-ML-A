// T_dashboard/frontend/app.js

// --- Sidebar navigation ---
document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`panel-${btn.dataset.panel}`).classList.add("active");
  });
});

function renderJson(elementId, data) {
  document.getElementById(elementId).textContent = JSON.stringify(data, null, 2);
}

function renderError(elementId, error) {
  document.getElementById(elementId).textContent = `Error: ${error}`;
}

// --- T1: Performance Prediction ---
document.getElementById("form-t1").addEventListener("submit", async (e) => {
  e.preventDefault();
  const formData = new FormData(e.target);
  const body = Object.fromEntries([...formData.entries()].map(([k, v]) => [k, parseFloat(v)]));

  try {
    const response = await fetch("/t1/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed");
    renderJson("result-t1", data);
  } catch (err) {
    renderError("result-t1", err.message);
  }
});

// --- T2: Sentiment Analysis ---
document.getElementById("form-t2").addEventListener("submit", async (e) => {
  e.preventDefault();
  const formData = new FormData(e.target);
  const body = { text: formData.get("text") };

  try {
    const response = await fetch("/t2/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed");
    renderJson("result-t2", data);
  } catch (err) {
    renderError("result-t2", err.message);
  }
});
