-- =====================================================
-- SMARTDESK - IT SERVICE MANAGEMENT
-- Author: Letícia Valentim Reges
-- Description: Initial database population
-- =====================================================

USE smartdesk;

START TRANSACTION;

-- 01. Departments
INSERT INTO departments (department_name) VALUES
('Tecnologia da Informação'),
('Financeiro'),
('Recursos Humanos'),
('Logística'),
('Comercial'),
('Atendimento ao Cliente'),
('Marketing'),
('Diretoria');

-- 02. Roles
INSERT INTO roles (role_name) VALUES
('Administrador'),
('Analista N1'),
('Analista N2'),
('Analista N3'),
('Solicitante'),
('Gestor');

-- 03. Categories
INSERT INTO categories (category_name, description) VALUES
('Hardware', 'Problemas com equipamentos físicos'),
('Software', 'Erros em programas e aplicações'),
('Redes', 'Problemas de conectividade'),
('ERP', 'Falhas no sistema de gestão empresarial'),
('Banco de Dados', 'Inconsistências e erros em dados'),
('E-commerce', 'Problemas na plataforma de vendas'),
('Integração API', 'Falhas de comunicação entre sistemas'),
('Faturamento', 'Problemas na emissão de notas fiscais'),
('Estoque', 'Divergências de quantidade de produtos'),
('Acesso', 'Problemas de autenticação e permissões');

-- 04. Priorities
INSERT INTO priorities (priority_name) VALUES
('Baixa'),
('Média'),
('Alta'),
('Crítica');

-- 05. Ticket Status
INSERT INTO ticket_status (status_name) VALUES
('Aberto'),
('Em atendimento'),
('Aguardando usuário'),
('Escalado'),
('Resolvido'),
('Fechado'),
('Cancelado');

-- 06. SLA Policies
-- Relaciona os prazos às prioridades pelo nome
INSERT INTO sla_policies (
    priority_id,
    response_time_minutes,
    resolution_time_minutes
)
SELECT
    priority_id,
    CASE priority_name
        WHEN 'Baixa' THEN 480
        WHEN 'Média' THEN 240
        WHEN 'Alta' THEN 60
        WHEN 'Crítica' THEN 15
    END,
    CASE priority_name
        WHEN 'Baixa' THEN 2880
        WHEN 'Média' THEN 1440
        WHEN 'Alta' THEN 480
        WHEN 'Crítica' THEN 240
    END
FROM priorities
WHERE priority_name IN ('Baixa', 'Média', 'Alta', 'Crítica');

COMMIT;

-- =====================================================
-- DATA VALIDATION
-- =====================================================

SELECT * FROM departments;
SELECT * FROM roles;
SELECT * FROM categories;
SELECT * FROM priorities;
SELECT * FROM ticket_status;
SELECT * FROM sla_policies;

-- Conferência dos prazos de SLA por prioridade
SELECT
    p.priority_name AS prioridade,
    s.response_time_minutes AS primeira_resposta_min,
    s.resolution_time_minutes AS resolucao_min
FROM sla_policies s
INNER JOIN priorities p
    ON s.priority_id = p.priority_id
ORDER BY s.resolution_time_minutes;