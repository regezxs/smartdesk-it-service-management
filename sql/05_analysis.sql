USE smartdesk;

-- 1. Visão geral dos chamados
SELECT
    COUNT(*) AS total_chamados,
    SUM(s.status_name NOT IN ('Fechado', 'Cancelado')) AS chamados_em_aberto,
    SUM(s.status_name = 'Resolvido') AS chamados_resolvidos,
    SUM(p.priority_name = 'Crítica') AS chamados_criticos
FROM tickets t
INNER JOIN ticket_status s
    ON t.status_id = s.status_id
INNER JOIN priorities p
    ON t.priority_id = p.priority_id;

-- 2. Chamados por status
SELECT
    s.status_name AS status,
    COUNT(*) AS quantidade
FROM tickets t
INNER JOIN ticket_status s
    ON t.status_id = s.status_id
GROUP BY s.status_name
ORDER BY quantidade DESC;

-- 3. Chamados por categoria e prioridade
SELECT
    c.category_name AS categoria,
    p.priority_name AS prioridade,
    COUNT(*) AS quantidade
FROM tickets t
INNER JOIN categories c
    ON t.category_id = c.category_id
INNER JOIN priorities p
    ON t.priority_id = p.priority_id
GROUP BY c.category_name, p.priority_name
ORDER BY quantidade DESC, c.category_name;

-- 4. Chamados atribuídos a cada analista
SELECT
    u.full_name AS analista,
    r.role_name AS perfil,
    COUNT(t.ticket_id) AS chamados_atribuidos
FROM users u
INNER JOIN roles r
    ON u.role_id = r.role_id
LEFT JOIN tickets t
    ON t.assigned_to = u.user_id
WHERE r.role_name IN ('Analista N1', 'Analista N2', 'Analista N3')
GROUP BY u.user_id, u.full_name, r.role_name
ORDER BY chamados_atribuidos DESC;