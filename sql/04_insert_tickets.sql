USE smartdesk;

INSERT INTO tickets (
    title,
    description,
    requester_id,
    assigned_to,
    category_id,
    priority_id,
    status_id,
    support_level
) VALUES
(
    'Pedidos pagos não aparecem no ERP',
    'A equipe identificou pedidos pagos na loja virtual que ainda não aparecem no ERP. O problema afeta o processamento dos pedidos.',
    (SELECT user_id FROM users
     WHERE email = 'camila.solicitante@example.com'),
    (SELECT user_id FROM users
     WHERE email = 'bruna.n1@example.com'),
    (SELECT category_id FROM categories
     WHERE category_name = 'Integração API'),
    (SELECT priority_id FROM priorities
     WHERE priority_name = 'Alta'),
    (SELECT status_id FROM ticket_status
     WHERE status_name = 'Em atendimento'),
    'N1'
),
(
    'Divergência de estoque entre sistemas',
    'A quantidade de alguns produtos no ERP está diferente da quantidade exibida na plataforma de vendas.',
    (SELECT user_id FROM users
     WHERE email = 'rafael.solicitante@example.com'),
    (SELECT user_id FROM users
     WHERE email = 'diego.n2@example.com'),
    (SELECT category_id FROM categories
     WHERE category_name = 'Estoque'),
    (SELECT priority_id FROM priorities
     WHERE priority_name = 'Média'),
    (SELECT status_id FROM ticket_status
     WHERE status_name = 'Escalado'),
    'N2'
),
(
    'Falha na emissão de notas fiscais',
    'Os pedidos são aprovados, mas a emissão de nota fiscal apresenta erro. A equipe de faturamento não consegue concluir o processo.',
    (SELECT user_id FROM users
     WHERE email = 'camila.solicitante@example.com'),
    (SELECT user_id FROM users
     WHERE email = 'diego.n2@example.com'),
    (SELECT category_id FROM categories
     WHERE category_name = 'Faturamento'),
    (SELECT priority_id FROM priorities
     WHERE priority_name = 'Crítica'),
    (SELECT status_id FROM ticket_status
     WHERE status_name = 'Aberto'),
    'N1'
),
(
    'Conexão instável no setor de logística',
    'Alguns computadores do setor de logística perdem conexão com os sistemas internos durante o expediente.',
    (SELECT user_id FROM users
     WHERE email = 'rafael.solicitante@example.com'),
    (SELECT user_id FROM users
     WHERE email = 'bruna.n1@example.com'),
    (SELECT category_id FROM categories
     WHERE category_name = 'Redes'),
    (SELECT priority_id FROM priorities
     WHERE priority_name = 'Baixa'),
    (SELECT status_id FROM ticket_status
     WHERE status_name = 'Aguardando usuário'),
    'N1'
),
(
    'Solicitação de acesso ao sistema de pedidos',
    'Uma pessoa recém-integrada à equipe precisa de acesso ao sistema de acompanhamento de pedidos.',
    (SELECT user_id FROM users
     WHERE email = 'camila.solicitante@example.com'),
    (SELECT user_id FROM users
     WHERE email = 'bruna.n1@example.com'),
    (SELECT category_id FROM categories
     WHERE category_name = 'Acesso'),
    (SELECT priority_id FROM priorities
     WHERE priority_name = 'Média'),
    (SELECT status_id FROM ticket_status
     WHERE status_name = 'Aberto'),
    'N1'
);

SELECT
    t.ticket_id,
    t.title,
    requester.full_name AS solicitante,
    analyst.full_name AS responsavel,
    c.category_name AS categoria,
    p.priority_name AS prioridade,
    s.status_name AS status,
    t.support_level AS nivel_suporte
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
ORDER BY t.ticket_id;