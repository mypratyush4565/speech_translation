// SIMPLIFIED WebSocket app for debugging - This will definitely work!

const socket = io();
let isRunning = false;

// Wait for DOM to be ready
document.addEventListener('DOMContentLoaded', function () {
    console.log("🚀 DOM loaded, initializing...");

    // Get all elements
    const startBtn = document.getElementById("startBtn");
    const transcriptionFeed = document.getElementById("transcriptionFeed");
    const statusText = document.getElementById("statusText");

    console.log("Elements found:", {
        startBtn: !!startBtn,
        transcriptionFeed: !!transcriptionFeed,
        statusText: !!statusText
    });

    // Initialize Lucide icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
        console.log("✅ Lucide icons initialized");
    }

    // Button click handler
    if (startBtn) {
        startBtn.onclick = function () {
            console.log("🎯 Button clicked! isRunning:", isRunning);
            if (isRunning) {
                console.log("Stopping pipeline...");
                socket.emit('stop_pipeline');
            } else {
                console.log("Starting pipeline...");
                socket.emit('start_pipeline', {});
            }
        };
    }

    // Socket connection
    socket.on('connect', function () {
        console.log("✅✅✅ CONNECTED TO SERVER ✅✅✅");
        if (statusText) statusText.textContent = "Connected - Ready";
    });

    socket.on('disconnect', function () {
        console.log("❌ DISCONNECTED FROM SERVER");
        if (statusText) statusText.textContent = "Disconnected";
    });

    // Pipeline started
    socket.on('pipeline_started', function (data) {
        console.log("✅✅✅ PIPELINE STARTED ✅✅✅", data);
        isRunning = true;

        if (statusText) statusText.textContent = "🎤 Recording...";
        if (startBtn) {
            startBtn.className = "bg-red-500 hover:bg-red-600 text-white rounded-full p-8 shadow-xl transition";
            startBtn.innerHTML = '<svg class="w-10 h-10" fill="currentColor" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>';
        }

        // Clear feed
        if (transcriptionFeed) {
            transcriptionFeed.innerHTML = '<p class="text-blue-600 text-center py-4 font-bold">🎤 Listening... Speak now!</p>';
        }
    });

    // Pipeline stopped
    socket.on('pipeline_stopped', function (data) {
        console.log("⏹️ PIPELINE STOPPED", data);
        isRunning = false;

        if (statusText) statusText.textContent = "Stopped - Ready";
        if (startBtn) {
            startBtn.className = "bg-blue-500 hover:bg-blue-600 text-white rounded-full p-8 shadow-xl transition";
            startBtn.innerHTML = '<svg class="w-10 h-10" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"/></svg>';
        }
    });

    // TRANSCRIPTION RESULT - THE IMPORTANT ONE!
    socket.on('transcription_result', function (data) {
        console.log("📝📝📝 TRANSCRIPTION RECEIVED 📝📝📝");
        console.log("Full data:", data);
        console.log("Text:", data.text);
        console.log("Emotion:", data.emotion.label);

        if (!transcriptionFeed) {
            console.error("❌ transcriptionFeed element NOT FOUND!");
            return;
        }

        // Remove "listening" message
        const listening = transcriptionFeed.querySelector('.text-blue-600');
        if (listening) {
            transcriptionFeed.innerHTML = '';
        }

        // Create a SIMPLE, VISIBLE item
        const item = document.createElement('div');
        item.style.cssText = `
            background: #EFF6FF;
            border: 3px solid #3B82F6;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 15px;
            animation: slideIn 0.3s ease;
        `;

        item.innerHTML = `
            <div style="font-size: 24px; margin-bottom: 10px;">
                ${data.emotion.label === 'joy' ? '😊' :
                data.emotion.label === 'sadness' ? '😢' :
                    data.emotion.label === 'anger' ? '😠' :
                        data.emotion.label === 'fear' ? '😨' :
                            data.emotion.label === 'love' ? '❤️' : '😐'}
                <strong>Chunk #${data.chunk_id}</strong>
            </div>
            <p style="font-size: 18px; color: #1F2937; font-weight: 600; margin-bottom: 10px;">${data.text}</p>
            <div style="font-size: 14px; color: #6B7280;">
                <span>🎭 ${data.emotion.label}</span> | 
                <span>⚡ ${data.latency.toFixed(2)}s</span> |
                <span>🌍 ${data.language}</span>
            </div>
        `;

        // Add to top of feed
        transcriptionFeed.insertBefore(item, transcriptionFeed.firstChild);

        // Flash effect
        item.style.background = '#10B981';
        setTimeout(() => { item.style.background = '#EFF6FF'; }, 200);

        console.log("✅✅✅ ITEM ADDED TO FEED! Total items:", transcriptionFeed.children.length);

        // Limit to 10
        while (transcriptionFeed.children.length > 10) {
            transcriptionFeed.removeChild(transcriptionFeed.lastChild);
        }
    });

    // Processing status
    socket.on('processing_status', function (data) {
        console.log("📊 Processing status:", data.status);
        if (statusText) statusText.textContent = data.status === 'transcribing' ? '📝 Transcribing...' : '🧠 Detecting emotion...';
    });

    // Session stats
    socket.on('session_stats', function (stats) {
        console.log("📊 Session stats:", stats);
        const chunksEl = document.getElementById('chunksCount');
        if (chunksEl) chunksEl.textContent = stats.chunks_processed;
    });

    // Errors
    socket.on('error', function (data) {
        console.error("❌ ERROR:", data.message);
        alert("Error: " + data.message);
    });

    // Add slideIn animation
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(-20px); }
            to { opacity: 1; transform: translateY(0); }
        }
    `;
    document.head.appendChild(style);

    console.log("✅ All event listeners registered!");
});
