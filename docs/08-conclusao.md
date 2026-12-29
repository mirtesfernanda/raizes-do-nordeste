# Conclusão

Foi implementado o fluxo pedido, pagamento simulado e status, com persistência, JWT, perfis, estoque por unidade, fidelidade, auditoria e anonimização. Campanhas segmentadas, metas, estorno e reconciliação automática ficaram como proposta, pois a prioridade foi fechar o fluxo crítico.

Os casos de uso correspondem aos recursos da API; o DER às migrações; e as classes de domínio às regras de transição, preço e disponibilidade. O pagamento tem três respostas (aprovado, negado e sem resposta), e todas as falhas seguem um único formato de erro. Os cuidados de LGPD incluem minimização, consentimento revogável e hash de senha. Os cenários T01 a T14 e os testes automatizados verificam esse comportamento, conforme as evidências apresentadas.

No teste de carga local (100 usuários simultâneos e 1.000 requisições), não houve erros, com 44 requisições por segundo e p95 de 5.692 ms, acima da meta de 500 ms; portanto, o RNF01 não foi atendido. A medição usou ambiente local, com gerador de carga, API e banco na mesma máquina. Entre as hipóteses, ainda não verificadas, estão a disputa pela mesma linha de estoque, as várias transações por pedido e o uso de apenas dois processos na API. Como próximos passos, propõe-se medir cada rota separadamente, distribuir os pedidos entre produtos e repetir o teste em infraestrutura dedicada.
