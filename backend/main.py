import os
from typing import Annotated

import mysql.connector
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from backend.database import get_connection
from backend.security import (
    create_access_token,
    get_current_user,
    get_user_by_email,
    require_roles,
    verify_password,
)


app = FastAPI(
    title="SmartDesk API",
    description="API para gerenciamento de chamados de TI",
    version="0.1.0",
)

frontend_origin = os.getenv("FRONTEND_ORIGIN")

allowed_origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
]

if frontend_origin:
    allowed_origins.append(frontend_origin.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "Authorization"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "Authorization"],
)


class TicketCreate(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    description: str = Field(min_length=10)
    category_id: int = Field(gt=0)
    priority_id: int = Field(gt=0)


class TicketStatusUpdate(BaseModel):
    status_id: int = Field(gt=0)


class TicketAssignment(BaseModel):
    analyst_id: int = Field(gt=0)


class AccessToken(BaseModel):
    access_token: str
    token_type: str


TICKET_SELECT = """
    SELECT
        t.ticket_id,
        t.title,
        t.description,
        requester.full_name AS requester,
        analyst.full_name AS assigned_to,
        c.category_name AS category,
        p.priority_name AS priority,
        s.status_name AS status,
        t.support_level,
        t.created_at,
        t.first_response_at,
        t.resolved_at,
        t.closed_at
    FROM tickets t
    INNER JOIN users requester
        ON t.requester_id = requester.user_id
    LEFT JOIN users analyst
        ON t.assigned_to = analyst.user_id
    INNER JOIN categories c
        ON t.category_id = c.category_id
    INNER JOIN priorities p
        ON t.priority_id = p.priority_id
    INNER JOIN ticket_status s
        ON t.status_id = s.status_id
"""


def close_database_resources(cursor, connection):
    if cursor is not None:
        cursor.close()

    if connection is not None and connection.is_connected():
        connection.close()


def ensure_ticket_access(cursor, ticket_id: int, current_user: dict):
    cursor.execute(
        "SELECT requester_id FROM tickets WHERE ticket_id = %s",
        (ticket_id,),
    )
    ticket = cursor.fetchone()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Chamado não encontrado.",
        )

    is_requester = current_user["role"] == "Solicitante"
    is_owner = ticket["requester_id"] == current_user["user_id"]

    if is_requester and not is_owner:
        raise HTTPException(
            status_code=404,
            detail="Chamado não encontrado.",
        )


@app.get("/")
def home():
    return {"message": "SmartDesk API está funcionando"}


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/users/me")
def read_my_profile(
    current_user: Annotated[dict, Depends(get_current_user)],
):
    return {
        "user_id": current_user["user_id"],
        "full_name": current_user["full_name"],
        "email": current_user["email"],
        "role_name": current_user["role"],
    }

@app.post("/token", response_model=AccessToken)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
):
    user = get_user_by_email(form_data.username)

    if (
        user is None
        or not user["is_active"]
        or not verify_password(
            form_data.password,
            user["password_hash"],
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return AccessToken(
        access_token=create_access_token(user["user_id"]),
        token_type="bearer",
    )


@app.get("/tickets")
def list_tickets(
    current_user: Annotated[dict, Depends(get_current_user)],
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = TICKET_SELECT
        parameters = ()

        if current_user["role"] == "Solicitante":
            query += " WHERE t.requester_id = %s"
            parameters = (current_user["user_id"],)

        query += " ORDER BY t.ticket_id"

        cursor.execute(query, parameters)
        tickets = cursor.fetchall()

        return {
            "total": len(tickets),
            "tickets": tickets,
        }

    except mysql.connector.Error as error:
        raise HTTPException(
            status_code=500,
            detail="Não foi possível consultar os chamados no banco de dados.",
        ) from error

    finally:
        close_database_resources(cursor, connection)


@app.get("/tickets/{ticket_id}")
def get_ticket(
    ticket_id: int,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_ticket_access(cursor, ticket_id, current_user)

        cursor.execute(
            TICKET_SELECT + " WHERE t.ticket_id = %s",
            (ticket_id,),
        )
        ticket = cursor.fetchone()
        return ticket

    except mysql.connector.Error as error:
        raise HTTPException(
            status_code=500,
            detail="Não foi possível consultar o chamado no banco de dados.",
        ) from error

    finally:
        close_database_resources(cursor, connection)


@app.get("/tickets/{ticket_id}/history")
def list_ticket_history(
    ticket_id: int,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_ticket_access(cursor, ticket_id, current_user)

        cursor.execute(
            """
            SELECT
                h.history_id,
                h.field_name,
                h.old_value,
                h.new_value,
                h.changed_at,
                u.full_name AS changed_by
            FROM ticket_history h
            INNER JOIN users u
                ON h.changed_by = u.user_id
            WHERE h.ticket_id = %s
            ORDER BY h.changed_at DESC, h.history_id DESC
            """,
            (ticket_id,),
        )

        history = cursor.fetchall()

        return {
            "ticket_id": ticket_id,
            "total": len(history),
            "history": history,
        }

    except mysql.connector.Error as error:
        raise HTTPException(
            status_code=500,
            detail="Não foi possível consultar o histórico do chamado.",
        ) from error

    finally:
        close_database_resources(cursor, connection)


@app.post("/tickets", status_code=201)
def create_ticket(
    ticket: TicketCreate,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO tickets (
                title,
                description,
                requester_id,
                category_id,
                priority_id,
                status_id,
                support_level
            )
            VALUES (
                %s, %s, %s, %s, %s,
                (
                    SELECT status_id
                    FROM ticket_status
                    WHERE status_name = 'Aberto'
                ),
                'N1'
            )
            """,
            (
                ticket.title,
                ticket.description,
                current_user["user_id"],
                ticket.category_id,
                ticket.priority_id,
            ),
        )

        ticket_id = cursor.lastrowid
        connection.commit()

        return {
            "message": "Chamado criado com sucesso.",
            "ticket_id": ticket_id,
        }

    except mysql.connector.Error as error:
        if connection is not None:
            connection.rollback()

        raise HTTPException(
            status_code=400,
            detail="Não foi possível criar o chamado. Confira os dados informados.",
        ) from error

    finally:
        close_database_resources(cursor, connection)


@app.patch("/tickets/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    update: TicketStatusUpdate,
    current_user: Annotated[
        dict,
        Depends(
            require_roles(
                "Administrador",
                "Gestor",
                "Analista N1",
                "Analista N2",
                "Analista N3",
            )
        ),
    ],
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT s.status_name
            FROM tickets t
            INNER JOIN ticket_status s
                ON t.status_id = s.status_id
            WHERE t.ticket_id = %s
            """,
            (ticket_id,),
        )
        current_ticket = cursor.fetchone()

        if current_ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Chamado não encontrado.",
            )

        cursor.execute(
            """
            SELECT status_name
            FROM ticket_status
            WHERE status_id = %s
            """,
            (update.status_id,),
        )
        new_status = cursor.fetchone()

        if new_status is None:
            raise HTTPException(
                status_code=404,
                detail="Status não encontrado.",
            )

        old_status_name = current_ticket["status_name"]
        new_status_name = new_status["status_name"]

        if old_status_name == new_status_name:
            return {
                "message": "O chamado já está com esse status.",
                "ticket_id": ticket_id,
                "status": new_status_name,
            }

        active_statuses = {
            "Aberto",
            "Em atendimento",
            "Aguardando usuário",
            "Escalado",
        }

        if new_status_name == "Em atendimento":
            cursor.execute(
                """
                UPDATE tickets
                SET
                    status_id = %s,
                    first_response_at = COALESCE(
                        first_response_at,
                        CURRENT_TIMESTAMP
                    ),
                    resolved_at = NULL,
                    closed_at = NULL
                WHERE ticket_id = %s
                """,
                (update.status_id, ticket_id),
            )

        elif new_status_name == "Resolvido":
            cursor.execute(
                """
                UPDATE tickets
                SET
                    status_id = %s,
                    resolved_at = CURRENT_TIMESTAMP,
                    closed_at = NULL
                WHERE ticket_id = %s
                """,
                (update.status_id, ticket_id),
            )

        elif new_status_name == "Fechado":
            cursor.execute(
                """
                UPDATE tickets
                SET
                    status_id = %s,
                    closed_at = CURRENT_TIMESTAMP
                WHERE ticket_id = %s
                """,
                (update.status_id, ticket_id),
            )

        elif new_status_name in active_statuses:
            cursor.execute(
                """
                UPDATE tickets
                SET
                    status_id = %s,
                    resolved_at = NULL,
                    closed_at = NULL
                WHERE ticket_id = %s
                """,
                (update.status_id, ticket_id),
            )

        else:
            cursor.execute(
                """
                UPDATE tickets
                SET status_id = %s
                WHERE ticket_id = %s
                """,
                (update.status_id, ticket_id),
            )

        cursor.execute(
            """
            INSERT INTO ticket_history (
                ticket_id,
                changed_by,
                field_name,
                old_value,
                new_value
            )
            VALUES (%s, %s, 'status', %s, %s)
            """,
            (
                ticket_id,
                current_user["user_id"],
                old_status_name,
                new_status_name,
            ),
        )

        connection.commit()

        return {
            "message": "Status do chamado atualizado.",
            "ticket_id": ticket_id,
            "old_status": old_status_name,
            "new_status": new_status_name,
        }

    except mysql.connector.Error as error:
        if connection is not None:
            connection.rollback()

        raise HTTPException(
            status_code=400,
            detail="Não foi possível atualizar o status.",
        ) from error

    finally:
        close_database_resources(cursor, connection)


@app.patch("/tickets/{ticket_id}/assignment")
def assign_ticket(
    ticket_id: int,
    assignment: TicketAssignment,
    current_user: Annotated[
        dict,
        Depends(
            require_roles(
                "Administrador",
                "Gestor",
                "Analista N1",
                "Analista N2",
                "Analista N3",
            )
        ),
    ],
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT t.assigned_to, u.full_name AS old_assignee
            FROM tickets t
            LEFT JOIN users u
                ON t.assigned_to = u.user_id
            WHERE t.ticket_id = %s
            """,
            (ticket_id,),
        )
        ticket = cursor.fetchone()

        if ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Chamado não encontrado.",
            )

        cursor.execute(
            """
            SELECT u.full_name
            FROM users u
            INNER JOIN roles r
                ON u.role_id = r.role_id
            WHERE u.user_id = %s
              AND u.is_active = TRUE
              AND r.role_name IN ('Analista N1', 'Analista N2', 'Analista N3')
            """,
            (assignment.analyst_id,),
        )
        analyst = cursor.fetchone()

        if analyst is None:
            raise HTTPException(
                status_code=404,
                detail="Analista ativo não encontrado.",
            )

        if ticket["assigned_to"] == assignment.analyst_id:
            return {
                "message": "O chamado já está atribuído a esse analista.",
                "ticket_id": ticket_id,
                "assigned_to": analyst["full_name"],
            }

        old_assignee = ticket["old_assignee"] or "Não atribuído"
        new_assignee = analyst["full_name"]

        cursor.execute(
            "UPDATE tickets SET assigned_to = %s WHERE ticket_id = %s",
            (assignment.analyst_id, ticket_id),
        )

        cursor.execute(
            """
            INSERT INTO ticket_history (
                ticket_id,
                changed_by,
                field_name,
                old_value,
                new_value
            )
            VALUES (%s, %s, 'assigned_to', %s, %s)
            """,
            (
                ticket_id,
                current_user["user_id"],
                old_assignee,
                new_assignee,
            ),
        )

        connection.commit()

        return {
            "message": "Chamado atribuído com sucesso.",
            "ticket_id": ticket_id,
            "old_assignee": old_assignee,
            "assigned_to": new_assignee,
        }

    except mysql.connector.Error as error:
        if connection is not None:
            connection.rollback()

        raise HTTPException(
            status_code=400,
            detail="Não foi possível atribuir o chamado.",
        ) from error

    finally:
        close_database_resources(cursor, connection)
