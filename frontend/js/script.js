const API_BASE_URL = "https://smartdesk-it-service-management-production.up.railway.app";
const TOKEN_STORAGE_KEY = "smartdesk_access_token";

const STATUS_OPTIONS = [
    { id: 1, name: "Aberto" },
    { id: 2, name: "Em atendimento" },
    { id: 3, name: "Aguardando usuário" },
    { id: 4, name: "Escalado" },
    { id: 5, name: "Resolvido" },
    { id: 6, name: "Fechado" },
    { id: 7, name: "Cancelado" },
];

const ANALYST_OPTIONS = [
    { id: 3, name: "Bruna Costa", role: "Analista N1" },
    { id: 4, name: "Diego Almeida", role: "Analista N2" },
    { id: 5, name: "Marina Ferreira", role: "Analista N3" },
];

const loginPanel = document.querySelector("#login-panel");
const loginForm = document.querySelector("#login-form");
const loginEmail = document.querySelector("#login-email");
const loginPassword = document.querySelector("#login-password");
const loginMessage = document.querySelector("#login-message");
const loginButton = document.querySelector("#login-button");
const appShell = document.querySelector("#app-shell");
const sessionActions = document.querySelector("#session-actions");
const currentUserLabel = document.querySelector("#current-user-label");
const logoutButton = document.querySelector("#logout-button");

const ticketForm = document.querySelector("#ticket-form");
const ticketList = document.querySelector("#ticket-list");
const formMessage = document.querySelector("#form-message");
const listMessage = document.querySelector("#list-message");
const submitButton = document.querySelector("#submit-button");
const refreshButton = document.querySelector("#refresh-button");
const searchInput = document.querySelector("#ticket-search");
const statusFilter = document.querySelector("#ticket-status-filter");
const priorityFilter = document.querySelector("#ticket-priority-filter");
const clearFiltersButton = document.querySelector("#clear-ticket-filters");

let accessToken = sessionStorage.getItem(TOKEN_STORAGE_KEY);
let currentUser = null;
let allTickets = [];

function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, (character) => {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;",
        };

        return entities[character];
    });
}

function getStatusClass(status) {
    return String(status ?? "")
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .replace(/\s+/g, "-");
}

function getStatusId(statusName) {
    const status = STATUS_OPTIONS.find(
        (option) => option.name === statusName
    );

    return status ? status.id : 1;
}

function getHistoryAction(fieldName) {
    return fieldName === "assigned_to"
        ? "alterou o responsável"
        : "alterou o status";
}

function logout(message = "") {
    sessionStorage.removeItem(TOKEN_STORAGE_KEY);
    accessToken = null;
    currentUser = null;
    allTickets = [];

    loginPanel.hidden = false;
    appShell.hidden = true;
    sessionActions.hidden = true;
    loginPassword.value = "";
    loginMessage.textContent = message;
    loginMessage.className = "form-message";
}

async function apiFetch(path, options = {}) {
    const headers = new Headers(options.headers || {});

    if (accessToken) {
        headers.set("Authorization", `Bearer ${accessToken}`);
    }

    const response = await fetch(`${API_BASE_URL}${path}`, {
        ...options,
        headers,
    });

    if (response.status === 401) {
        logout("Sua sessão expirou. Entre novamente.");
        throw new Error("Sessão expirada.");
    }

    return response;
}

async function readResponse(response) {
    return response.json().catch(() => ({}));
}

function canManageTickets() {
    const role = currentUser?.role_name ?? currentUser?.role ?? "";

    return [
        "Administrador",
        "Gestor",
        "Analista N1",
        "Analista N2",
        "Analista N3",
    ].includes(role);
}

function renderTickets() {
    const searchTerm = searchInput.value
        .trim()
        .toLocaleLowerCase("pt-BR");

    const selectedStatus = statusFilter.value;
    const selectedPriority = priorityFilter.value;

    const filteredTickets = allTickets.filter((ticket) => {
        const searchableText = [
            ticket.ticket_id,
            ticket.title,
            ticket.description,
            ticket.requester,
            ticket.assigned_to || "Não atribuído",
            ticket.category,
        ]
            .join(" ")
            .toLocaleLowerCase("pt-BR");

        return (
            searchableText.includes(searchTerm) &&
            (!selectedStatus || ticket.status === selectedStatus) &&
            (!selectedPriority || ticket.priority === selectedPriority)
        );
    });

    if (filteredTickets.length === 0) {
        listMessage.textContent = allTickets.length === 0
            ? "Ainda não há chamados cadastrados."
            : "Nenhum chamado encontrado com esses filtros.";

        ticketList.replaceChildren();
        return;
    }

    listMessage.textContent =
        `Exibindo ${filteredTickets.length} de ${allTickets.length} chamados.`;

    const managementControls = canManageTickets();

    ticketList.innerHTML = filteredTickets.map((ticket) => {
        const ticketId = Number(ticket.ticket_id);

        const statusOptions = STATUS_OPTIONS.map((status) => `
            <option
                value="${status.id}"
                ${status.id === getStatusId(ticket.status) ? "selected" : ""}
            >
                ${escapeHtml(status.name)}
            </option>
        `).join("");

        const currentAnalyst = ANALYST_OPTIONS.find(
            (analyst) => analyst.name === ticket.assigned_to
        );

        const analystOptions = `
            <option value="" ${currentAnalyst ? "" : "selected"} disabled>
                Selecione um analista
            </option>
            ${ANALYST_OPTIONS.map((analyst) => `
                <option
                    value="${analyst.id}"
                    ${analyst.id === currentAnalyst?.id ? "selected" : ""}
                >
                    ${escapeHtml(analyst.name)} — ${escapeHtml(analyst.role)}
                </option>
            `).join("")}
        `;

        const actionControls = managementControls ? `
            <div class="ticket-actions">
                <label for="status-${ticketId}">Atualizar status</label>
                <div class="ticket-action-row">
                    <select id="status-${ticketId}" class="status-select">
                        ${statusOptions}
                    </select>
                    <button
                        class="status-update-button"
                        type="button"
                        data-ticket-id="${ticketId}"
                    >
                        Salvar status
                    </button>
                </div>
            </div>

            <div class="ticket-actions">
                <label for="analyst-${ticketId}">Atribuir responsável</label>
                <div class="ticket-action-row">
                    <select
                        id="analyst-${ticketId}"
                        class="status-select assignment-select"
                    >
                        ${analystOptions}
                    </select>
                    <button
                        class="status-update-button assignment-update-button"
                        type="button"
                        data-ticket-id="${ticketId}"
                    >
                        Salvar responsável
                    </button>
                </div>
            </div>
        ` : "";

        return `
            <article class="ticket-card">
                <div class="ticket-card-top">
                    <div>
                        <p class="ticket-id">Chamado #${ticketId}</p>
                        <h3>${escapeHtml(ticket.title)}</h3>
                    </div>
                    <span class="status-badge ${escapeHtml(
                        getStatusClass(ticket.status)
                    )}">
                        ${escapeHtml(ticket.status)}
                    </span>
                </div>

                <p class="ticket-description">
                    ${escapeHtml(ticket.description)}
                </p>

                <p class="ticket-meta">
                    ${escapeHtml(ticket.category)}
                    · Prioridade ${escapeHtml(ticket.priority)}
                    · Solicitante: ${escapeHtml(ticket.requester)}
                    · Responsável: ${escapeHtml(
                        ticket.assigned_to || "Não atribuído"
                    )}
                </p>

                ${actionControls}

                <button
                    class="history-toggle-button"
                    type="button"
                    data-ticket-id="${ticketId}"
                >
                    Ver histórico
                </button>

                <div
                    class="history-content"
                    id="history-${ticketId}"
                    hidden
                ></div>
            </article>
        `;
    }).join("");
}

async function loadTickets() {
    listMessage.textContent = "Carregando chamados...";
    ticketList.replaceChildren();

    try {
        const response = await apiFetch("/tickets");
        const data = await readResponse(response);

        if (!response.ok) {
            throw new Error(data.detail || "Não foi possível carregar os chamados.");
        }

        allTickets = data.tickets ?? [];

        document.querySelector("#total-tickets").textContent =
            data.total ?? allTickets.length;

        document.querySelector("#open-tickets").textContent =
            allTickets.filter(
                (ticket) =>
                    !["Fechado", "Cancelado", "Resolvido"].includes(ticket.status)
            ).length;

        document.querySelector("#critical-tickets").textContent =
            allTickets.filter((ticket) => ticket.priority === "Crítica").length;

        renderTickets();
    } catch (error) {
        if (accessToken) {
            listMessage.textContent =
                error.message || "Não consegui carregar os chamados.";
        }
    }
}

async function openAppWithToken() {
    const response = await apiFetch("/users/me");
    const user = await readResponse(response);

    if (!response.ok) {
        throw new Error(
            user.detail || "Não consegui carregar os dados da sua conta."
        );
    }

    currentUser = user;
    currentUserLabel.textContent =
        `${user.full_name} · ${user.role_name}`;

    loginPanel.hidden = true;
    appShell.hidden = false;
    sessionActions.hidden = false;

    await loadTickets();
}

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    loginMessage.textContent = "";
    loginMessage.className = "form-message";
    loginButton.disabled = true;
    loginButton.textContent = "Entrando...";

    const body = new URLSearchParams();
    body.set("grant_type", "password");
    body.set("username", loginEmail.value.trim());
    body.set("password", loginPassword.value);

    try {
        const response = await fetch(`${API_BASE_URL}/token`, {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
            },
            body,
        });

        const result = await readResponse(response);

        if (!response.ok) {
            throw new Error(
                result.detail || "E-mail ou senha inválidos."
            );
        }

        accessToken = result.access_token;
        sessionStorage.setItem(TOKEN_STORAGE_KEY, accessToken);

        await openAppWithToken();
        loginPassword.value = "";
    } catch (error) {
        logout(error.message || "Não foi possível entrar.");
    } finally {
        loginButton.disabled = false;
        loginButton.textContent = "Entrar";
    }
});

logoutButton.addEventListener("click", () => {
    logout("Você saiu da sua conta.");
});

ticketForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    formMessage.textContent = "";
    formMessage.className = "form-message";
    submitButton.disabled = true;
    submitButton.textContent = "Enviando...";

    const formData = new FormData(ticketForm);
    const ticket = {
        title: formData.get("title").trim(),
        description: formData.get("description").trim(),
        category_id: Number(formData.get("category_id")),
        priority_id: Number(formData.get("priority_id")),
    };

    try {
        const response = await apiFetch("/tickets", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(ticket),
        });

        const result = await readResponse(response);

        if (!response.ok) {
            throw new Error(
                result.detail || "Não foi possível abrir o chamado."
            );
        }

        formMessage.textContent =
            `Chamado #${result.ticket_id} aberto com sucesso!`;
        formMessage.classList.add("success");
        ticketForm.reset();

        await loadTickets();
    } catch (error) {
        formMessage.textContent = error.message;
        formMessage.classList.add("error");
    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "Enviar chamado";
    }
});

ticketList.addEventListener("click", async (event) => {
    const historyButton = event.target.closest(".history-toggle-button");

    if (historyButton) {
        const ticketId = Number(historyButton.dataset.ticketId);
        const historyPanel = document.querySelector(`#history-${ticketId}`);
        const shouldOpen = historyPanel.hidden;

        historyPanel.hidden = !shouldOpen;
        historyButton.textContent = shouldOpen
            ? "Ocultar histórico"
            : "Ver histórico";

        if (!shouldOpen || historyPanel.dataset.loaded === "true") {
            return;
        }

        historyPanel.textContent = "Carregando histórico...";

        try {
            const response = await apiFetch(
                `/tickets/${ticketId}/history`
            );
            const data = await readResponse(response);

            if (!response.ok) {
                throw new Error(
                    data.detail || "Não foi possível carregar o histórico."
                );
            }

            const history = data.history ?? [];

            historyPanel.innerHTML = history.length === 0
                ? "Este chamado ainda não tem alterações."
                : history.map((entry) => `
                    <p class="history-entry">
                        <strong>${escapeHtml(entry.changed_by)}</strong>
                        ${getHistoryAction(entry.field_name)} de
                        <strong>${escapeHtml(entry.old_value)}</strong>
                        para
                        <strong>${escapeHtml(entry.new_value)}</strong>
                        <br>
                        <small>
                            ${new Date(entry.changed_at).toLocaleString("pt-BR")}
                        </small>
                    </p>
                `).join("");

            historyPanel.dataset.loaded = "true";
        } catch (error) {
            historyPanel.textContent = error.message;
        }

        return;
    }

    const assignmentButton = event.target.closest(
        ".assignment-update-button"
    );

    if (assignmentButton) {
        const ticketId = Number(assignmentButton.dataset.ticketId);
        const analystSelect = document.querySelector(`#analyst-${ticketId}`);

        if (!analystSelect.value) {
            listMessage.textContent = "Selecione um analista.";
            return;
        }

        assignmentButton.disabled = true;
        assignmentButton.textContent = "Salvando...";

        try {
            const response = await apiFetch(
                `/tickets/${ticketId}/assignment`,
                {
                    method: "PATCH",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        analyst_id: Number(analystSelect.value),
                    }),
                }
            );

            const result = await readResponse(response);

            if (!response.ok) {
                throw new Error(
                    result.detail || "Não foi possível atribuir o chamado."
                );
            }

            await loadTickets();
            listMessage.textContent = result.message;
        } catch (error) {
            listMessage.textContent = error.message;
        }

        return;
    }

    const statusButton = event.target.closest(".status-update-button");

    if (!statusButton) {
        return;
    }

    const ticketId = Number(statusButton.dataset.ticketId);
    const statusSelect = document.querySelector(`#status-${ticketId}`);

    statusButton.disabled = true;
    statusButton.textContent = "Salvando...";

    try {
        const response = await apiFetch(
            `/tickets/${ticketId}/status`,
            {
                method: "PATCH",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    status_id: Number(statusSelect.value),
                }),
            }
        );

        const result = await readResponse(response);

        if (!response.ok) {
            throw new Error(
                result.detail || "Não foi possível atualizar o status."
            );
        }

        await loadTickets();
        listMessage.textContent = result.message;
    } catch (error) {
        listMessage.textContent = error.message;
        statusButton.disabled = false;
        statusButton.textContent = "Salvar status";
    }
});

searchInput.addEventListener("input", renderTickets);
statusFilter.addEventListener("change", renderTickets);
priorityFilter.addEventListener("change", renderTickets);

clearFiltersButton.addEventListener("click", () => {
    searchInput.value = "";
    statusFilter.value = "";
    priorityFilter.value = "";
    renderTickets();
});

refreshButton.addEventListener("click", loadTickets);

async function initializeApp() {
    if (!accessToken) {
        logout();
        return;
    }

    try {
        await openAppWithToken();
    } catch (error) {
        logout("Entre novamente para continuar.");
    }
}

initializeApp();