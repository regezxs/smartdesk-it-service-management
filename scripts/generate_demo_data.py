import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.database import get_connection


TOTAL_TICKETS = 300
RANDOM_SEED = 20261214

TITLES = [
    "Pedido não sincronizado entre sistemas",
    "Divergência na quantidade de estoque",
    "Falha na emissão de nota fiscal",
    "Acesso indisponível ao sistema",
    "Instabilidade na plataforma de vendas",
    "Erro na integração com o ERP",
    "Lentidão ao consultar pedidos",
    "Falha de conexão na unidade",
]

DESCRIPTIONS = [
    "Incidente identificado durante a rotina da operação.",
    "Problema relatado pela equipe e encaminhado para análise.",
    "Falha observada após atualização dos dados do pedido.",
    "Solicitação registrada para investigação pelo suporte.",
]


def sample_sla_minutes(rng, sla_minutes, compliance_chance):
    """Gera uma duração dentro ou acima do prazo configurado."""
    if rng.random() < compliance_chance:
        return rng.randint(1, max(1, int(sla_minutes * 0.9)))

    return rng.randint(
        sla_minutes + 1,
        max(sla_minutes + 2, int(sla_minutes * 2)),
    )


def main():
    rng = random.Random(RANDOM_SEED)
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT COUNT(*) FROM tickets WHERE title LIKE 'SD-DEMO-%'"
        )
        existing_demo_tickets = cursor.fetchone()[0]

        if existing_demo_tickets:
            print(
                f"Já existem {existing_demo_tickets} chamados gerados por este "
                "script. Nenhum dado foi inserido."
            )
            return

        cursor.execute("SELECT category_id FROM categories")
        category_ids = [row[0] for row in cursor.fetchall()]

        cursor.execute(
            """
            SELECT
                p.priority_id,
                p.priority_name,
                s.response_time_minutes,
                s.resolution_time_minutes
            FROM priorities p
            INNER JOIN sla_policies s
                ON s.priority_id = p.priority_id
            """
        )
        sla_by_priority = {
            row[0]: {
                "name": row[1],
                "response_minutes": row[2],
                "resolution_minutes": row[3],
            }
            for row in cursor.fetchall()
        }

        cursor.execute("SELECT status_id, status_name FROM ticket_status")
        status_ids = {name: status_id for status_id, name in cursor.fetchall()}

        cursor.execute(
            """
            SELECT u.user_id, r.role_name
            FROM users u
            INNER JOIN roles r
                ON r.role_id = u.role_id
            WHERE u.is_active = TRUE
            """
        )
        users = cursor.fetchall()

        requester_ids = [
            user_id
            for user_id, role_name in users
            if role_name == "Solicitante"
        ]
        analyst_ids = [
            user_id
            for user_id, role_name in users
            if role_name.startswith("Analista")
        ]

        if not category_ids or not sla_by_priority or not status_ids:
            raise RuntimeError(
                "Cadastre categorias, prioridades, status e políticas de SLA antes."
            )

        if not requester_ids or not analyst_ids:
            raise RuntimeError(
                "O banco precisa ter pelo menos um solicitante e um analista ativo."
            )

        status_weights = {
            "Aberto": 10,
            "Em atendimento": 18,
            "Aguardando usuário": 10,
            "Escalado": 8,
            "Resolvido": 18,
            "Fechado": 32,
            "Cancelado": 4,
        }

        available_statuses = [
            name for name in status_weights if name in status_ids
        ]
        weights = [status_weights[name] for name in available_statuses]
        now = datetime.now().replace(microsecond=0)

        for number in range(1, TOTAL_TICKETS + 1):
            status_name = rng.choices(
                available_statuses,
                weights=weights,
                k=1,
            )[0]

            priority_id = rng.choice(list(sla_by_priority))
            sla = sla_by_priority[priority_id]

            created_at = now - timedelta(
                days=rng.randint(3, 180),
                minutes=rng.randint(0, 1439),
            )

            has_response = status_name not in {"Aberto", "Cancelado"}
            first_response_at = None
            resolved_at = None
            closed_at = None

            response_delay = None
            if has_response:
                response_delay = sample_sla_minutes(
                    rng,
                    sla["response_minutes"],
                    compliance_chance=0.82,
                )
                first_response_at = created_at + timedelta(
                    minutes=response_delay
                )

            if status_name in {"Resolvido", "Fechado"}:
                resolution_delay = sample_sla_minutes(
                    rng,
                    sla["resolution_minutes"],
                    compliance_chance=0.76,
                )
                resolution_delay = max(
                    resolution_delay,
                    response_delay or 0,
                )
                resolved_at = created_at + timedelta(
                    minutes=resolution_delay
                )

            if status_name == "Fechado":
                closed_at = resolved_at + timedelta(
                    minutes=rng.randint(5, 1440)
                )

            requester_id = rng.choice(requester_ids)
            assigned_to = (
                rng.choice(analyst_ids)
                if status_name != "Aberto"
                else None
            )
            support_level = "N2" if status_name == "Escalado" else "N1"
            category_id = rng.choice(category_ids)

            title = (
                f"SD-DEMO-{number:04d} | {rng.choice(TITLES)}"
            )
            description = rng.choice(DESCRIPTIONS)

            cursor.execute(
                """
                INSERT INTO tickets (
                    title,
                    description,
                    requester_id,
                    assigned_to,
                    category_id,
                    priority_id,
                    status_id,
                    support_level,
                    created_at,
                    first_response_at,
                    resolved_at,
                    closed_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    title,
                    description,
                    requester_id,
                    assigned_to,
                    category_id,
                    priority_id,
                    status_ids[status_name],
                    support_level,
                    created_at,
                    first_response_at,
                    resolved_at,
                    closed_at,
                ),
            )

            ticket_id = cursor.lastrowid
            history_events = []

            if first_response_at is not None:
                history_events.append(
                    ("Aberto", "Em atendimento", first_response_at)
                )

            if status_name == "Aguardando usuário":
                history_events.append(
                    (
                        "Em atendimento",
                        "Aguardando usuário",
                        first_response_at + timedelta(minutes=15),
                    )
                )
            elif status_name == "Escalado":
                history_events.append(
                    (
                        "Em atendimento",
                        "Escalado",
                        first_response_at + timedelta(minutes=20),
                    )
                )
            elif status_name == "Resolvido":
                history_events.append(
                    (
                        "Em atendimento",
                        "Resolvido",
                        resolved_at,
                    )
                )
            elif status_name == "Fechado":
                history_events.extend([
                    (
                        "Em atendimento",
                        "Resolvido",
                        resolved_at,
                    ),
                    (
                        "Resolvido",
                        "Fechado",
                        closed_at,
                    ),
                ])
            elif status_name == "Cancelado":
                history_events.append(
                    (
                        "Aberto",
                        "Cancelado",
                        created_at + timedelta(minutes=10),
                    )
                )

            history_user_id = assigned_to or requester_id

            for old_status, new_status, changed_at in history_events:
                cursor.execute(
                    """
                    INSERT INTO ticket_history (
                        ticket_id,
                        changed_by,
                        field_name,
                        old_value,
                        new_value,
                        changed_at
                    )
                    VALUES (%s, %s, 'status', %s, %s, %s)
                    """,
                    (
                        ticket_id,
                        history_user_id,
                        old_status,
                        new_status,
                        changed_at,
                    ),
                )

            if status_name in {"Resolvido", "Fechado"} and rng.random() < 0.8:
                cursor.execute(
                    """
                    INSERT INTO satisfaction_surveys (
                        ticket_id,
                        rating,
                        comments
                    )
                    VALUES (%s, %s, %s)
                    """,
                    (
                        ticket_id,
                        rng.choices(
                            [1, 2, 3, 4, 5],
                            weights=[3, 7, 15, 35, 40],
                            k=1,
                        )[0],
                        "Avaliação fictícia para análise do projeto.",
                    ),
                )

        connection.commit()
        print(f"{TOTAL_TICKETS} chamados fictícios inseridos com sucesso.")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()