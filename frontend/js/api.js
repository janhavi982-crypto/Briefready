const API_BASE_URL = "https://briefready-api-lppd.onrender.com";

const API = {

    async request(endpoint, options = {}) {
        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`, {
                ...options,
                headers: {
                    "Content-Type": "application/json",
                    ...options.headers
                }
            });

            if (!response.ok) {
                let message = `Request failed (${response.status})`;

                try {
                    const errorData = await response.json();
                    message = errorData.detail || errorData.message || message;
                } catch {
                    // Keep the default error message.
                }

                throw new Error(message);
            }

            return await response.json();

        } catch (error) {
            if (error instanceof TypeError) {
                throw new Error(
                    "Cannot connect to BriefReady backend. Please try again."
                );
            }

            throw error;
        }
    },

    // CREATE PROJECT
    createProject(data) {
        return this.request("/projects/create", {
            method: "POST",
            body: JSON.stringify(data)
        });
    },

    // GET ALL PROJECTS
    getProjects() {
        return this.request("/projects/");
    },

    // GET SINGLE PROJECT
    getProject(projectId) {
        return this.request(`/projects/${projectId}`);
    },

    // GENERATE AI BRIEF
    generateBrief(projectId) {
        return this.request("/generate-brief/", {
            method: "POST",
            body: JSON.stringify({
                project_id: Number(projectId)
            })
        });
    },

    // ESTIMATE BUDGET
    estimateBudget(data) {
        return this.request("/estimate-budget/", {
            method: "POST",
            body: JSON.stringify(data)
        });
    },

    // ESTIMATE TIMELINE
    estimateTimeline(data) {
        return this.request("/estimate-timeline/", {
            method: "POST",
            body: JSON.stringify(data)
        });
    },

    // GENERATE AI PROPOSAL
    generateProposal(projectId) {
        return this.request(
            `/generate-proposal/?project_id=${encodeURIComponent(projectId)}`,
            {
                method: "POST"
            }
        );
    },

    // DOWNLOAD PROJECT PDF
    async downloadPDF(projectId) {
        const response = await fetch(
            `${API_BASE_URL}/export-pdf/${projectId}`
        );

        if (!response.ok) {
            throw new Error("Unable to download project PDF.");
        }

        return await response.blob();
    }
};