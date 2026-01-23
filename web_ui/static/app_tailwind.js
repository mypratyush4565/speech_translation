// WebSocket connection for Emotion-Aware Speech Pipeline (Tailwind version)

const socket = io();

// Emotion configuration matching speech_pipeline
const emotions = ["neutral", "joy", "sadness", "anger", "fear", "love", "surprise"];
const emotionColors = {
    neutral: "#6b7280",
    joy: "#eab308",
    sadness: "#3b82f6",
    anger: "#dc2626",
    fear: "#7c3aed",
    love: "#ec4899",
    surprise: "#059669"
};

const emotionIcons = {
    neutral: "😐",
    joy: "😊",
    sadness: "😢",
    anger: "😠",
    fear: "😨",
    love: "❤️",
    surprise: "😲"
};

// State
let isRunning = false;

// UI Elements
const startBtn = document.getElementById("startBtn");
const micIcon = document.getElementById("micIcon");
const statusText = document.getElementById("statusText");
const radioIcon = document.getElementById("radioIcon");
const instructionText = document.getElementById("instructionText");
const errorMsg = document.getElementById("errorMsg");
const transcriptionFeed = document.getElementById("transcriptionFeed");
const connectionStatus = document.getElementById("connectionStatus");

// Sidebar elements
const emotionCircle = document.getElementById("emotionCircle");
const emotionLabel = document.getElementById("emotionLabel");
const wpmVal = document.getElementById("wpmVal");
const wpmBar = document.getElementById("wpmBar");
const pauseVal = document.getElementById("pauseVal");
const pauseBar = document.getElementById("pauseBar");
const confVal = document.getElementById("confVal");
const confBar = document.getElementById("confBar");
const latency = document.getElementById("latency");
const chunksCount = document.getElementById("chunksCount");
const timeline = document.getElementById("timeline");

// Initialize
function init() {
    lucide.createIcons();
    startBtn.onclick = togglePipeline;
}

// Socket Events
socket.on("connected", (data) => {
    console.log("✅ Connected to server", data);
    connectionStatus.textContent = "✓ Connected";
    connectionStatus.className = "text-xs text-green-600";
});

socket.on("pipeline_started", (data) => {
    console.log("✅ Pipeline started", data);
    isRunning = true;
    updateUI();
    hideError();

    // Clear feed
    transcriptionFeed.innerHTML = '<p class="text-gray-400 text-center py-4">Listening for speech...</p>';
});

socket.on("processing_status", (data) => {
    console.log("📊 Processing status:", data);
    if (data.status === "transcribing") {
        statusText.textContent = "Transcribing...";
    } else if (data.status === "detecting_emotion") {
        statusText.textContent = "Detecting emotion...";
    }
});

socket.on("transcription_result", (data) => {
    console.log("📝 Transcription result received:", data);
    addTranscriptionItem(data);
    updateEmotionDisplay(data.emotion);
    updateStyleMetrics(data.style);
    updateLatency(data.latency);
    addTimelineBar(data.emotion);

    statusText.textContent = "Recording Active";
});

socket.on("session_stats", (stats) => {
    console.log("📊 Session stats:", stats);
    chunksCount.textContent = stats.chunks_processed;
    updateEmotionDistribution(stats.emotions_detected);
});

socket.on("pipeline_stopped", (data) => {
    console.log("⏹️ Pipeline stopped", data);
    isRunning = false;
    updateUI();
});

socket.on("error", (data) => {
    console.error("❌ Error:", data);
    showError(data.message);
    isRunning = false;
    updateUI();
});

// Functions
function togglePipeline() {
    if (isRunning) {
        socket.emit("stop_pipeline");
    } else {
        socket.emit("start_pipeline", {});
    }
}

function updateUI() {
    console.log("Updating UI. isRunning:", isRunning);

    if (isRunning) {
        // Red stop button
        statusText.textContent = "Recording Active";
        instructionText.innerHTML = "🎙️ Listening for speech - <strong>Click to STOP</strong>";
        startBtn.className = "bg-red-500 hover:bg-red-600 text-white rounded-full p-8 shadow-xl transition transform hover:scale-105";
        startBtn.title = "Click to stop recording";
        micIcon.setAttribute("data-lucide", "square");  // Stop icon
        radioIcon.className = "w-5 h-5 text-red-500 animate-pulse";
        radioIcon.setAttribute("data-lucide", "radio");
    } else {
        // Blue start button
        statusText.textContent = "Ready to Start";
        instructionText.innerHTML = "👆 Click the microphone to <strong>START</strong> listening";
        startBtn.className = "bg-blue-500 hover:bg-blue-600 text-white rounded-full p-8 shadow-xl transition transform hover:scale-105";
        startBtn.title = "Click to start recording";
        micIcon.setAttribute("data-lucide", "mic");  // Mic icon
        radioIcon.className = "w-5 h-5 text-gray-400";
        radioIcon.setAttribute("data-lucide", "radio");
    }

    lucide.createIcons();
}

function addTranscriptionItem(data) {
    console.log("=== Adding transcription item ===");
    console.log("Data received:", data);
    console.log("transcriptionFeed element:", transcriptionFeed);

    if (!transcriptionFeed) {
        console.error("❌ transcriptionFeed element not found!");
        return;
    }

    // Remove placeholder
    const placeholder = transcriptionFeed.querySelector(".text-gray-400");
    if (placeholder) {
        console.log("Removing placeholder");
        transcriptionFeed.innerHTML = "";
    }

    // Create simple item first to test
    const item = document.createElement("div");
    item.className = "bg-blue-50 border-2 border-blue-500 rounded-lg p-4 mb-3";

    // Build HTML
    const emotionColor = emotionColors[data.emotion.label] || emotionColors.neutral;
    const emotionIcon = emotionIcons[data.emotion.label] || "😐";

    const styleMarkersHtml = (data.style.markers && data.style.markers.length > 0)
        ? data.style.markers.map(m =>
            `<span class="text-xs px-2 py-1 bg-gray-200 rounded-full text-gray-700 ml-1">${m}</span>`
        ).join("")
        : "";

    item.innerHTML = `
        <div class="mb-2">
            <span class="text-2xl mr-2">${emotionIcon}</span>
            <span class="text-xs font-bold text-gray-600">Chunk #${data.chunk_id}</span>
            <span class="text-xs px-2 py-1 rounded-full ml-2" style="background: ${emotionColor}40; color: ${emotionColor};">
                ${data.emotion.label}
            </span>
            ${styleMarkersHtml}
        </div>
        <p class="text-gray-900 text-base font-medium mb-2">${data.text}</p>
        <div class="flex gap-3 text-xs text-gray-600">
            <span>🌍 ${data.language.toUpperCase()}</span>
            <span>⚡ ${data.latency.toFixed(2)}s</span>
            <span>💬 ${Math.round(data.style.speaking_rate)} WPM</span>
            <span>🎯 ${Math.round(data.emotion.intensity * 100)}%</span>
        </div>
    `;

    console.log("Inserting item into feed");
    transcriptionFeed.insertBefore(item, transcriptionFeed.firstChild);

    // Limit to 10 items
    while (transcriptionFeed.children.length > 10) {
        transcriptionFeed.removeChild(transcriptionFeed.lastChild);
    }

    console.log("✅ Transcription item added! Feed now has", transcriptionFeed.children.length, "items");

    // Flash the feed to show something happened
    transcriptionFeed.style.border = "3px solid #10b981";
    setTimeout(() => {
        transcriptionFeed.style.border = "";
    }, 500);
}

function updateEmotionDisplay(emotion) {
    const label = emotion.label || "neutral";
    const intensity = emotion.intensity || 0;
    const confidence = emotion.confidence || 0;

    emotionCircle.style.background = emotionColors[label];
    emotionCircle.textContent = `${Math.round(intensity * 100)}%`;
    emotionLabel.textContent = label;
}

function updateStyleMetrics(style) {
    const rate = style.speaking_rate || 0;
    const pauses = style.num_pauses || 0;

    wpmVal.textContent = rate > 0 ? `${rate.toFixed(0)}` : "--";
    wpmBar.style.width = `${Math.min((rate / 200) * 100, 100)}%`;

    pauseVal.textContent = pauses > 0 ? pauses : "--";
    pauseBar.style.width = `${Math.min(pauses * 20, 100)}%`;
}

function updateLatency(lat) {
    latency.textContent = `${lat.toFixed(2)}s`;

    // Color based on latency
    if (lat < 2.5) {
        latency.className = "font-bold text-green-600";
    } else {
        latency.className = "font-bold text-yellow-600";
    }
}

function addTimelineBar(emotion) {
    const label = emotion.label || "neutral";
    const intensity = emotion.intensity || 0;

    const bar = document.createElement("div");
    bar.className = "flex-1 rounded-t transition-all";
    bar.style.height = `${intensity * 100}%`;
    bar.style.background = emotionColors[label];
    bar.style.minWidth = "4px";
    bar.title = `${label} (${Math.round(intensity * 100)}%)`;

    timeline.appendChild(bar);

    if (timeline.children.length > 40) {
        timeline.removeChild(timeline.firstChild);
    }
}

function updateEmotionDistribution(emotionsDetected) {
    const total = Object.values(emotionsDetected).reduce((a, b) => a + b, 0);

    if (total === 0) return;

    emotions.forEach(emotion => {
        const count = emotionsDetected[emotion] || 0;
        const percentage = (count / total) * 100;

        const bar = document.querySelector(`[data-emotion="${emotion}"]`);
        const countEl = document.querySelector(`[data-count="${emotion}"]`);

        if (bar) bar.style.width = `${percentage}%`;
        if (countEl) countEl.textContent = count;
    });
}

function showError(message) {
    errorMsg.textContent = message;
    errorMsg.classList.remove("hidden");
}

function hideError() {
    errorMsg.classList.add("hidden");
}

// Initialize on load
init();
