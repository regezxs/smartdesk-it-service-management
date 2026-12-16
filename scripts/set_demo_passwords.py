from getpass import getpass
from pathlib import Path
import sys

from pwdlib import PasswordHash

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.database import get_connection


DEMO_USERS = [
    (1, "camila.solicitante@example.com"),
    (2, "rafael.solicitante@example.com"),
    (3, "bruna.n1@example.com"),
    (4, "diego.n2@example.com"),
    (5, "marina.n3@example.com"),
]

password_hasher = PasswordHash.recommended()


def main():
    passwords_to_update = []

    for user_id, email in DEMO_USERS:
        print(f"\nDefina a senha local para {email}.")
        password = getpass("Nova senha (mínimo de 12 caracteres): ")
        confirmation = getpass("Confirme a senha: ")

        if len(password) < 12:
            raise ValueError("A senha precisa ter pelo menos 12 caracteres.")

        if password != confirmation:
            raise ValueError("As senhas não conferem. Execute o script novamente.")

        passwords_to_update.append(
            (password_hasher.hash(password), user_id, email)
        )

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        for password_hash, user_id, email in passwords_to_update:
            cursor.execute(
                """
                UPDATE users
                SET password_hash = %s
                WHERE user_id = %s
                  AND email = %s
                  AND password_hash NOT LIKE '$argon2id$%'
                """,
                (password_hash, user_id, email),
            )

            if cursor.rowcount != 1:
                raise RuntimeError(
                    f"Não foi possível atualizar {email}. "
                    "Confira se o usuário existe e se o script já foi executado."
                )

        connection.commit()
        print("\nHashes de senha atualizados para os cinco usuários.")

    except Exception:
        if connection is not None:
            connection.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()