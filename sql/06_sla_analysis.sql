USE smartdesk;

SELECT
    p.priority_name AS prioridade,
    COUNT(t.ticket_id) AS total_chamados,
    SUM(t.first_response_at IS NOT NULL) AS chamados_com_resposta,
    ROUND(
        100 * SUM(
            t.first_response_at IS NOT NULL
            AND TIMESTAMPDIFF(MINUTE, t.created_at, t.first_response_at)
                <= sla.response_time_minutes
        ) / NULLIF(SUM(t.first_response_at IS NOT NULL), 0),
        1
    ) AS percentual_resposta_dentro_sla,
    SUM(t.resolved_at IS NOT NULL) AS chamados_resolvidos,
    ROUND(
        100 * SUM(
            t.resolved_at IS NOT NULL
            AND TIMESTAMPDIFF(MINUTE, t.created_at, t.resolved_at)
                <= sla.resolution_time_minutes
        ) / NULLIF(SUM(t.resolved_at IS NOT NULL), 0),
        1
    ) AS percentual_resolucao_dentro_sla
FROM tickets t
INNER JOIN priorities p
    ON t.priority_id = p.priority_id
INNER JOIN sla_policies sla
    ON t.priority_id = sla.priority_id
WHERE t.title LIKE 'SD-DEMO-%'
GROUP BY p.priority_name
ORDER BY MIN(sla.resolution_time_minutes);