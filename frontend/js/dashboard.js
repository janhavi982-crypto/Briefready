
function refreshIcons() {
    if (window.lucide) {
        window.lucide.createIcons();
    }
}

// ESCAPE HTML
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

// PAGE NAVIGATION
function showPage(pageId) {
    const selectedPage = document.getElementById(pageId);

    if (!selectedPage) {
        console.error("Page not found:", pageId);
        return;
    }

    document.querySelectorAll(".page").forEach(page => {
        page.classList.remove("active");
    });

    selectedPage.classList.add("active");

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
        const linkText = activeLink?.querySelector("span");

        breadcrumb.textContent = linkText
            ? linkText.textContent
            : pageId.charAt(0).toUpperCase() + pageId.slice(1);
    }

    window.location.hash = pageId;
    refreshIcons();
}

// SIDEBAR NAVIGATION
document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", event => {
        event.preventDefault();
        showPage(link.dataset.page);
    });
});

// PROJECT DATA
let projects = [];

function normalizeProjects(data) {
    if (Array.isArray(data)) return data;
    if (Array.isArray(data?.projects)) return data.projects;
    if (Array.isArray(data?.items)) return data.items;

    return [];
}

function getProjectStatus(status) {
    const labels = {
        created: "Created",
        brief_generated: "Brief Ready",
        proposal_generated: "Proposal Ready"
    };

    return labels[status] || status || "Created";
}

// PROJECT CARD
function createProjectCard(project) {
    const name = escapeHTML(
        project.project_name || `Project ${project.id}`
    );

    const status = escapeHTML(
        getProjectStatus(project.status)
    );

    const description = escapeHTML(
        project.client_request || "No project description available."
    );

    return `
        <div class="project-card">
            <div class="project-card-top">
                <div class="project-card-icon">
                    <i data-lucide="folder-heart"></i>
                </div>

                <span class="project-status">${status}</span>
            </div>

            <h3>${name}</h3>

            <p>${description}</p>

            <div class="project-card-footer">
                <span>Project #${escapeHTML(project.id)}</span>

                <button
                    type="button"
                    class="open-project-btn"
                    data-project-id="${Number(project.id)}"
                >
                    Open project →
                </button>
            </div>
        </div>
    `;
}

// DYNAMIC PROJECT BUTTON CLICK HANDLER
document.addEventListener("click", event => {
    const button = event.target.closest(".open-project-btn");

    if (!button) return;

    const projectId = Number(button.dataset.projectId);

    if (!projectId) {
        console.error("Invalid project ID");
        return;
    }

    openProjectBrief(projectId);
});

// RECENT PROJECTS
function renderRecentProjects() {
    const container = document.getElementById("recent-projects");

    if (!container) return;

    const recent = [...projects].reverse().slice(0, 3);

    if (recent.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">
                    <i data-lucide="folder-heart"></i>
                </div>
                <h3>Your project space is waiting!</h3>
                <p>Create your first project to see it appear here.</p>
                <button
                    class="secondary-btn"
                    onclick="showPage('create')"
                >
                    Create a project
                </button>
            </div>
        `;
    } else {
        container.innerHTML = recent.map(createProjectCard).join("");
    }

    refreshIcons();
}

// ALL PROJECTS
function renderAllProjects() {
    const container = document.getElementById("all-projects");

    if (!container) return;

    if (projects.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">
                    <i data-lucide="folder-heart"></i>
                </div>
                <h3>No projects yet</h3>
                <p>Your created projects will appear here.</p>
                <button
                    class="primary-btn"
                    onclick="showPage('create')"
                >
                    Create Project
                </button>
            </div>
        `;
    } else {
        container.innerHTML = projects
            .slice()
            .reverse()
            .map(createProjectCard)
            .join("");
    }

    refreshIcons();
}

// DASHBOARD STATISTICS
function updateStatistics() {
    const total = projects.length;

    const proposals = projects.filter(project =>
        project.status === "proposal_generated"
    ).length;

    const briefs = projects.filter(project =>
        ["brief_generated", "proposal_generated"].includes(project.status)
    ).length;

    const totalElement = document.getElementById("total-projects");
    const proposalElement = document.getElementById("total-proposals");
    const aiElement = document.getElementById("ai-projects");

    if (totalElement) totalElement.textContent = total;
    if (proposalElement) proposalElement.textContent = proposals;
    if (aiElement) aiElement.textContent = briefs;
}

// LOAD PROJECTS
async function loadProjects() {
    try {
        const response = await API.getProjects();

        projects = normalizeProjects(response);

        updateStatistics();
        renderRecentProjects();
        renderAllProjects();

    } catch (error) {
        console.error("Unable to load projects:", error);

        const container = document.getElementById("recent-projects");

        if (container && projects.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i data-lucide="cloud-off"></i>
                    <h3>Couldn't load projects</h3>
                    <p>${escapeHTML(error.message)}</p>
                    <button
                        class="secondary-btn"
                        onclick="loadProjects()"
                    >
                        Try again
                    </button>
                </div>
            `;

            refreshIcons();
        }
    }
}

// CREATE PROJECT
const createForm = document.getElementById("create-project-form");

if (createForm) {
    createForm.addEventListener("submit", async event => {
        event.preventDefault();

        const nameInput = document.getElementById("project-name");
        const requestInput = document.getElementById("client-request");
        const button = document.getElementById("create-project-btn");
        const message = document.getElementById("create-project-message");

        const projectName = nameInput.value.trim();
        const clientRequest = requestInput.value.trim();

        if (!clientRequest) {
            message.textContent = "Please enter the client requirements.";
            message.className = "form-message error";
            return;
        }

        button.disabled = true;
        button.textContent = "Creating project...";
        message.textContent = "";

        try {
            const result = await API.createProject({
                project_name: projectName || null,
                client_request: clientRequest
            });

            message.textContent = "Project created successfully! ✨";
            message.className = "form-message";

            createForm.reset();

            await loadProjects();

            const createdProject = result.project || result;
            const createdId = createdProject.id || result.project_id;

            if (createdId) {
                document.getElementById("brief-project-id").value = createdId;
                document.getElementById("budget-project-id").value = createdId;
                document.getElementById("timeline-project-id").value = createdId;
                document.getElementById("proposal-project-id").value = createdId;
            }

            setTimeout(() => {
                showPage("projects");
            }, 900);

        } catch (error) {
            message.textContent = error.message;
            message.className = "form-message error";

        } finally {
            button.disabled = false;
            button.innerHTML = '<i data-lucide="sparkles"></i> Create Project';
            refreshIcons();
        }
    });
}

// OPEN PROJECT BRIEF
function openProjectBrief(projectId) {
    const id = Number(projectId);

    if (!id) return;

    const fields = [
        "brief-project-id",
        "budget-project-id",
        "timeline-project-id",
        "proposal-project-id"
    ];

    fields.forEach(fieldId => {
        const element = document.getElementById(fieldId);

        if (element) {
            element.value = id;
        }
    });

    showPage("brief");
}

// INITIALIZE DASHBOARD
document.addEventListener("DOMContentLoaded", () => {
    const initialPage = window.location.hash.replace("#", "");

    if (initialPage && document.getElementById(initialPage)) {
        showPage(initialPage);
    } else {
        showPage("dashboard");
    }

    loadProjects();
});
