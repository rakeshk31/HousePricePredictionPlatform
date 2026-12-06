
const API_BASE_URL = "/api";

const elements = {
    datasetRows: document.getElementById("dataset-rows"),
    selectedModel: document.getElementById("selected-model"),
    modelR2: document.getElementById("model-r2"),
    ingestionStatus: document.getElementById("ingestion-status"),
    preprocessingStatus: document.getElementById("preprocessing-status"),
    edaStatus: document.getElementById("eda-status"),
    applicationDetails: document.getElementById("application-details"),
    pipelineHistory: document.getElementById("pipeline-history"),
    refreshButton: document.getElementById("refresh-button")
};

async function fetchAPI(endpoint) {
    const response = await fetch(`${API_BASE_URL}/${endpoint}`);

    if (!response.ok) {
        throw new Error(
            `API request failed: ${endpoint} (HTTP ${response.status})`
        );
    }

    return response.json();
}

function formatNumber(value) {
    if (value === null || value === undefined) {
        return "N/A";
    }

    return Number(value).toLocaleString("en-US");
}

function formatDate(value) {
    if (!value) {
        return "N/A";
    }

    return new Date(value).toLocaleString();
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

function setText(element, value) {
    element.textContent = value;
}

function showError(element, message) {
    element.textContent = message;
    element.style.color = "#dc2626";
}

// 1. Application information
async function loadApplicationDetails() {
    try {
        const data = await fetchAPI("application");

        const details = Object.entries(data)
            .map(([key, value]) => {
                const formattedValue = Array.isArray(value)
                    ? value.join(", ")
                    : typeof value === "object" && value !== null
                        ? JSON.stringify(value)
                        : String(value);

                return `
                    <div class="pipeline-stage">
                        <span>${escapeHTML(key.replaceAll("_", " "))}</span>
                        <strong>${escapeHTML(formattedValue)}</strong>
                    </div>
                `;
            })
            .join("");

        elements.applicationDetails.innerHTML =
            details || "No application details available.";

    } catch (error) {
        showError(elements.applicationDetails, error.message);
    }
}

// 2. Dataset summary
async function loadDatasetSummary() {
    try {
        const data = await fetchAPI("dataset/summary");

        setText(
            elements.datasetRows,
            formatNumber(data.modeling_rows)
        );

    } catch (error) {
        showError(elements.datasetRows, error.message);
    }
}

// 3. Machine learning metrics
async function loadModelMetrics() {
    try {
        const data = await fetchAPI("model/metrics");

        const selectedModel = data.models.find(
            model => model.model === data.best_model
        );

        setText(
            elements.selectedModel,
            data.best_model || "N/A"
        );

        setText(
            elements.modelR2,
            selectedModel
                ? selectedModel.r2.toFixed(4)
                : "N/A"
        );

    } catch (error) {
        showError(elements.selectedModel, error.message);
        showError(elements.modelR2, error.message);
    }
}

// 4. Pipeline artifact availability
async function loadPipelineStatus() {
    try {
        const data = await fetchAPI("pipeline/status");

        const status = data.status === "artifacts_available"
            ? "Available"
            : "Incomplete";

        const color = data.status === "artifacts_available"
            ? "#15803d"
            : "#dc2626";

        const heading = document.createElement("div");
        heading.style.marginBottom = "12px";

        const label = document.createElement("strong");
        label.textContent = `Pipeline artifacts: ${status}`;
        label.style.color = color;

        heading.appendChild(label);

        const details = Object.entries(data.pipeline_artifacts || {})
            .map(([name, artifact]) => `
                <div class="pipeline-stage">
                    <span>${escapeHTML(name.replaceAll("_", " "))}</span>
                    <strong style="color: ${
                        artifact.available ? "#15803d" : "#dc2626"
                    }">
                        ${artifact.available ? "Available" : "Missing"}
                    </strong>
                </div>
            `)
            .join("");

        const container = document.getElementById("application-details");

        // Keep application information and artifact information separate.
        const statusElement = document.getElementById("artifact-status");

        if (statusElement) {
            statusElement.replaceChildren(heading);
            statusElement.insertAdjacentHTML("beforeend", details);
        } else {
            console.info("Pipeline artifact status:", data);
        }

    } catch (error) {
        console.error("Pipeline status API:", error);
    }
}

// 5. Pipeline history and individual stage status
async function loadPipelineHistory() {
    try {
        const data = await fetchAPI("pipeline/history?limit=5");

        const runs = data.runs || [];

        if (runs.length === 0) {
            elements.pipelineHistory.innerHTML = `
                <tr>
                    <td colspan="4">No pipeline executions found.</td>
                </tr>
            `;
            return;
        }

        const latestRun = runs[0];

        // Update stage indicators from the latest actual execution.
        const stages = latestRun.stages || {};

        setText(
            elements.ingestionStatus,
            stages.ingestion?.status || "Not available"
        );

        setText(
            elements.preprocessingStatus,
            stages.preprocessing?.status || "Not available"
        );

        setText(
            elements.edaStatus,
            stages.eda?.status || "Not available"
        );

        // Render recent executions.
        elements.pipelineHistory.innerHTML = runs.map(run => `
            <tr>
                <td title="${escapeHTML(run.flow_run_id)}">
                    ${escapeHTML(run.flow_run_id.slice(0, 8))}...
                </td>
                <td>${escapeHTML(formatDate(run.started_at))}</td>
                <td>${escapeHTML(run.status)}</td>
                <td>${
                    run.duration_seconds !== null &&
                    run.duration_seconds !== undefined
                        ? `${escapeHTML(run.duration_seconds)} sec`
                        : "N/A"
                }</td>
            </tr>
        `).join("");

    } catch (error) {
        showError(elements.ingestionStatus, error.message);
        showError(elements.preprocessingStatus, error.message);
        showError(elements.edaStatus, error.message);

        elements.pipelineHistory.innerHTML = `
            <tr>
                <td colspan="4">${escapeHTML(error.message)}</td>
            </tr>
        `;
    }
}

/* 7. EDA visualization gallery */

const edaGallery = document.getElementById("eda-gallery");
const refreshEdaButton = document.getElementById("refresh-eda-button");

async function loadEdaCharts() {
    if (!edaGallery) return;

    edaGallery.innerHTML =
        '<p class="gallery-loading">Loading EDA visualizations...</p>';

    try {
        const data = await fetchAPI("eda/charts");
        const charts = data.charts || [];

        if (charts.length === 0) {
            edaGallery.innerHTML =
                '<p>No EDA visualizations are currently available.</p>';
            return;
        }

        const categories = [
            "Univariate Analysis",
            "Outlier Analysis",
            "Bivariate Analysis",
            "Advanced Analysis"
        ];

        edaGallery.innerHTML = categories.map(category => {
            const categoryCharts = charts.filter(
                chart => chart.category === category
            );

            if (categoryCharts.length === 0) return "";

            const chartCards = categoryCharts.map(chart => `
                <article class="eda-chart-card">
                    <h4>${escapeHTML(chart.title)}</h4>
                    <p>${escapeHTML(chart.description)}</p>
                    <img
                        src="${escapeHTML(chart.url)}"
                        alt="${escapeHTML(chart.title)}"
                        loading="lazy"
                        onerror="this.alt='Chart unavailable'; this.style.display='none';"
                    >
                </article>
            `).join("");

            return `
                <div class="eda-category">
                    <h3>${escapeHTML(category)}</h3>
                    <div class="eda-chart-grid">
                        ${chartCards}
                    </div>
                </div>
            `;
        }).join("");

    } catch (error) {
        edaGallery.innerHTML = `
            <p class="gallery-error">
                Unable to load EDA charts: ${escapeHTML(error.message)}
            </p>
        `;
    }
}

if (refreshEdaButton) {
    refreshEdaButton.addEventListener("click", loadEdaCharts);
}


// Refresh all dashboard components independently.
async function loadDashboard() {
    elements.refreshButton.disabled = true;
    elements.refreshButton.textContent = "Refreshing...";

    await Promise.all([
        loadApplicationDetails(),
        loadDatasetSummary(),
        loadModelMetrics(),
        loadPipelineStatus(),
        loadPipelineHistory(),
        loadEdaCharts()
    ]);

    elements.refreshButton.disabled = false;
    elements.refreshButton.textContent = "Refresh Dashboard";
}

elements.refreshButton.addEventListener("click", loadDashboard);

// Initial dashboard load.
loadDashboard();

// 6. House price prediction
const predictionForm = document.getElementById("prediction-form");
const predictButton = document.getElementById("predict-button");
const predictionResult = document.getElementById("prediction-result");
const predictionError = document.getElementById("prediction-error");

predictionForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    predictionResult.hidden = true;
    predictionError.hidden = true;

    predictButton.disabled = true;
    predictButton.textContent = "Predicting...";

    try {
        const payload = {
            bedrooms: Number(document.getElementById("bedrooms").value),
            bathrooms: Number(document.getElementById("bathrooms").value),
            sqft_living: Number(document.getElementById("sqft_living").value),
            sqft_lot: Number(document.getElementById("sqft_lot").value),
            floors: Number(document.getElementById("floors").value),
            waterfront: Number(document.getElementById("waterfront").value),
            view: Number(document.getElementById("view").value),
            condition: Number(document.getElementById("condition").value),
            sqft_basement: Number(document.getElementById("sqft_basement").value),
            property_age: Number(document.getElementById("property_age").value),
            is_renovated: Number(document.getElementById("is_renovated").value),
            basement_ratio: Number(document.getElementById("basement_ratio").value),
            city: document.getElementById("city").value.trim(),
            statezip: document.getElementById("statezip").value.trim()
        };

        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();

        if (!response.ok) {
            const message = Array.isArray(result.detail)
                ? result.detail.map(error => error.msg).join("; ")
                : result.detail || "Prediction request failed.";

            throw new Error(message);
        }

        document.getElementById("predicted-price").textContent =
            new Intl.NumberFormat("en-US", {
                style: "currency",
                currency: result.currency,
                maximumFractionDigits: 2
            }).format(result.predicted_price);

        document.getElementById("prediction-model").textContent =
            `Model used: ${result.model}`;

        predictionResult.hidden = false;

    } catch (error) {
        predictionError.textContent = error.message;
        predictionError.hidden = false;

    } finally {
        predictButton.disabled = false;
        predictButton.textContent = "Predict House Price";
    }
});
