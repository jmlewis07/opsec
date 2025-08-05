<script>
let video = document.getElementById('webcam');
let canvas = document.getElementById('canvas');
let preview = document.getElementById('selfiePreview');
let selfieInput = document.getElementById('selfieInput');

// Start webcam
navigator.mediaDevices.getUserMedia({ video: true }).then(stream => {
    video.srcObject = stream;
});

function captureSelfie() {
    // Draw video frame to canvas
    let ctx = canvas.getContext('2d');
    // Resize to desired output, e.g., 320x240
    canvas.width = 320;
    canvas.height = 240;
    ctx.drawImage(video, 0, 0, 320, 240);

    // Compress as JPEG with quality 0.6 (range: 0–1)
    canvas.toBlob(blob => {
        // Preview
        let url = URL.createObjectURL(blob);
        preview.src = url;

        // Convert blob to base64 (for hidden input or AJAX)
        let reader = new FileReader();
        reader.onloadend = function() {
            selfieInput.value = reader.result; // base64 string
        }
        reader.readAsDataURL(blob);

        // OPTIONAL: Stop webcam after capture
        video.srcObject.getTracks().forEach(track => track.stop());
    }, 'image/jpeg', 0.6); // 0.6 = 60% quality
}
</script>
