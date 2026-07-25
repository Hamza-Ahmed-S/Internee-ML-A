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

function renderError(elementId, error) {
  document.getElementById(elementId).textContent = `Error: ${error}`;
}

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = String(value);
  return div.innerHTML;
}

function categoryLabel(category) {
  const labels = { excel: "Excelling", "on-track": "On Track", struggling: "Struggling" };
  return labels[category] || category;
}

const VALID_CATEGORIES = new Set(["excel", "on-track", "struggling"]);
const VALID_SENTIMENTS = new Set(["positive", "neutral", "negative"]);

const charts = {};

function renderChart(panelId, config) {
  const wrap = document.getElementById(`chart-wrap-${panelId}`);
  const canvas = document.getElementById(`chart-${panelId}`);
  wrap.hidden = false;
  if (charts[panelId]) {
    charts[panelId].destroy();
  }
  charts[panelId] = new Chart(canvas, config);
}

function buildScoreCard(title, predictedScore, category) {
  const card = document.createElement("div");
  card.className = "result-card";

  const heading = document.createElement("h3");
  heading.textContent = title;

  const scoreLine = document.createElement("p");
  scoreLine.className = "big-stat";
  scoreLine.textContent = `${predictedScore.toFixed(1)} / 100`;

  const badge = document.createElement("p");
  badge.className = "status-badge";
  // Only apply the category-specific style class for known categories, so an
  // unexpected backend value can't be used to construct an arbitrary class
  // name; textContent (not innerHTML) is used throughout so nothing here is
  // ever parsed as HTML regardless of what the backend sends.
  if (VALID_CATEGORIES.has(category)) {
    badge.classList.add(`status-${category}`);
  }
  badge.textContent = categoryLabel(category);

  card.append(heading, scoreLine, badge);
  return card;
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

    const rf = data.random_forest;
    const xgb = data.xgboost;
    const resultEl = document.getElementById("result-t1");
    resultEl.replaceChildren(
      buildScoreCard("Random Forest", rf.predicted_score, rf.category),
      buildScoreCard("XGBoost", xgb.predicted_score, xgb.category),
    );

    renderChart("t1", {
      type: "bar",
      data: {
        labels: ["Random Forest", "XGBoost"],
        datasets: [{
          label: "Predicted score (out of 100)",
          data: [rf.predicted_score, xgb.predicted_score],
          backgroundColor: ["#5b5bf5", "#8a8af8"],
          borderRadius: 6,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: { y: { beginAtZero: true, max: 100 } },
        plugins: { legend: { display: false } },
      },
    });
  } catch (err) {
    renderError("result-t1", err.message);
  }
});

// --- T2: Sentiment Analysis ---
document.querySelectorAll(".example-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelector('#form-t2 textarea[name="text"]').value = btn.dataset.text;
  });
});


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

    const resultEl = document.getElementById("result-t2");
    resultEl.replaceChildren();

    const sentimentLine = document.createElement("p");
    const sentimentLabel = document.createElement("strong");
    sentimentLabel.textContent = "Sentiment: ";
    const sentimentBadge = document.createElement("span");
    sentimentBadge.className = "status-badge";
    if (VALID_SENTIMENTS.has(data.sentiment)) {
      sentimentBadge.classList.add(`sentiment-${data.sentiment}`);
    }
    sentimentBadge.textContent = data.sentiment;
    sentimentLine.append(sentimentLabel, sentimentBadge);

    const topicsLine = document.createElement("p");
    const topicsLabel = document.createElement("strong");
    topicsLabel.textContent = "Topics mentioned: ";
    topicsLine.appendChild(topicsLabel);
    if (data.topics.length) {
      data.topics.forEach((topic) => {
        const tag = document.createElement("span");
        tag.className = "tag";
        tag.textContent = topic;
        topicsLine.appendChild(tag);
      });
    } else {
      const emptyNote = document.createElement("em");
      emptyNote.textContent = "No specific topic detected";
      topicsLine.appendChild(emptyNote);
    }

    resultEl.append(sentimentLine, topicsLine);

    const sentimentColors = { positive: "#2fa360", neutral: "#d4a017", negative: "#c23d3d" };
    renderChart("t2", {
      type: "doughnut",
      data: {
        labels: ["Positive", "Neutral", "Negative"],
        datasets: [{
          data: [
            data.sentiment === "positive" ? 1 : 0,
            data.sentiment === "neutral" ? 1 : 0,
            data.sentiment === "negative" ? 1 : 0,
          ],
          backgroundColor: [sentimentColors.positive, sentimentColors.neutral, sentimentColors.negative],
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "bottom" } },
      },
    });
  } catch (err) {
    renderError("result-t2", err.message);
  }
});

// --- T3: Learning Path Recommendation ---
async function loadT3Interns() {
  const response = await fetch("/t3/interns");
  const data = await response.json();
  const select = document.getElementById("t3-intern-select");
  data.intern_ids.forEach((id) => {
    const option = document.createElement("option");
    option.value = id;
    option.textContent = `Intern ${id}`;
    select.appendChild(option);
  });
}
loadT3Interns();

document.getElementById("form-t3").addEventListener("submit", async (e) => {
  e.preventDefault();
  const formData = new FormData(e.target);
  const body = {
    intern_id: parseInt(formData.get("intern_id"), 10),
    n: parseInt(formData.get("n"), 10),
  };

  try {
    const response = await fetch("/t3/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed");

    const rows = data.recommendations
      .map((r) => `<tr><td>${escapeHtml(r.title)}</td><td>${escapeHtml(r.topic)}</td><td>${escapeHtml(r.difficulty)}</td><td>${r.predicted_score.toFixed(2)}</td></tr>`)
      .join("");
    document.getElementById("result-t3").innerHTML =
      `<table><tr><th>Title</th><th>Topic</th><th>Difficulty</th><th>Score</th></tr>${rows}</table>`;

    renderChart("t3", {
      type: "bar",
      data: {
        labels: data.recommendations.map((r) => r.title),
        datasets: [{
          label: "Predicted fit score",
          data: data.recommendations.map((r) => r.predicted_score),
          backgroundColor: "#5b5bf5",
          borderRadius: 6,
        }],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
      },
    });
  } catch (err) {
    renderError("result-t3", err.message);
  }
});

// --- T4: Interview Question Generator ---
document.getElementById("form-t4").addEventListener("submit", async (e) => {
  e.preventDefault();
  const formData = new FormData(e.target);
  const body = {
    role: formData.get("role"),
    tech_skills: formData.get("tech_skills").split(",").map((s) => s.trim()).filter(Boolean),
    experience_level: formData.get("experience_level"),
    focus_topics: formData.get("focus_topics").split(",").map((s) => s.trim()).filter(Boolean),
  };

  document.getElementById("result-t4").textContent = "Generating (calling OpenRouter)...";
  try {
    const response = await fetch("/t4/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed");

    const rows = data.questions
      .map((q) => `<tr><td>${escapeHtml(q.question)}</td><td>${escapeHtml(q.category)}</td><td>${escapeHtml(q.difficulty)}</td></tr>`)
      .join("");
    document.getElementById("result-t4").innerHTML =
      `<table><tr><th>Question</th><th>Category</th><th>Difficulty</th></tr>${rows}</table>`;
  } catch (err) {
    renderError("result-t4", err.message);
  }
});

// --- T5: Skill Gap Analysis ---
async function loadT5Skills() {
  const response = await fetch("/t5/skills");
  const data = await response.json();
  const container = document.getElementById("t5-skills-checklist");
  data.skills.forEach((skill) => {
    const label = document.createElement("label");
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.name = "skills";
    checkbox.value = skill;
    label.appendChild(checkbox);
    label.appendChild(document.createTextNode(` ${skill}`));
    container.appendChild(label);
  });
}
loadT5Skills();

document.getElementById("form-t5").addEventListener("submit", async (e) => {
  e.preventDefault();
  const checked = [...document.querySelectorAll('#t5-skills-checklist input:checked')].map((cb) => cb.value);
  const body = { skills: checked };

  try {
    const response = await fetch("/t5/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed");

    const gapsHtml = data.missing_skills.length
      ? Object.entries(data.suggested_trainings)
          .map(([skill, training]) => `<li><strong>${escapeHtml(skill)}</strong>: ${escapeHtml(training)}</li>`)
          .join("")
      : "";

    document.getElementById("result-t5").innerHTML = `
      <p><strong>Best-fit role:</strong> ${escapeHtml(data.matched_role)}</p>
      ${
        data.missing_skills.length
          ? `<p><strong>Skill gaps found:</strong></p><ul>${gapsHtml}</ul>`
          : "<p>No skill gaps found — all required skills are covered.</p>"
      }
    `;

    const haveCount = checked.length;
    const missingCount = data.missing_skills.length;
    renderChart("t5", {
      type: "doughnut",
      data: {
        labels: ["Skills you have", "Missing for this role"],
        datasets: [{
          data: [haveCount, missingCount],
          backgroundColor: ["#2fa360", "#c23d3d"],
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "bottom" } },
      },
    });
  } catch (err) {
    renderError("result-t5", err.message);
  }
});

// --- T6: Support Chatbot ---
document.getElementById("form-t6").addEventListener("submit", async (e) => {
  e.preventDefault();
  const formData = new FormData(e.target);
  const query = formData.get("query");
  const log = document.getElementById("t6-log");

  const youLine = document.createElement("div");
  youLine.className = "you";
  youLine.textContent = `You: ${query}`;
  log.appendChild(youLine);

  e.target.reset();

  try {
    const response = await fetch("/t6/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed");

    const botLine = document.createElement("div");
    botLine.className = "bot";
    botLine.textContent = `Bot: ${data.answer}`;
    log.appendChild(botLine);
  } catch (err) {
    const errLine = document.createElement("div");
    errLine.className = "bot";
    errLine.textContent = `Bot error: ${err.message}`;
    log.appendChild(errLine);
  }

  log.scrollTop = log.scrollHeight;
});
