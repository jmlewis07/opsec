const video = document.getElementById('camera');
navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => video.srcObject = stream)
    .catch(err => console.error("Camera error:", err));

document.addEventListener('DOMContentLoaded', () => {
    const captureBtn = document.getElementById('capture_btn');
    const canvas = document.getElementById('snapshot');
    const selfiePreview = document.getElementById('selfiePreview');
    captureBtn.addEventListener('click', () => {
        const context = canvas.getContext('2d');
        // Resize to max 400px width (keep aspect ratio)
        const maxWidth = 400;
        const scale = maxWidth / video.videoWidth;
        canvas.width = maxWidth;
        canvas.height = video.videoHeight * scale;
        context.drawImage(video, 0, 0, canvas.width, canvas.height);
        // Use JPEG for high compression (not PNG)
        const dataUrl = canvas.toDataURL('image/jpeg', 0.85); // 85% quality
        document.getElementById('selfie_data').value = dataUrl;
        selfiePreview.src = dataUrl;
        selfiePreview.style.display = 'block';
    });
});
