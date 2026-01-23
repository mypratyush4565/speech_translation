// WebSocket connection and UI logic for Emotion-Aware Speech Pipeline

const socket = io();

// Emotion icons mapping
const EMOTION_ICONS = {
    joy: '😊',
    sadness: '😢',
    anger: '😠',
    fear: '😨',
    love: '❤️',
    surprise: '😲',
    neutral: '😐'
};

// UI Elements
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const statusBadge = document.getElementById('statusBadge');
const statusText = statusBadge.querySelector('.status-text');
const pulseIndicator = document.getElementById('pulseIndicator');
const transcriptionContainer = document.getElementById('transcriptionContainer');
const emotionDisplay = document.getElementById('emotionDisplay');
const confidenceFill = document.getElementById('confidenceFill');
const confidenceText = document.getElementById('confidenceText');
const speakingRate = document.getElementById('speakingRate');
const pauseCount = document.getElementById('pauseCount');
const styleTags = document.getElementById('styleTags');
const chunksProcessed = document.getElementById('chunksProcessed');
const avgLatency = document.getElementById('avgLatency');

// Event Listeners
startBtn.addEventListener('click', startPipeline);
stopBtn.addEventListener('click', stopPipeline);

// Socket Event Handlers
socket.on('connected', (data) => {
    console.log('Connected to server');
});

socket.on('pipeline_started', (data) => {
    updateStatus('Recording', true);
    startBtn.disabled = true;
    stopBtn.disabled = false;
    pulseIndicator.classList.add('active');

    // Clear previous transcriptions
    transcriptionContainer.innerHTML = '';
});

socket.on('processing_status', (data) => {
    if (data.status === 'transcribing') {
        updateStatus('Transcribing...', true);
    } else if (data.status === 'detecting_emotion') {
        updateStatus('Detecting emotion...', true);
    } else if (data.status === 'no_speech') {
        console.log('No speech detected in chunk', data.chunk);
    }
});

socket.on('transcription_result', (data) => {
    addTranscription(data);
    updateCurrentEmotion(data.emotion);
    updateStyleMetrics(data.style);
    updateLatencyIndicator(data.latency);
});

socket.on('session_stats', (stats) => {
    updateSessionStats(stats);
    updateEmotionDistribution(stats.emotions_detected);
});

socket.on('pipeline_stopped', (data) => {
    updateStatus('Stopped', false);
    startBtn.disabled = false;
    stopBtn.disabled = true;
    pulseIndicator.classList.remove('active');
});

socket.on('error', (data) => {
    console.error('Error:', data.message);
    alert('Error: ' + data.message);
    updateStatus('Error', false);
    startBtn.disabled = false;
    stopBtn.disabled = true;
});

// Functions
function startPipeline() {
    socket.emit('start_pipeline', {});
}

function stopPipeline() {
    socket.emit('stop_pipeline');
}

function updateStatus(text, isActive) {
    statusText.textContent = text;
    if (isActive) {
        statusBadge.classList.add('active');
    } else {
        statusBadge.classList.remove('active');
    }
}

function addTranscription(data) {
    // Remove empty state if it exists
    const emptyState = transcriptionContainer.querySelector('.empty-state');
    if (emptyState) {
        emptyState.remove();
    }

    const item = document.createElement('div');
    item.className = 'transcription-item';

    const emotionClass = data.emotion.label || 'neutral';
    const emotionIcon = EMOTION_ICONS[emotionClass] || '😐';

    item.innerHTML = `
        <div class="transcription-header">
            <span style="font-weight: 600; color: var(--gray-600);">#${data.chunk_id}</span>
            <div class="transcription-badges">
                <span class="badge badge-emotion ${emotionClass}">${emotionIcon} ${data.emotion.label}</span>
                ${data.style.markers.map(marker =>
        `<span class="badge">${marker}</span>`
    ).join('')}
            </div>
        </div>
        <div class="transcription-text">${data.text}</div>
        <div class="transcription-meta">
            <span>🌍 ${data.language.toUpperCase()}</span>
            <span>⚡ ${data.latency.toFixed(2)}s</span>
            <span>🎯 ${(data.emotion.intensity * 100).toFixed(0)}% intensity</span>
            <span>💬 ${data.style.speaking_rate.toFixed(0)} WPM</span>
        </div>
    `;

    // Add to the beginning
    transcriptionContainer.insertBefore(item, transcriptionContainer.firstChild);

    // Limit to 20 items
    while (transcriptionContainer.children.length > 20) {
        transcriptionContainer.removeChild(transcriptionContainer.lastChild);
    }
}

function updateCurrentEmotion(emotion) {
    const emotionIcon = emotionDisplay.querySelector('.emotion-icon');
    const emotionLabel = emotionDisplay.querySelector('.emotion-label');

    const emotionClass = emotion.label || 'neutral';
    emotionIcon.textContent = EMOTION_ICONS[emotionClass] || '😐';
    emotionLabel.textContent = emotion.label || 'Neutral';

    const confidence = (emotion.confidence * 100).toFixed(0);
    confidenceFill.style.width = confidence + '%';
    confidenceText.textContent = confidence + '%';
}

function updateStyleMetrics(style) {
    const rate = style.speaking_rate.toFixed(0);
    const rateLabel = style.speaking_rate_label;

    speakingRate.textContent = `${rate} WPM`;
    pauseCount.textContent = style.num_pauses;

    // Update style tags
    styleTags.innerHTML = '';
    style.markers.forEach(marker => {
        const tag = document.createElement('span');
        tag.className = 'style-tag';
        tag.textContent = marker;
        styleTags.appendChild(tag);
    });
}

function updateLatencyIndicator(latency) {
    // Visual feedback for latency
    if (latency < 2.5) {
        avgLatency.style.color = 'var(--success)';
    } else {
        avgLatency.style.color = 'var(--warning)';
    }
}

function updateSessionStats(stats) {
    chunksProcessed.textContent = stats.chunks_processed;
    avgLatency.textContent = stats.avg_latency.toFixed(2) + 's';
}

function updateEmotionDistribution(emotionsDetected) {
    // Calculate total for percentage
    const total = Object.values(emotionsDetected).reduce((a, b) => a + b, 0);

    if (total === 0) return;

    // Update each emotion bar
    ['joy', 'sadness', 'anger', 'fear', 'love', 'surprise'].forEach(emotion => {
        const count = emotionsDetected[emotion] || 0;
        const percentage = (count / total) * 100;

        const bar = document.querySelector(`[data-emotion="${emotion}"]`);
        const countElement = document.querySelector(`[data-emotion-count="${emotion}"]`);

        if (bar) {
            bar.style.width = percentage + '%';
        }

        if (countElement) {
            countElement.textContent = count;
        }
    });
}
