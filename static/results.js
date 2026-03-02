const urlParams = new URLSearchParams(window.location.search);
const query = urlParams.get("q");

if (!query) {
  window.location.href = "/";
}

const loadingState = document.getElementById("loading-state");
const viewDashboard = document.getElementById("view-dashboard");
const dashboardTitle = document.getElementById("dashboard-title");
const aiSummaryText = document.getElementById("ai-summary-text");
const cardsContainer = document.getElementById("cards-container");

setTimeout(() => {
  loadingState.style.display = "none";
  viewDashboard.style.display = "flex";

  const serverResponse = window.RESULTS_DATA?.response ?? "";
  const serverClasses = window.RESULTS_DATA?.classes ?? [];

  dashboardTitle.textContent = query
    ? `Results for "${query}"`
    : "Recommended Classes";

  aiSummaryText.textContent = serverResponse || "No insights available.";

  document.getElementById("class-count").textContent = serverClasses.length;

  renderCards(serverClasses);
}, 800);

function ratingColor(value) {
  if (value >= 4) return "var(--success-bar)";
  if (value >= 2.5) return "var(--ucla-gold-dark)";
  return "var(--danger-bar)";
}

function renderCards(classes) {
  cardsContainer.innerHTML = "";

  if (classes.length === 0) {
    cardsContainer.innerHTML =
      '<p style="color:var(--text-muted);text-align:center;grid-column:1/-1;padding:3rem 0;">No classes found. Try a different search.</p>';
    return;
  }

  classes.forEach((cls) => {
    const name = typeof cls === "string" ? cls : (cls.class_name ?? cls.course_name ?? "");
    const professor = cls.professor ?? "—";
    const hasRatings =
      cls.clarity != null || cls.helpfulness != null || cls.easiness != null;
    const ratings = [
      { label: "Clarity", value: cls.clarity },
      { label: "Helpfulness", value: cls.helpfulness },
      { label: "Easiness", value: cls.easiness },
    ];

    const ratingBarsHTML = hasRatings
      ? ratings
          .map((r) => {
            const val = r.value ?? 0;
            const pct = ((val / 5) * 100).toFixed(0);
            const color = ratingColor(val);
            return `
          <div class="rating-row">
            <span class="rating-label">${r.label}</span>
            <div class="rating-bar-bg">
              <div class="rating-bar-fill" style="width:${pct}%;background:${color}"></div>
            </div>
            <span class="rating-value">${Number(val).toFixed(1)}</span>
          </div>`;
          })
          .join("")
      : "";

    const cardHTML = `
      <div class="class-card">
        <div class="card-header">
          <div class="course-title-group">
            <h2>${name}</h2>
          </div>
        </div>
        <div class="course-desc">
          <span class="detail-icon">👤</span> ${professor}
        </div>

        ${hasRatings ? `<div class="ratings-block">${ratingBarsHTML}</div>` : ""}

        <div class="card-footer">
          <div class="workload-tag">
            <span class="detail-icon">📚</span>
            <span>Workload: <strong>${cls.workload ?? "—"}</strong></span>
          </div>
        </div>
      </div>`;

    cardsContainer.innerHTML += cardHTML;
  });
}
