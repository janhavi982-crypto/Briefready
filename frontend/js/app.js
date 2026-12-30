
/* =====================================
   BRIEFREADY - APP FUNCTIONALITY
===================================== */

// PAGE NAVIGATION
if (typeof window.showPage !== "function") {
    window.showPage = function (pageId) {
        const page = document.getElementById(pageId);

        if (!page) {
            console.error("Page not found:", pageId);
            return;
        }

        document.querySelectorAll(".page").forEach(item => {
            item.classList.remove("active");
        });

        page.classList.add("active");

        document.querySelectorAll(".nav-link").forEach(link => {
            link.classList.toggle(
                "active",
                link.dataset.page === pageId
            );
        });

        const activeLink = document.querySelector(
            `.nav-link[data-page="${pageId}"]`
        );

        const breadcrumb = document.getElementById("breadcrumb-title");

        if (breadcrumb) {
            breadcrumb.textContent =
                activeLink?.querySelector("span")?.textContent || pageId;
        }

        window.location.hash = pageId;

        if (window.lucide) {
            window.lucide.createIcons();
        }
    };
}

// NAVIGATION FALLBACK
document.addEventListener("click", event => {
    const navLink = event.target.closest(".nav-link");

    if (navLink) {
        event.preventDefault();
        event.stopImmediatePropagation();

        window.showPage(navLink.dataset.page);
        return;
    }

    const projectButton = event.target.closest(".open-project-btn");

    if (projectButton) {
        event.preventDefault();

        const id = Number(projectButton.dataset.projectId);

        if (id) {
            openProjectBrief(id);
        }
    }
}, true);


// OPEN PROJECT
window.openProjectBrief = function (projectId) {
    const id = Number(projectId);

    if (!id) return;

    [
        "brief-project-id",
        "budget-project-id",
        "timeline-project-id",
        "proposal-project-id"
    ].forEach(fieldId => {
        const field = document.getElementById(fieldId);

        if (field) field.value = id;
    });

    window.showPage("brief");
};


// RESULT DISPLAY
function showResult(elementId, content, isError = false) {
    const container = document.getElementById(elementId);

    if (!container) return;

    let output = "";

    if (typeof content === "string") {
        output = content;
    } else if (content && typeof content === "object") {

        const preferredFields = [
            "brief",
            "project_brief",
            "proposal",
            "budget",
            "estimated_budget",
            "timeline",
            "estimated_timeline",
            "total_budget",
            "message"
        ];

        const foundFields = preferredFields.filter(
            key => content[key] !== undefined && content[key] !== null
        );

        if (foundFields.length > 0) {
            output = foundFields.map(key => {
                const value = content[key];

                return `<strong>${key.replaceAll("_", " ").toUpperCase()}</strong>
                        <p>${escapeHTML(
                            typeof value === "object"
                                ? JSON.stringify(value, null, 2)
                                : value
                        )}</p>`;
            }).join("");
        } else {
            output = `<pre>${escapeHTML(
                JSON.stringify(content, null, 2)
            )}</pre>`;
        }

    } else {
        output = String(content ?? "No result returned.");
    }

    container.innerHTML = `
        <div class="result-card ${isError ? "error" : ""}">
            ${typeof content === "string"
                ? `<p>${escapeHTML(output)}</p>`
                : output}
        </div>
    `;

    if (window.lucide) {
        window.lucide.createIcons();
    }
}


// BUTTON LOADING STATE
function setButtonLoading(button, loading, originalText) {
    button.disabled = loading;
    button.textContent = loading ? "Please wait..." : originalText;
}


// GET SELECTED FEATURES
function getSelectedFeatures(pageId) {
    const page = document.getElementById(pageId);

    if (!page) return [];

    return Array.from(
        page.querySelectorAll('.feature-grid input[type="checkbox"]:checked')
    ).map(input => input.value);
}


// VALIDATE PROJECT ID
function getValidProjectId(inputId) {
    const input = document.getElementById(inputId);
    const id = Number(input?.value);

    if (!Number.isInteger(id) || id <= 0) {
        throw new Error("Please enter a valid Project ID.");
    }

    return id;
}


// AI PROJECT BRIEF
const briefButton = document.getElementById("generate-brief-btn");

if (briefButton) {
    briefButton.addEventListener("click", async () => {
        const originalText = "Generate AI Brief";

        try {
            const projectId = getValidProjectId("brief-project-id");

            setButtonLoading(briefButton, true, originalText);

            showResult("brief-result", "Generating your AI project brief...");

            const result = await API.generateBrief(projectId);

            showResult("brief-result", result);

            if (typeof loadProjects === "function") {
                await loadProjects();
            }

        } catch (error) {
            showResult("brief-result", error.message, true);

        } finally {
            setButtonLoading(briefButton, false, originalText);

            if (window.lucide) window.lucide.createIcons();
        }
    });
}


// BUDGET ESTIMATOR
const budgetButton = document.getElementById("estimate-budget-btn");

if (budgetButton) {
    budgetButton.addEventListener("click", async () => {
        const originalText = "Calculate Budget";

        try {
            const projectId = getValidProjectId("budget-project-id");
            const features = getSelectedFeatures("budget");

            if (features.length === 0) {
                throw new Error("Please select at least one project feature.");
            }

            const complexity =
                document.getElementById("complexity").value;

            setButtonLoading(budgetButton, true, originalText);

            showResult("budget-result", "Calculating your project budget...");

            const result = await API.estimateBudget({
                project_id: projectId,
                features: features,
                complexity: complexity
            });

            showResult("budget-result", result);

        } catch (error) {
            showResult("budget-result", error.message, true);

        } finally {
            setButtonLoading(budgetButton, false, originalText);

            if (window.lucide) window.lucide.createIcons();
        }
    });
}


// TIMELINE PLANNER
const timelineButton = document.getElementById("estimate-timeline-btn");

if (timelineButton) {
    timelineButton.addEventListener("click", async () => {
        const originalText = "Generate Timeline";

        try {
            const projectId = getValidProjectId("timeline-project-id");
            const features = getSelectedFeatures("timeline");

            if (features.length === 0) {
                throw new Error("Please select at least one project feature.");
            }

            setButtonLoading(timelineButton, true, originalText);

            showResult(
                "timeline-result",
                "Preparing your project timeline..."
            );

            const result = await API.estimateTimeline({
                project_id: projectId,
                features: features
            });

            showResult("timeline-result", result);

        } catch (error) {
            showResult("timeline-result", error.message, true);

        } finally {
            setButtonLoading(timelineButton, false, originalText);

            if (window.lucide) window.lucide.createIcons();
        }
    });
}


// PROPOSAL GENERATOR
const proposalButton = document.getElementById("generate-proposal-btn");

if (proposalButton) {
    proposalButton.addEventListener("click", async () => {
        const originalText = "Generate Proposal";

        try {
            const projectId = getValidProjectId("proposal-project-id");

            setButtonLoading(proposalButton, true, originalText);

            showResult(
                "proposal-result",
                "Creating your professional proposal..."
            );

            const result = await API.generateProposal(projectId);

            showResult("proposal-result", result);

            const downloadButton =
                document.getElementById("download-pdf-btn");

            if (downloadButton) {
                downloadButton.hidden = false;
            }

            if (typeof loadProjects === "function") {
                await loadProjects();
            }

        } catch (error) {
            showResult("proposal-result", error.message, true);

        } finally {
            setButtonLoading(proposalButton, false, originalText);

            if (window.lucide) window.lucide.createIcons();
        }
    });
}


// PDF DOWNLOAD
const downloadButton = document.getElementById("download-pdf-btn");

if (downloadButton) {
    downloadButton.addEventListener("click", async () => {
        const originalText = "Download PDF";

        try {
            const projectId = getValidProjectId("proposal-project-id");

            setButtonLoading(downloadButton, true, originalText);

            const blob = await API.downloadPDF(projectId);

            const url = URL.createObjectURL(blob);

            const link = document.createElement("a");
            link.href = url;
            link.download = `BriefReady_Project_${projectId}.pdf`;

            document.body.appendChild(link);
            link.click();
            link.remove();

            URL.revokeObjectURL(url);

        } catch (error) {
            showResult("proposal-result", error.message, true);

        } finally {
            setButtonLoading(downloadButton, false, originalText);

            if (window.lucide) window.lucide.createIcons();
        }
    });
}

console.log("BriefReady app.js loaded successfully!");
