# SmartDesk

**Gestão de incidentes de TI para e-commerce** · Em planejamento

Um pedido aparece como pago na loja, mas não chega ao ERP. Como descobrir se a falha afeta outros clientes? O SmartDesk vai reunir o relato, as evidências e o histórico do atendimento em um único chamado.

## Primeiro cenário de atendimento

1. A operação informa o pedido fictício `PED-1042`, o horário e o impacto no faturamento.
2. O N1 compara os registros da loja e do ERP, verifica pedidos do mesmo período e documenta o que encontrou.
3. Se a causa continuar incerta, o N2 recebe o histórico, as evidências sem dados pessoais e uma hipótese para testar.
4. O analista confirma a integração do pedido, registra a solução e encerra o chamado.

[Ver requisitos e critérios de aceite](requisitos.md)

## Plano de desenvolvimento

- [x] Definir o primeiro cenário e organizar o repositório
- [ ] Modelar chamados, usuários e histórico no MySQL
- [ ] Implementar e testar a API REST com Python e FastAPI
- [ ] Criar a interface em HTML, CSS e JavaScript
- [ ] Medir tempo de resolução, cumprimento de SLA e chamados em aberto no Power BI

## Estrutura planejada

| Pasta | Finalidade |
| --- | --- |
| backend | API e regras de atendimento |
| frontend | Abertura e acompanhamento de chamados |
| sql | Esquema e dados fictícios |
| tests | Testes automatizados |
| dashboard | Relatórios e indicadores |


Esta versão contém a documentação e a configuração do Git. A aplicação ainda não está disponível para execução.
