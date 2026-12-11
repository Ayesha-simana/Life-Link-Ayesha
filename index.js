// index.js

function login() {

    const name =
        document.getElementById("name").value.trim();

    if (name === "") {

        alert("Please enter your name.");

        return;
    }

    // Save username
    localStorage.setItem("username", name);

    // Open dashboard
    window.location.href = "dashboard.html";
}


function register() {

    alert("Please use the registration page.");

    window.location.href = "register.html";
}


function goBack() {

    window.location.href = "dashboard.html";

}
function startVoiceCommand() {

const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

if (!SpeechRecognition) {
    alert("Voice recognition is not supported. Please use Chrome.");
    return;
}

const recognition = new SpeechRecognition();

recognition.lang = "en-US";
recognition.continuous = false;
recognition.interimResults = false;

document.getElementById("voiceStatus").innerText =
    "🎤 Listening... Speak now";

recognition.start();

recognition.onresult = function(event) {

    const command =
        event.results[0][0].transcript.toLowerCase();

    console.log("Voice command:", command);

    document.getElementById("voiceStatus").innerText =
        "You said: " + command;

    // SOS COMMAND
    if (
        command.includes("sos") ||
        command.includes("emergency") ||
        command.includes("help me")
    ) {
        triggerSOS();
    }

    // LOCATION COMMAND
    else if (
        command.includes("send my location") ||
        command.includes("share my location")
    ) {
        sendLocation();
    }

    // CALL COMMAND
    else if (
        command.includes("call emergency contact") ||
        command.includes("call my contact")
    ) {
        callEmergencyContact();
    }

    // CANCEL COMMAND
    else if (
        command.includes("cancel sos") ||
        command.includes("cancel emergency")
    ) {
        cancelSOS();
    }

    else {
        document.getElementById("voiceStatus").innerText =
            "Command not recognized";
    }
};

recognition.onerror = function(event) {
    console.log("Voice error:", event.error);

    document.getElementById("voiceStatus").innerText =
        "❌ Could not hear you. Try again.";
};

}