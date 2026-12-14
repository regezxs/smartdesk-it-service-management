const API_BASE_URL = "http://127.0.0.1:8000";

const ticketForm = document.querySelector("#ticket-form");
const ticketList = document.querySelector("#ticket-list");
const formMessage = document.querySelector("#form-message");
const listMessage = document.querySelector("#list-message");
const submitButton = document.querySelector("#submit-button");
const refreshButton = document.querySelector("#refresh-button");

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

async function loadTickets() {
    listMessage.textContent = "Carregando chamados...";
    ticketList.replaceChildren();

    try {
        const response = await fetch(`${API_BASE_URL}/tickets`);

        if (!response.ok) {
            throw new Error("A API não conseguiu carregar os chamados.");
        }

        const data = await response.json();
        const tickets = data.tickets ?? [];

        document.querySelector("#total-tickets").textContent = data.total ?? 0;
        document.querySelector("#open-tickets").textContent = tickets.filter(
            (ticket) => !["Fechado", "Cancelado", "Resolvido"].includes(ticket.status)
        ).length;
        document.querySelector("#critical-tickets").textContent = tickets.filter(
            (ticket) => ticket.priority === "Crítica"
        ).length;

        if (tickets.length === 0) {
            listMessage.textContent = "Ainda não há chamados cadastrados.";
            return;
        }

        listMessage.textContent = "";

        ticketList.innerHTML = tickets.map((ticket) => `
            <article class="ticket-card">
                <div class="ticket-card-top">
                    <div>
                        <p class="ticket-id">Chamado #${escapeHtml(ticket.ticket_id)}</p>
                        <h3>${escapeHtml(ticket.title)}</h3>
                    </div>
                    <span class="status-badge ${escapeHtml(getStatusClass(ticket.status))}">
                        ${escapeHtml(ticket.status)}
                    </span>
                </div>
                <p class="ticket-description">${escapeHtml(ticket.description)}</p>
                <p class="ticket-meta">
                    ${escapeHtml(ticket.category)} · Prioridade ${escapeHtml(ticket.priority)}
                    · Solicitante: ${escapeHtml(ticket.requester)}
                </p>
            </article>
        `).join("");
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
            throw new Error(result.detail || "Não foi possível abrir o chamado.");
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

refreshButton.addEventListener("click", loadTickets);

loadTickets();