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
// Candidate Room State Management
// ==========================================================================
let isInterviewActive = false;
let isListening = false;
let isSpeaking = false;
let isVisualizing = false;

// Speech Synthesis (TTS) State
let ttsVoices = [];
let selectedVoice = null;
let ttsRate = 1.0;
let ttsPitch = 1.0;

// Speech Recognition (STT) State
let recognition = null;

// Candidate Config
let candidateName = "";
let targetRole = "";
let sessionId = "";

// ==========================================================================
// Initialization
// ==========================================================================
document.addEventListener("DOMContentLoaded", () => {
  initTTS();
  initSTT();
  toggleVoiceDrawer(); // collapsed by default
});

// Toggle voice drawer collapse
function toggleVoiceDrawer() {
  const drawer = document.getElementById("voice-selector");
  if (drawer) {
    drawer.classList.toggle("collapsed");
  }
}

// ==========================================================================
// Text-To-Speech (TTS) Engine
// ==========================================================================
function initTTS() {
  if (!('speechSynthesis' in window)) {
    console.warn("Speech Synthesis (TTS) not supported.");
    return;
  }

  const loadVoices = () => {
    ttsVoices = window.speechSynthesis.getVoices();
    const voiceSelect = document.getElementById("tts-voice");
    voiceSelect.innerHTML = "";

    const filteredVoices = ttsVoices.filter(v => v.lang.startsWith("en-"));
    const displayList = filteredVoices.length > 0 ? filteredVoices : ttsVoices;

    displayList.forEach((voice, index) => {
      const option = document.createElement("option");
      option.value = index;
      option.textContent = `${voice.name} (${voice.lang})`;
      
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

function stopSpeaking() {
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
  isSpeaking = false;
  updateVisualizerState();
}

function speakText(text) {
  if (!('speechSynthesis' in window)) return;
  
  // Clean markdown patterns (e.g. asterisks) before speaking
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
    
    // Automatic turn-taking voice conversational loop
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
// Speech-To-Text (STT) Engine
// ==========================================================================
function initSTT() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    console.warn("Speech Recognition (STT) not supported.");
    document.getElementById("voice-status-text").textContent = "Voice input unsupported. Please use manual input.";
    return;
  }

  recognition = new SpeechRecognition();
  recognition.continuous = false;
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
    if (e.error !== "aborted") {
      document.getElementById("voice-status-text").textContent = `STT Error: ${e.error}. Click mic to try again.`;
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
// Wave Visualizer Animation
// ==========================================================================
function updateVisualizerState() {
  const wave = document.getElementById("visualizer-wave");
  if (!wave) return;
  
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
    let minHeight = 6;
    let maxHeight = isSpeaking ? 48 : 36;
    let randHeight = Math.floor(Math.random() * (maxHeight - minHeight + 1)) + minHeight;
    bar.style.height = `${randHeight}px`;
    bar.style.opacity = isSpeaking ? "0.9" : "0.7";
  });
  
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
// Candidate Screening Lifecycle & APIs
// ==========================================================================
async function startCandidateScreening() {
  const statusMsg = document.getElementById("setup-status-msg");
  statusMsg.style.display = "none";
  statusMsg.textContent = "";

  const firstName = document.getElementById("cand-first-name").value.trim();
  const lastName = document.getElementById("cand-last-name").value.trim();

  if (!firstName || !lastName) {
    statusMsg.textContent = "Please enter both your first and last name.";
    statusMsg.style.display = "block";
    return;
  }

  const submitBtn = document.getElementById("begin-assessment-btn");
  const originalBtnHtml = submitBtn.innerHTML;
  submitBtn.disabled = true;
  submitBtn.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i> Verifying...';

  try {
    const verifyRes = await fetch("/api/candidate/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        first_name: firstName,
        last_name: lastName
      })
    });

    if (!verifyRes.ok) {
      throw new Error("Verification service failed.");
    }

    const verifyData = await verifyRes.json();
    if (verifyData.status === "matched") {
      candidateName = verifyData.candidate_name;
      targetRole = verifyData.target_role;
      document.getElementById("cand-name").value = candidateName;
      document.getElementById("cand-role").value = targetRole;
    } else {
      statusMsg.textContent = verifyData.message || "We couldn't find an active screening profile for that name.";
      statusMsg.style.display = "block";
      submitBtn.disabled = false;
      submitBtn.innerHTML = originalBtnHtml;
      return;
    }
  } catch (err) {
    console.error("Error during candidate verification:", err);
    statusMsg.textContent = "An error occurred while verifying your profile. Please try again.";
    statusMsg.style.display = "block";
    submitBtn.disabled = false;
    submitBtn.innerHTML = originalBtnHtml;
    return;
  }

  // Generate a random unique candidate session reference
  const randNum = Math.floor(1000 + Math.random() * 9000);
  sessionId = `session-${randNum}`;

  // 1. Initialize session memory on the backend
  try {
    const initRes = await fetch("/api/session/init", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_id: sessionId,
        candidate_name: candidateName,
        target_role: targetRole
      })
    });
    if (!initRes.ok) throw new Error("Could not initialize backend session.");
  } catch (err) {
    console.error(err);
    statusMsg.textContent = "Failed to connect to dev server. Make sure it is running.";
    statusMsg.style.display = "block";
    submitBtn.disabled = false;
    submitBtn.innerHTML = originalBtnHtml;
    return;
  }

  // 2. Transition UI views
  isInterviewActive = true;
  document.getElementById("candidate-setup-box").style.display = "none";
  document.getElementById("candidate-console-box").style.display = "flex";
  
  document.getElementById("disp-candidate-profile").textContent = candidateName;
  document.getElementById("disp-candidate-role").textContent = targetRole;
  document.getElementById("disp-session-code").textContent = sessionId;
  
  document.getElementById("agent-pulse").className = "pulse-dot green";
  document.getElementById("agent-status").textContent = "Interview Active";

  // 3. Trigger Sub-Agent Routing via hidden welcome query
  // This sends an explicit start prompt to direct Vertex AI straight to the screening interviewer
  const initPrompt = `Start candidate screening interview for candidate ${candidateName} for the ${targetRole} position.`;
  addChatMessage("System", `Connecting to AI Recruiter Avery for session ${sessionId}...`, "bot");
  
  await sendQueryToBackend(initPrompt, true);
}

async function sendQueryToBackend(text, isInit = false) {
  stopSpeaking();
  
  // Show a loading indicator
  const container = document.getElementById("chat-messages-log");
  const loadingDiv = document.createElement("div");
  loadingDiv.className = "message message-bot typing-indicator-bubble";
  loadingDiv.id = "bot-typing-indicator";
  loadingDiv.innerHTML = `
    <div class="avatar"><i class="fa-solid fa-microphone"></i></div>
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
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        session_id: sessionId
      })
    });

    if (!response.ok) throw new Error(`HTTP Error: ${response.status}`);

    const data = await response.json();
    
    // Remove loading indicator
    const typingIndicator = document.getElementById("bot-typing-indicator");
    if (typingIndicator) typingIndicator.remove();

    // If it was the initialization, clear the system message first
    if (isInit) {
      container.innerHTML = "";
    }

    const botResponse = data.response;
    addChatMessage("AI Recruiter", botResponse, "bot");
    speakText(botResponse);

  } catch (error) {
    console.error("Failed to fetch bot response:", error);
    const typingIndicator = document.getElementById("bot-typing-indicator");
    if (typingIndicator) typingIndicator.remove();
    
    const errorText = "My apologies. I encountered an error communicating with the AI service. Could you please repeat your response?";
    addChatMessage("AI Recruiter", errorText, "bot");
    speakText(errorText);
  }
}

function addChatMessage(sender, text, type) {
  const container = document.getElementById("chat-messages-log");
  const messageDiv = document.createElement("div");
  messageDiv.className = `message message-${type}`;

  const iconClass = type === "bot" ? "fa-microphone" : "fa-user";
  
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

function sendManualMessage() {
  const inputEl = document.getElementById("manual-text-input");
  const text = inputEl.value.trim();
  if (text === "") return;

  inputEl.value = "";
  addChatMessage("Candidate", text, "user");
  sendQueryToBackend(text);
}
