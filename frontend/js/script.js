const API_BASE_URL = "http://127.0.0.1:8000";
const DEMO_ANALYST_ID = 3;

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
    if (fieldName === "assigned_to") {
        return "alterou o responsável";
    }

    return "alterou o status";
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

        const matchesSearch = searchableText.includes(searchTerm);
        const matchesStatus =
            !selectedStatus || ticket.status === selectedStatus;
        const matchesPriority =
            !selectedPriority || ticket.priority === selectedPriority;

        return matchesSearch && matchesStatus && matchesPriority;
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
            <option
                value=""
                ${currentAnalyst ? "" : "selected"}
                disabled
            >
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

                <div class="ticket-actions">
                    <label for="status-${ticketId}">
                        Atualizar status
                    </label>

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
                    <label for="analyst-${ticketId}">
                        Atribuir responsável
                    </label>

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
        const response = await fetch(`${API_BASE_URL}/tickets`);

        if (!response.ok) {
            throw new Error("A API não conseguiu carregar os chamados.");
        }

        const data = await response.json();
        allTickets = data.tickets ?? [];

        document.querySelector("#total-tickets").textContent =
            data.total ?? allTickets.length;

        document.querySelector("#open-tickets").textContent =
            allTickets.filter(
                (ticket) =>
                    !["Fechado", "Cancelado", "Resolvido"].includes(
                        ticket.status
                    )
            ).length;

        document.querySelector("#critical-tickets").textContent =
            allTickets.filter(
                (ticket) => ticket.priority === "Crítica"
            ).length;

        renderTickets();
    } catch (error) {
        listMessage.textContent =
            "Não consegui acessar a API. Confira se o servidor está ligado.";
        console.error(error);
    }
}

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
        requester_id: Number(formData.get("requester_id")),
        category_id: Number(formData.get("category_id")),
        priority_id: Number(formData.get("priority_id")),
    };

    try {
        const response = await fetch(`${API_BASE_URL}/tickets`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(ticket),
        });

        const result = await response.json();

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
            const response = await fetch(
                `${API_BASE_URL}/tickets/${ticketId}/history`
            );
            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Não foi possível carregar o histórico."
                );
            }

            const history = data.history ?? [];

            if (history.length === 0) {
                historyPanel.textContent =
                    "Este chamado ainda não tem alterações.";
            } else {
                historyPanel.innerHTML = history.map((entry) => `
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
            }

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
            const response = await fetch(
                `${API_BASE_URL}/tickets/${ticketId}/assignment`,
                {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        analyst_id: Number(analystSelect.value),
                        changed_by: DEMO_ANALYST_ID,
                    }),
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Não foi possível atribuir o chamado."
                );
            }

            await loadTickets();
            listMessage.textContent = result.message;
        } catch (error) {
            listMessage.textContent = error.message;
        } finally {
            if (assignmentButton.isConnected) {
                assignmentButton.disabled = false;
                assignmentButton.textContent = "Salvar responsável";
            }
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
        const response = await fetch(
            `${API_BASE_URL}/tickets/${ticketId}/status`,
            {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    status_id: Number(statusSelect.value),
                    changed_by: DEMO_ANALYST_ID,
                }),
            }
        );

        const result = await response.json();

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

loadTickets();