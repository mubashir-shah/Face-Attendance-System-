/**
 * Face Attendance System - Camera & Webcam JavaScript
 * Handles webcam capture for registration and live camera feed.
 */

/* ---- Webcam Capture for Registration ---- */
let webcamStream = null;

function startWebcam() {
    const video = document.getElementById('webcamVideo');
    const preview = document.getElementById('webcamPreview');
    const startBtn = document.getElementById('startWebcamBtn');
    const captureBtn = document.getElementById('captureBtn');

    if (!video) return;

    navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } })
        .then(stream => {
            webcamStream = stream;
            video.srcObject = stream;
            video.play();

            if (preview) preview.style.display = 'block';
            if (startBtn) startBtn.style.display = 'none';
            if (captureBtn) captureBtn.style.display = 'inline-block';
        })
        .catch(err => {
            console.error('Webcam error:', err);
            showToast('Could not access webcam. Please check permissions.', 'error');
        });
}

function capturePhoto() {
    const video = document.getElementById('webcamVideo');
    const canvas = document.getElementById('webcamCanvas');
    const capturedImg = document.getElementById('capturedImage');
    const dataInput = document.getElementById('faceImageData');
    const retakeBtn = document.getElementById('retakeBtn');
    const captureBtn = document.getElementById('captureBtn');

    if (!video || !canvas) return;

    const ctx = canvas.getContext('2d');
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    ctx.drawImage(video, 0, 0);

    const dataURL = canvas.toDataURL('image/jpeg', 0.9);

    if (capturedImg) {
        capturedImg.src = dataURL;
        capturedImg.style.display = 'block';
    }
    if (dataInput) dataInput.value = dataURL;
    if (retakeBtn) retakeBtn.style.display = 'inline-block';
    if (captureBtn) captureBtn.textContent = 'Recapture';

    showToast('Photo captured successfully!', 'success');
}

function retakePhoto() {
    const capturedImg = document.getElementById('capturedImage');
    const dataInput = document.getElementById('faceImageData');
    const retakeBtn = document.getElementById('retakeBtn');

    if (capturedImg) {
        capturedImg.style.display = 'none';
        capturedImg.src = '';
    }
    if (dataInput) dataInput.value = '';
    if (retakeBtn) retakeBtn.style.display = 'none';
}

function stopWebcam() {
    if (webcamStream) {
        webcamStream.getTracks().forEach(track => track.stop());
        webcamStream = null;
    }
    const preview = document.getElementById('webcamPreview');
    const startBtn = document.getElementById('startWebcamBtn');
    const captureBtn = document.getElementById('captureBtn');

    if (preview) preview.style.display = 'none';
    if (startBtn) startBtn.style.display = 'inline-block';
    if (captureBtn) captureBtn.style.display = 'none';
}

/* ---- Live Camera Feed for Attendance ---- */
let cameraActive = false;
let summaryInterval = null;

function startCamera() {
    const feed = document.getElementById('cameraFeed');
    const placeholder = document.getElementById('cameraPlaceholder');
    const statusEl = document.getElementById('cameraStatusBar');

    // Start camera on server
    fetch('/attendance/camera/start', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            cameraActive = true;

            if (feed) {
                feed.src = '/attendance/video-feed';
                feed.style.display = 'block';
            }
            if (placeholder) placeholder.style.display = 'none';
            if (statusEl) {
                statusEl.classList.add('active');
                statusEl.querySelector('span').textContent = 'LIVE';
            }

            // Start polling for updates
            summaryInterval = setInterval(updateAttendanceSummary, 5000);

            showToast('Camera started. Face recognition is active.', 'success');
        })
        .catch(err => {
            showToast('Failed to start camera.', 'error');
        });
}

function stopCamera() {
    const feed = document.getElementById('cameraFeed');
    const placeholder = document.getElementById('cameraPlaceholder');
    const statusEl = document.getElementById('cameraStatusBar');

    fetch('/attendance/camera/stop', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            cameraActive = false;

            if (feed) {
                feed.src = '';
                feed.style.display = 'none';
            }
            if (placeholder) placeholder.style.display = 'flex';
            if (statusEl) {
                statusEl.classList.remove('active');
                statusEl.querySelector('span').textContent = 'OFFLINE';
            }

            if (summaryInterval) {
                clearInterval(summaryInterval);
                summaryInterval = null;
            }

            showToast('Camera stopped.', 'info');
        })
        .catch(err => {
            showToast('Failed to stop camera.', 'error');
        });
}

function updateAttendanceSummary() {
    fetch('/attendance/today-summary')
        .then(res => res.json())
        .then(data => {
            const el = (id) => document.getElementById(id);
            if (el('livePresentCount')) el('livePresentCount').textContent = data.present;
            if (el('liveAbsentCount')) el('liveAbsentCount').textContent = data.absent;
            if (el('liveUnknownCount')) el('liveUnknownCount').textContent = data.unknown;
            if (el('liveRateValue')) el('liveRateValue').textContent = data.rate + '%';

            // Update recent list
            const list = el('recentRecognitions');
            if (list && data.recent) {
                list.innerHTML = data.recent.map(r => `
                    <li class="list-group-item d-flex justify-content-between align-items-center" style="background:var(--bg-card);color:var(--text-primary);border-color:var(--border-color)">
                        <div>
                            <strong>${r.name}</strong>
                            <small class="text-muted ms-2">${r.code}</small>
                        </div>
                        <div>
                            <small class="text-muted">${r.time_in}</small>
                            <span class="badge badge-status badge-present ms-2">${r.confidence}</span>
                        </div>
                    </li>
                `).join('');
            }
        })
        .catch(() => { });
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    stopWebcam();
    if (cameraActive) {
        navigator.sendBeacon('/attendance/camera/stop');
    }
});
