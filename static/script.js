// script.js — wires the form to POST /api/plan and renders the response
// as boarding-pass style day cards. No frameworks, plain fetch + DOM.

const form = document.getElementById("plan-form");
const button = document.getElementById("plan-btn");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");
const emptyStateEl = document.getElementById("empty-state");

// Small icon + label per transport mode returned by estimate_transport_and_cost.
// Falls back to a generic dot if the mode isn't recognized.
const TRANSPORT_ICONS = {
  walk: "\u{1F6B6} walk",
  taxi: "\u{1F695} taxi",
  cab: "\u{1F695} cab",
  rideshare: "\u{1F697} rideshare",
  public_transit: "\u{1F68C} transit",
  "auto / bus": "\u{1F68C} auto/bus",
  "start of day": "\u{1F305} start",
};

function formatRupees(amount) {
  return `\u20B9${Math.round(amount).toLocaleString("en-IN")}`;
}

function setStatus(message, kind) {
  if (!message) {
    statusEl.hidden = true;
    statusEl.textContent = "";
    return;
  }
  statusEl.hidden = false;
  statusEl.className = `status ${kind}`;
  statusEl.textContent = message;
}

function setLoading(isLoading) {
  button.disabled = isLoading;
  button.querySelector(".btn-label").textContent = isLoading
    ? "Plotting your route…"
    : "Plan my trip";
}

function renderTrip(trip) {
  emptyStateEl.hidden = true;
  resultsEl.innerHTML = "";
  resultsEl.hidden = false;

  const heading = document.createElement("h2");
  heading.textContent = `${trip.destination} — ${trip.days.length}-day plan`;
  heading.style.fontFamily = "var(--font-display)";
  heading.style.color = "var(--text)";
  heading.style.textAlign = "center";
  heading.style.letterSpacing = "0.03em";
  heading.style.marginBottom = "0.3rem";
  resultsEl.appendChild(heading);

  const totalCost = trip.days.reduce(
    (sum, day) => sum + day.stops.reduce((s, stop) => s + (stop.cost_estimate || 0), 0),
    0
  );
  const totalEl = document.createElement("p");
  totalEl.textContent = `Estimated total: ${formatRupees(totalCost)}`;
  totalEl.style.fontFamily = "var(--font-mono)";
  totalEl.style.color = "var(--sage)";
  totalEl.style.textAlign = "center";
  totalEl.style.fontSize = "0.95rem";
  totalEl.style.marginBottom = "1.5rem";
  resultsEl.appendChild(totalEl);

  trip.days.forEach((day) => {
    const card = document.createElement("article");
    card.className = "day-card";

    const stub = document.createElement("div");
    stub.className = "day-stub";
    stub.innerHTML = `
      <span class="day-num">DAY ${String(day.day_number).padStart(2, "0")}</span>
      <span class="day-theme">${day.stops.length} stop${day.stops.length === 1 ? "" : "s"} planned</span>
    `;
    card.appendChild(stub);

    const perforation = document.createElement("div");
    perforation.className = "perforation";
    card.appendChild(perforation);

    const stopsWrap = document.createElement("div");
    stopsWrap.className = "stops";

    day.stops.forEach((stop) => {
      const row = document.createElement("div");
      row.className = "stop";

      const mode = stop.transport_mode || "";
      const modeLabel = TRANSPORT_ICONS[mode.toLowerCase()] || mode;
      const cost = typeof stop.cost_estimate === "number"
        ? formatRupees(stop.cost_estimate)
        : "—";

      row.innerHTML = `
        <div class="stop-time">${stop.time || ""}</div>
        <div class="stop-main">
          <p class="stop-name">${escapeHtml(stop.name || "Untitled stop")}</p>
          <p class="stop-why">${escapeHtml(stop.why || "")}</p>
        </div>
        <div class="stop-meta">
          <span class="transport-tag">${escapeHtml(modeLabel)}</span>
          <span class="cost-tag">${cost}</span>
        </div>
      `;
      stopsWrap.appendChild(row);
    });

    card.appendChild(stopsWrap);
    resultsEl.appendChild(card);
  });

  resultsEl.scrollIntoView({ behavior: "smooth", block: "start" });
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setStatus(null);
  resultsEl.hidden = true;

  const destination = document.getElementById("destination").value.trim();
  const numDays = document.getElementById("num_days").value;
  const budgetAmount = document.getElementById("budget_amount").value;
  const interestsRaw = document.getElementById("interests").value;
  const interests = interestsRaw
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

  if (!destination) {
    setStatus("Please enter a destination.", "error");
    return;
  }

  if (!budgetAmount || Number(budgetAmount) <= 0) {
    setStatus("Please enter a budget greater than zero.", "error");
    return;
  }

  setLoading(true);
  setStatus("Calling the planner — this can take a few seconds…", "info");

  try {
    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        destination,
        num_days: Number(numDays),
        budget_amount: Number(budgetAmount),
        interests,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      setStatus(data.error || "Something went wrong. Please try again.", "error");
      return;
    }

    setStatus(null);
    renderTrip(data);
  } catch (err) {
    setStatus("Couldn't reach the planner. Is the Flask server running?", "error");
  } finally {
    setLoading(false);
  }
});
