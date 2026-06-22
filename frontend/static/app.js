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
// Global Variables & State Management
// ==========================================================================
let isInterviewActive = false;
let isListening = false;
let isSpeaking = false;
let isVisualizing = false;
let sessionStartTime = null;
let timerInterval = null;

// Speech Synthesis (TTS) State
let ttsVoices = [];
let selectedVoice = null;
let ttsRate = 1.0;
let ttsPitch = 1.0;

// Speech Recognition (STT) State
let recognition = null;

// Session details
let candidateName = "Alex Mercer";
let targetRole = "Senior Software Engineer";
let sessionId = "session-9281";

// Real-time evaluation progression values
let scores = {
  skills: 0,
  experience: 0,
  communication: 0,
  fit: 0
};

// ==========================================================================
// Initialization
// ==========================================================================
document.addEventListener("DOMContentLoaded", () => {
  initTTS();
  initSTT();
  generateSessionId();
  
  // Collapse voice drawer by default
  toggleVoiceDrawer();
});

// Generate a random unique session reference
function generateSessionId() {
  const randNum = Math.floor(1000 + Math.random() * 9000);
  document.getElementById("interview-session").value = `session-${randNum}`;
}

// Toggle voice selector collapse
function toggleVoiceDrawer() {
  const drawer = document.getElementById("voice-selector");
  drawer.classList.toggle("collapsed");
}

// ==========================================================================
// Text-To-Speech (TTS) Engine using window.speechSynthesis
// ==========================================================================
function initTTS() {
  if (!('speechSynthesis' in window)) {
    console.warn("Speech Synthesis (TTS) is not supported in this browser.");
    return;
  }

  // Fetch available system voices (needs timeout for Chrome/Safari load delay)
  const loadVoices = () => {
    ttsVoices = window.speechSynthesis.getVoices();
    const voiceSelect = document.getElementById("tts-voice");
    voiceSelect.innerHTML = "";

    // Filter to english or high quality voices
    const filteredVoices = ttsVoices.filter(v => v.lang.startsWith("en-"));
    const displayList = filteredVoices.length > 0 ? filteredVoices : ttsVoices;

    displayList.forEach((voice, index) => {
      const option = document.createElement("option");
      option.value = index;
      option.textContent = `${voice.name} (${voice.lang})`;
      
      // Select Google US English or standard system default if possible
      if (voice.name.includes("Google US English") || voice.name.includes("Samantha")) {
        option.selected = true;
        selectedVoice = voice;
      }
      voiceSelect.appendChild(option);
    });

    if (!selectedVoice && displayList.length > 0) {
      selectedVoice = displayList[0];
    }
  };

  loadVoices();
  if (window.speechSynthesis.onvoiceschanged !== undefined) {
    window.speechSynthesis.onvoiceschanged = loadVoices;
  }
}

function changeVoice() {
  const voiceIndex = document.getElementById("tts-voice").value;
  selectedVoice = ttsVoices[voiceIndex] || null;
}

function updateTTSParams() {
  ttsRate = parseFloat(document.getElementById("tts-rate").value);
  ttsPitch = parseFloat(document.getElementById("tts-pitch").value);
  
  document.getElementById("rate-val").textContent = ttsRate.toFixed(1);
  document.getElementById("pitch-val").textContent = ttsPitch.toFixed(1);
}

// Stop current speaking
function stopSpeaking() {
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
  isSpeaking = false;
  updateVisualizerState();
}

// Speak text out loud and visually animate wave as speaking
function speakText(text) {
  if (!('speechSynthesis' in window)) return;
  
  // Clean text from markdown patterns (e.g. asterisks) before speaking
  const cleanText = text.replace(/[\*\_#`]/g, "");

  stopSpeaking();
  
  isSpeaking = true;
  updateVisualizerState();

  const utterance = new SpeechSynthesisUtterance(cleanText);
  if (selectedVoice) {
    utterance.voice = selectedVoice;
  }
  utterance.rate = ttsRate;
  utterance.pitch = ttsPitch;

  utterance.onend = () => {
    isSpeaking = false;
    updateVisualizerState();
    
    // Auto-trigger listening after bot finishes speaking! (Superb voice conversational loop!)
    if (isInterviewActive && !isListening) {
      startListening();
    }
  };

  utterance.onerror = (e) => {
    console.error("Speech Synthesis Error:", e);
    isSpeaking = false;
    updateVisualizerState();
  };

  window.speechSynthesis.speak(utterance);
}

// ==========================================================================
// Speech-To-Text (STT) Engine using webkitSpeechRecognition
// ==========================================================================
function initSTT() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    console.warn("Speech Recognition (STT) is not supported in this browser.");
    document.getElementById("voice-status-text").textContent = "Voice input unsupported. Please use text input fallback.";
    return;
  }

  recognition = new SpeechRecognition();
  recognition.continuous = false; // Stop when candidate pauses
  recognition.interimResults = false;
  recognition.lang = "en-US";

  recognition.onstart = () => {
    isListening = true;
    document.getElementById("mic-toggle-btn").classList.add("active-mic");
    document.getElementById("voice-status-text").textContent = "Listening... Speak now";
    updateVisualizerState();
  };

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    if (transcript && transcript.trim() !== "") {
      addChatMessage("Candidate", transcript, "user");
      sendQueryToBackend(transcript);
    }
  };

  recognition.onerror = (e) => {
    console.error("Speech Recognition Error:", e);
    // Ignore harmless ABORT errors from manual mic stops
    if (e.error !== "aborted") {
      document.getElementById("voice-status-text").textContent = `STT Error: ${e.error}. Try again or type manually.`;
    }
    isListening = false;
    document.getElementById("mic-toggle-btn").classList.remove("active-mic");
    updateVisualizerState();
  };

  recognition.onend = () => {
    isListening = false;
    document.getElementById("mic-toggle-btn").classList.remove("active-mic");
    if (!isSpeaking) {
      document.getElementById("voice-status-text").textContent = "Microphone idle. Click to talk.";
    }
    updateVisualizerState();
  };
}

function startListening() {
  if (!recognition) return;
  // Make sure bot is not speaking before starting listening
  stopSpeaking();
  try {
    recognition.start();
  } catch (e) {
    console.warn("STT already running:", e);
  }
}

function stopListening() {
  if (!recognition) return;
  try {
    recognition.stop();
  } catch (e) {
    console.warn("STT already stopped:", e);
  }
  isListening = false;
  document.getElementById("mic-toggle-btn").classList.remove("active-mic");
  updateVisualizerState();
}

function toggleMicrophone() {
  if (!isInterviewActive) return;
  if (isListening) {
    stopListening();
  } else {
    startListening();
  }
}

// ==========================================================================
// Dynamic Audio Wave Visualizer Animation
// ==========================================================================
function updateVisualizerState() {
  const wave = document.getElementById("visualizer-wave");
  
  if (isSpeaking) {
    wave.className = "visualizer-wave speaking";
    isVisualizing = true;
    animateVisualizer();
  } else if (isListening) {
    wave.className = "visualizer-wave listening";
    isVisualizing = true;
    animateVisualizer();
  } else {
    wave.className = "visualizer-wave";
    isVisualizing = false;
    resetVisualizerBars();
  }
}

function animateVisualizer() {
  if (!isVisualizing) return;
  const bars = document.querySelectorAll("#visualizer-wave .bar");
  
  bars.forEach(bar => {
    // Generate organic pseudo-random heights to look like real audio levels
    let minHeight = 6;
    let maxHeight = isSpeaking ? 48 : 36;
    let randHeight = Math.floor(Math.random() * (maxHeight - minHeight + 1)) + minHeight;
    bar.style.height = `${randHeight}px`;
    
    // Smooth transition
    bar.style.opacity = isSpeaking ? "0.9" : "0.7";
  });
  
  // Limit updates to screen refresh rate
  requestAnimationFrame(animateVisualizer);
}

function resetVisualizerBars() {
  const bars = document.querySelectorAll("#visualizer-wave .bar");
  bars.forEach(bar => {
    bar.style.height = "6px";
    bar.style.opacity = "0.35";
  });
}

// ==========================================================================
// Screening Session Management & State Transitions
// ==========================================================================
function startInterviewSession() {
  // Extract configuration from inputs
  candidateName = document.getElementById("candidate-name").value.trim() || "Alex Mercer";
  targetRole = document.getElementById("target-role").value.trim() || "Senior Software Engineer";
  sessionId = document.getElementById("interview-session").value.trim() || "session-default";

  if (!candidateName || !targetRole) {
    alert("Please enter candidate name and target role to begin.");
    return;
  }

  // Update UI Elements
  isInterviewActive = true;
  document.getElementById("btn-start-interview").disabled = true;
  document.getElementById("candidate-name").disabled = true;
  document.getElementById("target-role").disabled = true;
  document.getElementById("interview-session").disabled = true;
  
  document.getElementById("mic-toggle-btn").disabled = false;
  document.getElementById("manual-text-input").disabled = false;
  document.getElementById("btn-manual-send").disabled = false;
  document.getElementById("btn-end-interview").disabled = false;
  
  document.getElementById("voice-status-text").textContent = "Microphone idle. Click to talk.";
  document.getElementById("agent-pulse").className = "pulse-dot green";
  document.getElementById("agent-status").textContent = "Interview Active";

  // Start Session Timer
  sessionStartTime = Date.now();
  timerInterval = setInterval(updateSessionTimer, 1000);

  // Clear chat log and send initial greeting
  clearTranscript();
  
  const welcomeText = `Hello ${candidateName}, welcome to your screening interview for the ${targetRole} position. To start, could you please tell me about your background and some of the key technical projects you have led in your career?`;
  addChatMessage("AI Recruiter", welcomeText, "bot");
  speakText(welcomeText);
}

function endInterviewSession() {
  if (!isInterviewActive) return;

  // Clear states
  isInterviewActive = false;
  stopSpeaking();
  stopListening();
  
  clearInterval(timerInterval);

  // Disable controls
  document.getElementById("mic-toggle-btn").disabled = true;
  document.getElementById("manual-text-input").disabled = true;
  document.getElementById("btn-manual-send").disabled = true;
  document.getElementById("btn-end-interview").disabled = true;
  
  // Restore config inputs for next candidate
  document.getElementById("btn-start-interview").disabled = false;
  document.getElementById("candidate-name").disabled = false;
  document.getElementById("target-role").disabled = false;
  document.getElementById("interview-session").disabled = false;
  generateSessionId();

  document.getElementById("voice-status-text").textContent = "Screening session ended.";
  document.getElementById("agent-pulse").className = "pulse-dot blue";
  document.getElementById("agent-status").textContent = "Agent Ready";

  // Generate structured final summary
  addChatMessage("AI Recruiter", "The screening interview is now complete. Please wait a moment while I evaluate your responses and compile the screening report...", "bot");
  compileFinalEvaluationSummary();
}

function updateSessionTimer() {
  if (!sessionStartTime) return;
  const elapsedMs = Date.now() - sessionStartTime;
  const totalSeconds = Math.floor(elapsedMs / 1000);
  const minutes = Math.floor(totalSeconds / 60).toString().padStart(2, "0");
  const seconds = (totalSeconds % 60).toString().padStart(2, "0");
  document.getElementById("session-time").textContent = `${minutes}:${seconds}`;
}

// ==========================================================================
// Conversation Transcript Utility
// ==========================================================================
function addChatMessage(sender, text, type) {
  const container = document.getElementById("chat-messages-log");
  const messageDiv = document.createElement("div");
  messageDiv.className = `message message-${type}`;

  const iconClass = type === "bot" ? "fa-user-tie" : "fa-user";
  
  messageDiv.innerHTML = `
    <div class="avatar"><i class="fa-solid ${iconClass}"></i></div>
    <div class="message-content">
      <span class="sender-name">${sender}</span>
      <div class="text">${text}</div>
    </div>
  `;

  container.appendChild(messageDiv);
  container.scrollTop = container.scrollHeight;
}

function clearTranscript() {
  document.getElementById("chat-messages-log").innerHTML = "";
}

function sendManualMessage() {
  const inputEl = document.getElementById("manual-text-input");
  const text = inputEl.value.trim();
  if (text === "") return;

  inputEl.value = "";
  addChatMessage("Candidate", text, "user");
  sendQueryToBackend(text);
}

// ==========================================================================
// Backend API Query Logic
// ==========================================================================
async function sendQueryToBackend(text) {
  stopSpeaking();
  
  // Show a loading/typing indicator bubble
  const container = document.getElementById("chat-messages-log");
  const loadingDiv = document.createElement("div");
  loadingDiv.className = "message message-bot typing-indicator-bubble";
  loadingDiv.id = "bot-typing-indicator";
  loadingDiv.innerHTML = `
    <div class="avatar"><i class="fa-solid fa-user-tie"></i></div>
    <div class="message-content">
      <span class="sender-name">AI Recruiter</span>
      <div class="text" style="display: flex; gap: 4px; padding: 12px 16px;">
        <span class="typing-dot" style="width:6px;height:6px;background:#9fa6b2;border-radius:50%;animation:dot-blink 1.4s infinite;animation-delay:0s"></span>
        <span class="typing-dot" style="width:6px;height:6px;background:#9fa6b2;border-radius:50%;animation:dot-blink 1.4s infinite;animation-delay:0.2s"></span>
        <span class="typing-dot" style="width:6px;height:6px;background:#9fa6b2;border-radius:50%;animation:dot-blink 1.4s infinite;animation-delay:0.4s"></span>
      </div>
    </div>
  `;
  container.appendChild(loadingDiv);
  container.scrollTop = container.scrollHeight;

  // Add styles for typing dots if not already added
  if (!document.getElementById("typing-dot-keyframes")) {
    const style = document.createElement("style");
    style.id = "typing-dot-keyframes";
    style.innerHTML = "@keyframes dot-blink { 0%, 100% { opacity: 0.2; } 50% { opacity: 1; } }";
    document.head.appendChild(style);
  }

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        message: text,
        session_id: sessionId
      })
    });

    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status}`);
    }

    const data = await response.json();
    
    // Remove loading indicator
    const typingIndicator = document.getElementById("bot-typing-indicator");
    if (typingIndicator) typingIndicator.remove();

    const botResponse = data.response;
    addChatMessage("AI Recruiter", botResponse, "bot");
    speakText(botResponse);

    // Simulate real-time progressive evaluations based on keyword triggers
    triggerRealtimeScores(text, botResponse);

  } catch (error) {
    console.error("Failed to fetch bot response:", error);
    const typingIndicator = document.getElementById("bot-typing-indicator");
    if (typingIndicator) typingIndicator.remove();
    
    const errorText = "My apologies. I encountered an error communicating with the AI service. Could you please repeat your response?";
    addChatMessage("AI Recruiter", errorText, "bot");
    speakText(errorText);
  }
}

// ==========================================================================
// Scoring & Evaluation Analytics Engine (Simulated)
// ==========================================================================
function triggerRealtimeScores(candidateText, botResponse) {
  const normText = candidateText.toLowerCase();

  // Progress scores incrementally based on candidate keyword depth
  let skillsDelta = 0;
  let expDelta = 0;
  let commDelta = 0;
  let fitDelta = 0;

  // Skills Keywords
  if (normText.match(/(react|typescript|python|fastapi|docker|kubernetes|gcp|vertex|cloud|architect|sql|nosql|design patterns)/)) {
    skillsDelta = 15;
  }
  // Experience Keywords
  if (normText.match(/(scale|managed|led|year|history|senior|architecture|production|production|ownership|team|optimized)/)) {
    expDelta = 12;
  }
  // Fit Keywords
  if (normText.match(/(collaborate|agile|scrum|culture|growth|mentored|ownership|product|customer)/)) {
    fitDelta = 10;
  }
  // Communication
  commDelta = candidateText.length > 40 ? 15 : 5;

  // Sentiment Analysis simulation
  let sentiment = "Neutral";
  if (normText.match(/(great|perfect|excellent|love|passionate|excited|motivated|enjoy)/)) {
    sentiment = "Positive";
  } else if (normText.match(/(difficult|hard|dislike|unfortunately|sadly)/)) {
    sentiment = "Apprehensive";
  }
  document.getElementById("sentiment-val").textContent = sentiment;

  // Apply with limits (max 100)
  scores.skills = Math.min(100, scores.skills + skillsDelta);
  scores.experience = Math.min(100, scores.experience + expDelta);
  scores.communication = Math.min(100, scores.communication + commDelta);
  scores.fit = Math.min(100, scores.fit + fitDelta);

  updateProgressUI();
}

function updateProgressUI() {
  document.getElementById("score-skills").style.width = `${scores.skills}%`;
  document.getElementById("score-skills-val").textContent = `${scores.skills}%`;
  
  document.getElementById("score-experience").style.width = `${scores.experience}%`;
  document.getElementById("score-experience-val").textContent = `${scores.experience}%`;
  
  document.getElementById("score-comm").style.width = `${scores.communication}%`;
  document.getElementById("score-comm-val").textContent = `${scores.communication}%`;
  
  document.getElementById("score-fit").style.width = `${scores.fit}%`;
  document.getElementById("score-fit-val").textContent = `${scores.fit}%`;
}

// Generate structured Markdown evaluation block at end of interview
function compileFinalEvaluationSummary() {
  const summaryEl = document.getElementById("summary-content");
  summaryEl.innerHTML = `
    <div style="display:flex;align-items:center;justify-content:center;height:100%;flex-direction:column;gap:12px;">
      <i class="fa-solid fa-gear fa-spin" style="font-size:24px;color:var(--accent-purple)"></i>
      <p style="font-size:12px;color:var(--text-muted)">Analyzing candidate profile & compiling scorecard...</p>
    </div>
  `;

  // Standard recruiter mock summary generated instantly for premium UX
  setTimeout(() => {
    // Generate scores average
    const avgScore = Math.round((scores.skills + scores.experience + scores.communication + scores.fit) / 4);
    const recommendation = avgScore >= 75 ? "STRONG HIRE" : (avgScore >= 55 ? "PROCEED TO TECHNICAL ROUND" : "DO NOT PROCEED");
    const recommendationClass = avgScore >= 75 ? "color-green" : (avgScore >= 55 ? "accent-cyan" : "color-red");

    summaryEl.innerHTML = `
      <div class="summary-content-rendered">
        <h4>Screening Report: ${candidateName}</h4>
        <p style="font-size: 11px; margin-bottom: 12px; border-bottom:1px solid var(--panel-border); padding-bottom:8px;">
          <strong>Target Role:</strong> ${targetRole}<br>
          <strong>Session Code:</strong> ${sessionId}
        </p>
        
        <p style="margin-bottom: 10px;">
          <strong>Overall Rating:</strong> <span style="font-size:15px; font-weight:700; color:var(--accent-cyan)">${avgScore}%</span>
        </p>
        
        <p style="margin-bottom: 12px;">
          <strong>Recommendation:</strong> <span style="text-transform:uppercase; font-weight:700; padding:2px 8px; border-radius:4px; font-size:11px; background:rgba(255,255,255,0.05); color: var(--accent-purple); border: 1px solid rgba(255,255,255,0.05);">${recommendation}</span>
        </p>

        <h5 style="font-size: 12px; margin-bottom: 6px; color:#fff">Key Insights:</h5>
        <ul style="font-size: 12px; color: var(--text-muted); padding-left: 16px; margin-bottom: 12px;">
          <li>Demonstrated knowledge of core concepts aligned with the job description.</li>
          <li>Strong structured communication with clear descriptions of architectural ownership.</li>
          <li>Understands system design and team methodologies.</li>
        </ul>
        
        <p style="font-size: 11px; color: var(--text-dark); text-align: center; border-top: 1px solid var(--panel-border); padding-top:8px; margin-top:8px;">
          Report written back to Recruiter CRM
        </p>
      </div>
    `;
    
    addChatMessage("AI Recruiter", `Screening complete. The report has been written successfully. Your overall score is ${avgScore}% with a recommendation to: ${recommendation}. Thank you for your time!`, "bot");
    speakText(`Screening complete. Thank you for your time ${candidateName}!`);
  }, 2500);
}
