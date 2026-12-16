from getpass import getpass

import mysql.connector
from pwdlib import PasswordHash

from backend.database import get_connection


def main():
    email = input("E-mail da conta: ").strip().lower()
    password = getpass("Nova senha (mínimo de 12 caracteres): ")
    confirmation = getpass("Confirme a nova senha: ")

    if len(password) < 12:
        raise ValueError("A senha precisa ter pelo menos 12 caracteres.")

    if password != confirmation:
        raise ValueError("As senhas não coincidem.")

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        password_hash = PasswordHash.recommended().hash(password)
        cursor.execute(
            """
            UPDATE users
            SET password_hash = %s
            WHERE email = %s AND is_active = TRUE
            """,
            (password_hash, email),
        )

        if cursor.rowcount != 1:
            connection.rollback()
            raise RuntimeError("Conta não encontrada ou inativa.")

        connection.commit()
        print("Senha atualizada com sucesso.")

    except mysql.connector.Error as error:
        if connection is not None:
            connection.rollback()
        raise RuntimeError("Não foi possível atualizar a senha no banco.") from error

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()