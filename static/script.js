
const startBtn = document.getElementById("start-btn");
const stopBtn = document.getElementById("stop-btn");
const cameraFeed = document.getElementById("camera-feed");
const cameraPlaceholder = document.getElementById("camera-placeholder");

let monitoring = false;

// Start camera
startBtn.addEventListener("click", async () => {
    try {
        const response = await fetch("/start", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok || data.success === false) {
            throw new Error(data.message || "Unable to start camera");
        }

        monitoring = true;

        cameraFeed.src = "/video_feed?t=" + Date.now();
        cameraFeed.style.display = "block";
        cameraPlaceholder.style.display = "none";

        startBtn.disabled = true;
        stopBtn.disabled = false;

        document.getElementById("system-status").textContent =
            "Camera is running";

        pollStatus();

    } catch (error) {
        alert("Could not start camera. Please check your camera connection.");
        console.error(error);
    }
});

// Stop camera
stopBtn.addEventListener("click", async () => {
    try {
        await fetch("/stop", {
            method: "POST"
        });

        monitoring = false;

        cameraFeed.src = "";
        cameraFeed.style.display = "none";
        cameraPlaceholder.style.display = "block";

        startBtn.disabled = false;
        stopBtn.disabled = true;

        document.getElementById("system-status").textContent =
            "Camera stopped";

        document.getElementById("human-card").innerHTML =
            'Human Detection: <strong>Waiting</strong>';

        resetResults();

    } catch (error) {
        console.error("Error stopping camera:", error);
    }
});

// Reset PPE results
function resetResults() {
    const items = ["helmet", "gloves", "safety_shoes", "vest"];

    items.forEach(item => {
        const element = document.getElementById(item);
        element.textContent = "Waiting";
        element.className = "status-badge waiting";
    });

    document.getElementById("overall-status").textContent = "WAITING";
    document.getElementById("overall-description").textContent =
        "Start the camera to begin inspection";

    document.getElementById("overall-box").className = "overall-status";
}

// Update individual PPE status
function updatePPEStatus(id, value) {
    const element = document.getElementById(id);

    if (!element) return;

    const status = String(value || "Unknown").toLowerCase();

    if (status === "detected") {
        element.textContent = "Detected";
        element.className = "status-badge detected";
    } else if (status === "missing") {
        element.textContent = "Missing";
        element.className = "status-badge missing";
    } else {
        element.textContent = "Unknown";
        element.className = "status-badge unknown";
    }
}

// Get monitoring results
async function pollStatus() {
    if (!monitoring) return;

    try {
        const response = await fetch("/status");

        if (!response.ok) {
            throw new Error("Status request failed");
        }

        const data = await response.json();

        // Human detection
        const humanCard = document.getElementById("human-card");

        humanCard.innerHTML = data.person_detected
            ? 'Human Detection: <strong>Person Detected</strong>'
            : 'Human Detection: <strong>Waiting</strong>';

        // PPE results
        if (data.ppe_results) {
            const results = data.ppe_results;

            updatePPEStatus("helmet", results.helmet);
            updatePPEStatus("gloves", results.gloves);
            updatePPEStatus("safety_shoes", results.safety_shoes);
            updatePPEStatus("vest", results.vest);

            const overall = String(
                results.overall_status || "WAITING"
            ).toUpperCase();

            const overallElement =
                document.getElementById("overall-status");

            const overallBox =
                document.getElementById("overall-box");

            overallElement.textContent = overall;

            overallBox.className = "overall-status";

            if (overall === "SAFE") {
                overallBox.classList.add("safe");
                document.getElementById("overall-description").textContent =
                    "All required safety equipment detected";
            } else if (overall === "UNSAFE") {
                overallBox.classList.add("unsafe");
                document.getElementById("overall-description").textContent =
                    "Some safety equipment is missing or not confirmed";
            }
        }

        if (data.analysis_message) {
            document.getElementById("system-status").textContent =
                data.analysis_message;
        }

    } catch (error) {
        console.error("Status error:", error);
    }

    if (monitoring) {
        setTimeout(pollStatus, 1000);
    }
}

// Initial button state
stopBtn.disabled = true;
resetResults();
