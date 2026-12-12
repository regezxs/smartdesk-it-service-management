USE smartdesk;

INSERT INTO users (
    full_name,
    email,
    password_hash,
    department_id,
    role_id
) VALUES
(
    'Camila Nogueira',
    'camila.solicitante@example.com',
    'SEED_ONLY_NO_LOGIN',
    (SELECT department_id FROM departments
     WHERE department_name = 'Atendimento ao Cliente'),
    (SELECT role_id FROM roles
     WHERE role_name = 'Solicitante')
),
(
    'Rafael Martins',
    'rafael.solicitante@example.com',
    'SEED_ONLY_NO_LOGIN',
    (SELECT department_id FROM departments
     WHERE department_name = 'Logística'),
    (SELECT role_id FROM roles
     WHERE role_name = 'Solicitante')
),
(
    'Bruna Costa',
    'bruna.n1@example.com',
    'SEED_ONLY_NO_LOGIN',
    (SELECT department_id FROM departments
     WHERE department_name = 'Tecnologia da Informação'),
    (SELECT role_id FROM roles
     WHERE role_name = 'Analista N1')
),
(
    'Diego Almeida',
    'diego.n2@example.com',
    'SEED_ONLY_NO_LOGIN',
    (SELECT department_id FROM departments
     WHERE department_name = 'Tecnologia da Informação'),
    (SELECT role_id FROM roles
     WHERE role_name = 'Analista N2')
),
(
    'Marina Ferreira',
    'marina.n3@example.com',
    'SEED_ONLY_NO_LOGIN',
    (SELECT department_id FROM departments
     WHERE department_name = 'Tecnologia da Informação'),
    (SELECT role_id FROM roles
     WHERE role_name = 'Analista N3')
);

SELECT
    u.user_id,
    u.full_name,
    u.email,
    d.department_name AS departamento,
    r.role_name AS perfil
FROM users u
INNER JOIN departments d
    ON u.department_id = d.department_id
INNER JOIN roles r
    ON u.role_id = r.role_id
ORDER BY u.user_id;