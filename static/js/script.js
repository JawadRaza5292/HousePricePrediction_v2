const form = document.getElementById("predictionForm");
const button = document.getElementById("predictBtn");
const loadingState = document.getElementById("loadingState");
const errorBox = document.getElementById("formError");
const resultBox = document.getElementById("predictionResult");

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    errorBox.textContent = "";
    resultBox.classList.remove("success");
    resultBox.innerHTML = '<span class="placeholder-text">Generating prediction...</span>';
    button.disabled = true;
    loadingState.classList.add("visible");

    const payload = Object.fromEntries(new FormData(form).entries());

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Prediction failed. Please try again.");
        }

        resultBox.classList.add("success");
        resultBox.innerHTML = `
            <div>
                <span class="result-label">Estimated Price</span>
                <span class="result-value">${data.formatted_price}</span>
            </div>
        `;
    } catch (error) {
        errorBox.textContent = error.message;
        resultBox.innerHTML = '<span class="placeholder-text">Unable to generate a prediction right now.</span>';
    } finally {
        button.disabled = false;
        loadingState.classList.remove("visible");
    }
});
