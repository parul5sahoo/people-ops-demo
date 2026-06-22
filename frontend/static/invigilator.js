/*
 * Copyright 2026 Google LLC
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     https://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

// ==========================================================================
// Recruiter Console State Management
// ==========================================================================
let activeMonitoredSessionId = null;
let pollingSessionsIntervalId = null;
let pollingTelemetryIntervalId = null;

// ==========================================================================
// Initialization
// ==========================================================================
document.addEventListener("DOMContentLoaded", () => {
  // 1. Initial loads
  fetchCandidateLists();
  fetchCandidateSessions();

  // 2. Start polling the session listings every 3 seconds
  pollingSessionsIntervalId = setInterval(fetchCandidateSessions, 3000);
});

// ==========================================================================
// Tab Navigation Switcher
// ==========================================================================
function switchTab(tabName) {
  const btnScheduler = document.getElementById("tab-btn-scheduler");
  const btnMatcher = document.getElementById("tab-btn-matcher");
  const paneScheduler = document.getElementById("pane-scheduler");
  const paneMatcher = document.getElementById("pane-matcher");

  if (tabName === "scheduler") {
    btnScheduler.classList.add("active");
    btnMatcher.classList.remove("active");
    paneScheduler.classList.add("active");
    paneScheduler.style.display = "flex";
    paneMatcher.classList.remove("active");
    paneMatcher.style.display = "none";
  } else if (tabName === "matcher") {
    btnScheduler.classList.remove("active");
    btnMatcher.classList.add("active");
    paneScheduler.classList.remove("active");
    paneScheduler.style.display = "none";
    paneMatcher.classList.add("active");
    paneMatcher.style.display = "flex";
  }
}

// ==========================================================================
// Populators (API: GET /api/recruiter/candidates)
// ==========================================================================
async function fetchCandidateLists() {
  try {
    const res = await fetch("/api/recruiter/candidates");
    if (!res.ok) throw new Error("Could not retrieve candidate reference lists.");
    
    const data = await res.json();
    populateSelectDropdown("select-resume", data.resumes, "candidate");
    populateSelectDropdown("select-profile", data.profiles, "benchmark profile");
  } catch (err) {
    console.error("Error loading candidate lists:", err);
  }
}

function populateSelectDropdown(selectId, items, label) {
  const el = document.getElementById(selectId);
  el.innerHTML = `<option value="">Select ${label}...</option>`;
  
  if (items && items.length > 0) {
    items.forEach(item => {
      const option = document.createElement("option");
      if (typeof item === "object" && item !== null) {
        option.value = item.id;
        const name = item.id
          .split("_")
          .map(w => w.charAt(0).toUpperCase() + w.slice(1))
          .join(" ");
        option.textContent = item.role ? `${name} (${item.role})` : name;
      } else {
        option.value = item;
        // Prettify name e.g. jane_smith -> Jane Smith
        option.textContent = item
          .split("_")
          .map(w => w.charAt(0).toUpperCase() + w.slice(1))
          .join(" ");
      }
      el.appendChild(option);
    });
  }
}


// ==========================================================================
// Session Listings (API: GET /api/recruiter/sessions)
// ==========================================================================
async function fetchCandidateSessions() {
  try {
    const res = await fetch("/api/recruiter/sessions");
    if (!res.ok) throw new Error("Could not fetch monitored candidate sessions.");
    
    const data = await res.json();
    renderSessionsList(data.sessions);
  } catch (err) {
    console.error("Error loading active sessions:", err);
  }
}

function renderSessionsList(sessions) {
  const container = document.getElementById("sessions-list-container");
  
  if (!sessions || sessions.length === 0) {
    container.innerHTML = `
      <div style="text-align: center; color: var(--text-dark); font-size: 11.5px; padding: 30px 10px;">
        <i class="fa-solid fa-microphone-slash" style="font-size: 24px; color: rgba(255,255,255,0.02); margin-bottom: 10px; display: block;"></i>
        <p>No active assessment sessions found.</p>
        <p style="font-size: 9.5px; margin-top: 5px; color: var(--text-dark);">Start a candidate session in the Candidate Room to view live telemetry here.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = "";
  sessions.forEach(session => {
    const row = document.createElement("div");
    row.className = `session-item-row${session.session_id === activeMonitoredSessionId ? " selected-monitored" : ""}`;
    row.onclick = () => monitorSession(session.session_id);

    const isCompleted = session.status === "Completed";
    const statusColor = isCompleted ? "var(--color-green)" : "var(--accent-cyan)";
    const scoreColor = session.score >= 70 ? "var(--color-green)" : (session.score >= 50 ? "var(--accent-cyan)" : "var(--color-red)");

    row.innerHTML = `
      <div style="display: flex; flex-direction: column; gap: 4px; overflow: hidden; flex-grow: 1;">
        <div style="display: flex; align-items: center; gap: 8px;">
          <h4 style="font-family: var(--font-heading); font-size: 13.5px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--text-main); margin-bottom: 0;">
            ${session.candidate_name}
          </h4>
          <span style="font-size: 8px; font-weight: 700; padding: 1px 5px; border-radius: 4px; border: 1px solid ${statusColor}; color: ${statusColor}; text-transform: uppercase;">
            ${session.status}
          </span>
        </div>
        <p style="font-size: 10.5px; color: var(--text-muted); text-overflow: ellipsis; overflow: hidden; white-space: nowrap;">
          ${session.target_role}
        </p>
        <span style="font-family: monospace; font-size: 9.5px; color: var(--text-dark);">${session.session_id}</span>
      </div>
      <div style="text-align: right; margin-left: 10px; flex-shrink: 0;">
        <span style="font-family: var(--font-heading); font-size: 18px; font-weight: 800; color: ${scoreColor};">
          ${session.score}%
        </span>
        <p style="font-size: 9px; color: var(--text-dark); text-transform: uppercase; font-weight: 600;">Match</p>
      </div>
    `;
    container.appendChild(row);
  });
}

// ==========================================================================
// Telemetry Live Polling (API: GET /api/session/{session_id})
// ==========================================================================
function monitorSession(sessionId) {
  if (pollingTelemetryIntervalId) {
    clearInterval(pollingTelemetryIntervalId);
  }

  activeMonitoredSessionId = sessionId;
  
  // Highlight selection in lists
  const rows = document.querySelectorAll(".session-item-row");
  rows.forEach(row => row.classList.remove("selected-monitored"));
  fetchCandidateSessions(); // triggers quick rerender with highlighted class

  // Enable controls
  document.getElementById("btn-end-session").removeAttribute("disabled");
  
  // Display analytics pane
  document.getElementById("telemetry-placeholder").style.display = "none";
  document.getElementById("telemetry-content").style.display = "flex";
  document.getElementById("active-live-badge").style.display = "flex";

  // Immediate fetch, then poll
  pollTelemetry();
  pollingTelemetryIntervalId = setInterval(pollTelemetry, 2000);
}

function manualMonitorSession() {
  const code = document.getElementById("manual-session-id").value.trim();
  if (code === "") {
    alert("Please enter a valid session code first.");
    return;
  }
  monitorSession(code);
}

async function pollTelemetry() {
  if (!activeMonitoredSessionId) return;

  try {
    const res = await fetch(`/api/session/${activeMonitoredSessionId}`);
    if (res.status === 404) {
      // Session expired/not found
      console.warn("Session not found during telemetry poll.");
      stopMonitoring();
      return;
    }
    if (!res.ok) throw new Error("Telemetry polling failed.");

    const session = await res.json();
    updateTelemetryUI(session);

  } catch (err) {
    console.error("Telemetry poll exception:", err);
  }
}

function stopMonitoring() {
  if (pollingTelemetryIntervalId) {
    clearInterval(pollingTelemetryIntervalId);
    pollingTelemetryIntervalId = null;
  }
  activeMonitoredSessionId = null;
  document.getElementById("btn-end-session").setAttribute("disabled", "true");
  document.getElementById("telemetry-placeholder").style.display = "block";
  document.getElementById("telemetry-content").style.display = "none";
  document.getElementById("active-live-badge").style.display = "none";
  fetchCandidateSessions();
}

function updateTelemetryUI(session) {
  // Candidate Header
  document.getElementById("mon-cand-name").textContent = session.candidate_name;
  document.getElementById("mon-cand-role").textContent = session.target_role;
  document.getElementById("mon-session-id").textContent = activeMonitoredSessionId;
  
  const isCompleted = session.status === "Completed";
  const statusEl = document.getElementById("mon-session-status");
  statusEl.textContent = session.status;
  if (isCompleted) {
    statusEl.style.color = "var(--color-green)";
    document.getElementById("active-live-badge").style.display = "none";
    document.getElementById("btn-end-session").setAttribute("disabled", "true");
    
    // Stop polling since it's completed and finalized
    if (pollingTelemetryIntervalId) {
      clearInterval(pollingTelemetryIntervalId);
      pollingTelemetryIntervalId = null;
    }
  } else {
    statusEl.style.color = "var(--accent-cyan)";
    document.getElementById("active-live-badge").style.display = "flex";
    document.getElementById("btn-end-session").removeAttribute("disabled");
  }

  // Sentiment
  const sentiment = session.sentiment || "Neutral";
  document.getElementById("mon-sentiment").textContent = sentiment;
  const dot = document.getElementById("mon-sentiment-dot");
  if (sentiment === "Positive") {
    dot.className = "pulse-dot green";
  } else if (sentiment === "Apprehensive") {
    dot.className = "pulse-dot red";
  } else {
    dot.className = "pulse-dot blue";
  }

  // Dynamic Gauges / Score sliders
  const scores = session.scores || { skills: 10, experience: 10, communication: 10, fit: 10 };
  
  updateGauge("skills", scores.skills);
  updateGauge("experience", scores.experience);
  updateGauge("communication", scores.communication);
  updateGauge("fit", scores.fit);

  // Transcripts list
  const transcriptContainer = document.getElementById("live-transcripts-feed");
  if (!session.transcript || session.transcript.length === 0) {
    transcriptContainer.innerHTML = `<div style="text-align: center; color: var(--text-dark); padding: 20px 0; font-style: italic;">No transcript messages yet. Interview is waiting to begin.</div>`;
  } else {
    transcriptContainer.innerHTML = "";
    session.transcript.forEach(t => {
      const msgDiv = document.createElement("div");
      msgDiv.style.padding = "6px 8px";
      msgDiv.style.borderRadius = "6px";
      msgDiv.style.background = t.type === "bot" ? "rgba(255,255,255,0.01)" : "rgba(72, 202, 228, 0.04)";
      
      const icon = t.type === "bot" ? "fa-microphone" : "fa-user";
      const name = t.sender || (t.type === "bot" ? "AI Recruiter" : "Candidate");
      const nameColor = t.type === "bot" ? "var(--accent-cyan)" : "var(--accent-purple)";

      msgDiv.innerHTML = `
        <div style="font-weight: 700; font-size: 10px; color: ${nameColor}; display: flex; align-items: center; gap: 4px; margin-bottom: 2px;">
          <i class="fa-solid ${icon}"></i> ${name}
        </div>
        <div style="color: var(--text-main); word-break: break-word;">${t.text}</div>
      `;
      transcriptContainer.appendChild(msgDiv);
    });
    // Auto scroll transcript feed to bottom
    transcriptContainer.scrollTop = transcriptContainer.scrollHeight;
  }

  // Scorecard box
  const scorecard = document.getElementById("final-scorecard-panel");
  if (isCompleted && session.summary) {
    scorecard.style.display = "block";
    document.getElementById("card-avg-score").textContent = `${session.summary.avg_score}%`;
    
    const recBadge = document.getElementById("card-recommendation");
    const rec = session.summary.recommendation || "PROCEED";
    recBadge.textContent = rec;
    if (rec.includes("STRONG")) {
      recBadge.className = "rubric-badge cyan";
      recBadge.style.background = "rgba(72, 202, 228, 0.15)";
      recBadge.style.color = "#90f1fc";
    } else if (rec.includes("NOT")) {
      recBadge.className = "rubric-badge red";
      recBadge.style.background = "rgba(255, 42, 84, 0.15)";
      recBadge.style.color = "#ff85a1";
    } else {
      recBadge.className = "rubric-badge purple";
      recBadge.style.background = "rgba(157, 78, 221, 0.15)";
      recBadge.style.color = "#d08ffc";
    }

    const insightsContainer = document.getElementById("card-insights");
    insightsContainer.innerHTML = "";
    if (session.summary.insights && session.summary.insights.length > 0) {
      session.summary.insights.forEach(ins => {
        const li = document.createElement("li");
        li.innerHTML = ins;
        insightsContainer.appendChild(li);
      });
    } else {
      insightsContainer.innerHTML = "<li>Evaluation successfully completed.</li>";
    }
  } else {
    scorecard.style.display = "none";
  }
}

function updateGauge(metricName, value) {
  const bar = document.getElementById(`score-bar-${metricName}`);
  const label = document.getElementById(`score-val-${metricName}`);
  if (bar && label) {
    bar.style.width = `${value}%`;
    label.textContent = `${value}%`;
  }
}

// ==========================================================================
// Operations Actions (API: POST /api/session/{session_id}/end)
// ==========================================================================
async function triggerEndSession() {
  if (!activeMonitoredSessionId) return;

  if (!confirm("Are you sure you want to end this candidate assessment and compile the final scorecard?")) {
    return;
  }

  try {
    const res = await fetch(`/api/session/${activeMonitoredSessionId}/end`, {
      method: "POST"
    });
    if (!res.ok) throw new Error("Failed to end session on the backend.");
    
    const data = await res.json();
    
    // Stop standard polling loop, trigger a manual scorecard render instantly
    if (pollingTelemetryIntervalId) {
      clearInterval(pollingTelemetryIntervalId);
      pollingTelemetryIntervalId = null;
    }
    
    // Refresh sessions list
    fetchCandidateSessions();
    
    // Pull full final state once to render scorecard perfectly
    pollTelemetry();

  } catch (err) {
    console.error("Error ending session:", err);
    alert("Could not terminate session successfully.");
  }
}

// ==========================================================================
// Avery Auto-Scheduler (API: POST /api/chat)
// ==========================================================================
async function sendSchedulerMessage() {
  const inputEl = document.getElementById("scheduler-text-input");
  const text = inputEl.value.trim();
  if (text === "") return;

  inputEl.value = "";
  addSchedulerChatBubble("You", text, "user");

  // Show Avery is typing
  const container = document.getElementById("scheduler-chat-log");
  const loadingDiv = document.createElement("div");
  loadingDiv.className = "message message-bot";
  loadingDiv.id = "scheduler-typing-indicator";
  loadingDiv.innerHTML = `
    <div class="avatar"><i class="fa-solid fa-calendar-check" style="color: var(--accent-cyan);"></i></div>
    <div class="message-content">
      <span class="sender-name">Avery Operations Assistant</span>
      <div class="text" style="display: flex; gap: 4px; padding: 4px 6px;">
        <span class="typing-dot" style="width:6px;height:6px;background:#9fa6b2;border-radius:50%;animation:dot-blink 1.4s infinite;animation-delay:0s"></span>
        <span class="typing-dot" style="width:6px;height:6px;background:#9fa6b2;border-radius:50%;animation:dot-blink 1.4s infinite;animation-delay:0.2s"></span>
        <span class="typing-dot" style="width:6px;height:6px;background:#9fa6b2;border-radius:50%;animation:dot-blink 1.4s infinite;animation-delay:0.4s"></span>
      </div>
    </div>
  `;
  container.appendChild(loadingDiv);
  container.scrollTop = container.scrollHeight;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        session_id: "scheduler_ops_session" // isolated scheduler thread
      })
    });
    
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    
    // Remove indicator
    const typingIndicator = document.getElementById("scheduler-typing-indicator");
    if (typingIndicator) typingIndicator.remove();

    addSchedulerChatBubble("Avery Operations Assistant", data.response, "bot");

  } catch (err) {
    console.error("Scheduler error:", err);
    const typingIndicator = document.getElementById("scheduler-typing-indicator");
    if (typingIndicator) typingIndicator.remove();

    addSchedulerChatBubble("Avery Operations Assistant", "My apologies. I had trouble connecting to the talent operations scheduler service. Please try again shortly.", "bot");
  }
}

function addSchedulerChatBubble(sender, text, type) {
  const container = document.getElementById("scheduler-chat-log");
  const bubble = document.createElement("div");
  bubble.className = `message-${type}`;

  const icon = type === "bot" ? "fa-calendar-check" : "fa-user-tie";
  const iconColor = type === "bot" ? "var(--accent-cyan)" : "var(--accent-purple)";

  // Format any raw line breaks
  const formattedText = text.replace(/\n/g, "<br>");

  bubble.innerHTML = `
    <div class="avatar"><i class="fa-solid ${icon}" style="color: ${iconColor};"></i></div>
    <div class="message-content">
      <span class="sender-name">${sender}</span>
      <div class="text">${formattedText}</div>
    </div>
  `;
  container.appendChild(bubble);
  container.scrollTop = container.scrollHeight;
}

// ==========================================================================
// Resume Matcher RAG Comparator (API: POST /api/chat invoking sub-agent tool)
// ==========================================================================
async function runResumeComparison() {
  const candidateSelected = document.getElementById("select-resume").value;
  const profileSelected = document.getElementById("select-profile").value;

  if (!candidateSelected || !profileSelected) {
    alert("Please select both a candidate resume and a benchmark profile to compare.");
    return;
  }

  const placeholder = document.getElementById("matcher-placeholder");
  const reportBox = document.getElementById("matcher-report-content");
  
  // Show spinner
  placeholder.innerHTML = `
    <div style="text-align: center; color: var(--text-muted); padding: 40px 0;">
      <i class="fa-solid fa-circle-notch fa-spin" style="font-size: 32px; color: var(--accent-purple); margin-bottom: 12px;"></i>
      <h3 style="font-size: 13px; font-weight: 600; color: var(--text-main); margin-bottom: 4px;">Analyzing Skills Match...</h3>
      <p style="font-size: 10.5px; max-width: 250px; margin: auto;">Avery is comparing the resume with top performer benchmarks in the RAG corpus. This may take up to 15 seconds...</p>
    </div>
  `;
  placeholder.style.display = "block";
  reportBox.style.display = "none";

  // Formulate a very clean directive for the multi-agent system to invoke compare_candidate_resume tool
  const prompt = `Compare candidate resume ${candidateSelected} with top performer ${profileSelected}`;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: prompt,
        session_id: "resume_matcher_ops_session" // isolated matching thread
      })
    });

    if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
    const data = await res.json();

    // Render results
    placeholder.style.display = "none";
    reportBox.style.display = "block";
    
    // Parse response into pretty HTML layout
    reportBox.innerHTML = parseMarkdownToHtml(data.response);

  } catch (err) {
    console.error("Resume comparison error:", err);
    placeholder.innerHTML = `
      <div style="text-align: center; color: var(--color-red); padding: 40px 0;">
        <i class="fa-solid fa-triangle-exclamation" style="font-size: 32px; margin-bottom: 12px;"></i>
        <h3 style="font-size: 13px; font-weight: 600; margin-bottom: 4px;">Comparison Failed</h3>
        <p style="font-size: 10.5px; max-width: 250px; margin: auto;">Could not generate skills overlap report. Check server logs and API parameters.</p>
        <button class="btn btn-secondary" onclick="runResumeComparison()" style="padding: 6px 12px; margin-top: 15px; font-size: 11px; margin: 15px auto 0 auto;">Retry Matching</button>
      </div>
    `;
    placeholder.style.display = "block";
    reportBox.style.display = "none";
  }
}

/**
 * Super lightweight parser to render standard Gemini markdown structures inside the comparator report box beautifully.
 */
function parseMarkdownToHtml(text) {
  if (!text) return "No report generated.";

  let html = text;

  // Replace header levels (e.g. ### Header -> <h3>Header</h3>)
  html = html.replace(/###\s+(.+)/g, "<h3>$1</h3>");
  html = html.replace(/####\s+(.+)/g, "<h4>$1</h4>");
  
  // Replace bold markers (e.g. **Bold** -> <strong>Bold</strong>)
  html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");

  // Format list bullet lines (e.g. * Item or - Item -> <li>Item</li>)
  // Group consecutive bullets into <ul> systems
  const lines = html.split("\n");
  let inList = false;
  let formattedLines = [];

  lines.forEach(line => {
    const trimmed = line.trim();
    if (trimmed.startsWith("* ") || trimmed.startsWith("- ")) {
      if (!inList) {
        formattedLines.push("<ul>");
        inList = true;
      }
      formattedLines.push(`<li>${trimmed.substring(2)}</li>`);
    } else {
      if (inList) {
        formattedLines.push("</ul>");
        inList = false;
      }
      // Keep normal paragraphs
      if (trimmed !== "") {
        // Avoid packing headers or other existing HTML tags in <p>
        if (trimmed.startsWith("<h3") || trimmed.startsWith("<h4") || trimmed.startsWith("<ul") || trimmed.startsWith("<li")) {
          formattedLines.push(trimmed);
        } else {
          formattedLines.push(`<p>${trimmed}</p>`);
        }
      }
    }
  });

  if (inList) {
    formattedLines.push("</ul>");
  }

  return formattedLines.join("\n");
}
