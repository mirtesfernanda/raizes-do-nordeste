# LGPD, privacidade e segurança

| Dado | Finalidade | Base legal (art. 7º) | Retenção proposta |
|--|--|--|--|
| Nome e e-mail | Conta e identificação | Execução de contrato (V) | Até pedido de exclusão |
| Senha (hash scrypt) | Autenticação | Execução de contrato (V) | Até pedido de exclusão |
| Histórico de pedidos | Venda e obrigações fiscais | Obrigação legal (II) | Sem identificação após anonimizar |
| Pontos | Programa de fidelidade | Consentimento (I) | Até revogação do uso ou exclusão da conta |
| Registros de auditoria | Segurança e rastreabilidade | Legítimo interesse (IX) | Prazo a definir pelo controlador |

- **Consentimento:** tabela própria, com finalidade, data de concessão e de revogação.
- **Controles:** token JWT de 1 hora, autorização por perfil e unidade, respostas sem hash de senha e auditoria imutável.
- **Acessos sensíveis:** consulta aos próprios dados e listagem de usuários geram registro.
- **Minimização:** o cadastro não pede CPF, endereço nem telefone.

As bases legais e os prazos são uma proposta acadêmica e precisariam de validação jurídica.
