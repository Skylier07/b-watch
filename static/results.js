//Grab the search query from the URL
const urlParams = new URLSearchParams(window.location.search);
const query = urlParams.get("q");

if (!query) {
  window.location.href = "index.html";
}

const upperQuery = query.toUpperCase();

// DOM Elements
const loadingState = document.getElementById("loading-state");
const viewDashboard = document.getElementById("view-dashboard");
const dashboardTitle = document.getElementById("dashboard-title");
const aiSummaryText = document.getElementById("ai-summary-text");
const cardsContainer = document.getElementById("cards-container");

// Mock Data Array
const mockClasses = [
  {
    code: "CS 31",
    section: "Lec 1",
    title: "Intro to Computer Science I",
    status: "Full",
    openSeats: 0,
    totalSeats: 120,
    waitlist: "5 on waitlist",
    instructor: "Smallberg, D.A.",
    time: "MWF 9:00–10:50 AM",
    location: "Boelter Hall 3400",
  },
  {
    code: "CS 131",
    section: "Lec 1",
    title: "Programming Languages",
    status: "Open",
    openSeats: 27,
    totalSeats: 120,
    waitlist: "",
    instructor: "Eggert, P.R.",
    time: "TR 10:00–11:50 AM",
    location: "Moore Hall 100",
  },
  {
    code: "MATH 31B",
    section: "Lec 2",
    title: "Integration and Infinite Series",
    status: "Open",
    openSeats: 55,
    totalSeats: 200,
    waitlist: "",
    instructor: "Gleason, J.",
    time: "MWF 2:00–2:50 PM",
    location: "MS 4000A",
  },
];

setTimeout(() => {
  loadingState.style.display = "none";
  viewDashboard.style.display = "flex";

  const serverResponse = window.RESULTS_DATA?.response ?? "";
  const serverClasses = window.RESULTS_DATA?.classes ?? [];

  dashboardTitle.textContent = query
    ? `Results for "${query}"`
    : "Class Availability";
  aiSummaryText.textContent = serverResponse || "Loading insights...";

  if (
    !serverResponse &&
    (upperQuery.includes("EGGERT") || upperQuery.includes("131"))
  ) {
    aiSummaryText.textContent =
      "Ah, the legendary Eggert. Expect tough exams and a heavy workload, but you'll learn a ton. The curve is generous!";
  } else if (
    !serverResponse &&
    (upperQuery.includes("CS") || upperQuery.includes("COMP"))
  ) {
    aiSummaryText.textContent =
      "BruinWalk reviews highlight that this professor is engaging, but exams can be tricky. Make sure to attend your discussion sections in Boelter!";
  } else if (!serverResponse && upperQuery.includes("MATH")) {
    aiSummaryText.textContent =
      "Solid choice. Past Bruins rate the exams as tough but fair. Office hours at the Student Math Center (SMC) will be your best friend.";
  } else if (!serverResponse) {
    aiSummaryText.textContent = `This section for ${upperQuery} has a 4.5/5 on BruinWalk. Manageable syllabus and the classroom is right by Ackerman Union!`;
  }

  // Render Cards
  renderCards();
}, 800);

// 3. Render function
function renderCards() {
  cardsContainer.innerHTML = "";
  let totalOpen = 0;

  mockClasses.forEach((cls) => {
    const isFull = cls.status === "Full";
    totalOpen += cls.openSeats;

    const statusClass = isFull ? "full" : "open";
    const badgeHtml = isFull
      ? `<div class="badge badge-full"><div class="badge-dot"></div> Full</div>`
      : `<div class="badge badge-open"><div class="badge-dot"></div> Open</div>`;

    const percentage = isFull
      ? 100
      : ((cls.totalSeats - cls.openSeats) / cls.totalSeats) * 100;

    const actionButton = isFull
      ? `<button class="action-btn btn-notify" onclick="alert('You will be notified when a seat opens in ${cls.code} ${cls.section}')">🔔 Notify Me</button>`
      : `<button class="action-btn btn-register" onclick="window.location.href='https://be.my.ucla.edu/ClassPlanner/ClassPlan.aspx'">📝 Register</button>`;

    const cardHTML = `
            <div class="class-card">
                <div class="card-header">
                    <div class="course-title-group">
                        <h2>${cls.code} <span>${cls.section}</span></h2>
                    </div>
                    ${badgeHtml}
                </div>
                <div class="course-desc">${cls.title}</div>
                
                <div class="seats-info">
                    <span class="seats-number ${statusClass}">${cls.openSeats}</span>
                    <span class="seats-total">/ ${cls.totalSeats} seats open</span>
                </div>
                
                <div class="progress-bg">
                    <div class="progress-fill ${statusClass}" style="width: ${percentage}%;"></div>
                </div>
                
                <div class="waitlist-text">${cls.waitlist}</div>
                
                <div class="card-footer">
                    <div class="card-details">
                        <div class="detail-row"><span class="detail-icon">👤</span> ${cls.instructor}</div>
                        <div class="detail-row"><span class="detail-icon">🕒</span> ${cls.time}</div>
                        <div class="detail-row"><span class="detail-icon">📍</span> ${cls.location}</div>
                    </div>
                    ${actionButton}
                </div>
            </div>
        `;

    cardsContainer.innerHTML += cardHTML;
  });

  // Update Metadata stats
  document.getElementById("section-count").innerText = mockClasses.length;
  document.getElementById("total-seats-open").innerText = totalOpen;
}
