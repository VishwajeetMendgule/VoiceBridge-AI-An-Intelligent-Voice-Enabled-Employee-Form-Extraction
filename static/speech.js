
const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

const micBtn = document.getElementById("micBtn");
const transcriptBox = document.getElementById("transcript");
const statusText = document.getElementById("speechStatus");

let recognition;
let isListening = false;
let finalTranscript = "";

if (!SpeechRecognition) {

    micBtn.disabled = true;

    statusText.textContent =
        "Speech recognition is not supported. Use Google Chrome.";

} else {

    recognition = new SpeechRecognition();

    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {

        isListening = true;

        micBtn.classList.add("listening");

        micBtn.textContent = "⏹";

        statusText.textContent = "Listening... Speak now";

    };

    recognition.onresult = (event) => {

        let interimTranscript = "";

        for (
            let i = event.resultIndex;
            i < event.results.length;
            i++
        ) {

            const result = event.results[i];

            if (result.isFinal) {

                finalTranscript += result[0].transcript + " ";

            } else {

                interimTranscript += result[0].transcript;

            }
        }

        transcriptBox.value =
            finalTranscript + interimTranscript;

    };

    let speechErrorOccurred = false;

recognition.onerror = (event) => {
    speechErrorOccurred = true;
    statusText.textContent = "Speech error: " + event.error;
};

recognition.onend = () => {
    isListening = false;

    micBtn.classList.remove("listening");
    micBtn.textContent = "🎤";

    if (!speechErrorOccurred) {
        statusText.textContent =
            "Recording stopped. Review your transcript.";
    }

    speechErrorOccurred = false;
};
    micBtn.addEventListener("click", () => {

        if (!isListening) {

            recognition.lang =
                document.getElementById("language").value;

            finalTranscript = transcriptBox.value.trim();

            if (finalTranscript) {
                finalTranscript += " ";
            }

            try {
                recognition.start();
            } catch (error) {
                statusText.textContent =
                    "Unable to start microphone. Try again.";
            }

        } else {

            recognition.stop();

        }

    });

}


document.getElementById("extractBtn").addEventListener(
    "click",
    async () => {

        const transcript = transcriptBox.value.trim();

        if (!transcript) {
            alert("Please speak something first.");
            return;
        }

        const status = document.getElementById("extractStatus");

        status.textContent = "Analyzing your response with AI...";

        try {

            const response = await fetch("/extract", {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    transcript: transcript
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Extraction failed");
            }

            // Extract structured fields returned by Groq
            const fields = data.data;

            // Automatically populate the employee form
            Object.entries(fields).forEach(([key, value]) => {

                const field = document.getElementById(key);

                if (
                    field &&
                    value !== null &&
                    value !== undefined
                ) {
                    field.value = value;
                }

            });

            status.textContent =
                "AI extraction successful! Please review your answers.";

            console.log("Extracted Form Data:", fields);

        } catch (error) {

            status.textContent = "Something went wrong. Please try again." ;

            console.error("Extraction Error:", error);

        }

    }
);


document.getElementById("submitBtn").addEventListener("click", async () => {

    const status = document.getElementById("submitStatus");
    const submitBtn = document.getElementById("submitBtn");

    const formData = {
        name: document.getElementById("name").value.trim(),
        sapId: document.getElementById("sapId").value.trim(),
        bottel_neck: document.getElementById("bottel_neck").value,
        core_issue: document.getElementById("core_issue").value.trim(),
        occurrence: document.getElementById("occurrence").value,
        workaround: document.getElementById("workaround").value,
        bypass_method: document.getElementById("bypass_method").value.trim(),
        time_saved_hours: document.getElementById("time_saved_hours").value,
        game_changer_rating: document.getElementById("game_changer_rating").value
    };

    status.textContent = "Submitting your response...";
    submitBtn.disabled = true;

    try {
        const response = await fetch("/submit", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(formData)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Submission failed");
        }

        status.textContent = result.message;

        document.getElementById("employeeForm").reset();
        document.getElementById("transcript").value = "";
        document.getElementById("extractStatus").textContent = "";

    } catch (error) {
        status.textContent = "Something went wrong. Please try again." ;
    } finally {
        submitBtn.disabled = false;
    }

});


