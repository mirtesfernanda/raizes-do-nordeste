# Revisão crítica

- Telas não fazem parte da trilha; o front-end deve seguir WCAG 2.1 AA e usar `message` e `details` dos erros.
- O monólito simplifica a operação, mas escala todos os módulos juntos.
- Há SQL na aplicação e nas rotas; repositórios com interfaces facilitariam trocar o banco.
- Pagamento simulado, com reconciliação manual; produção exigiria fila, webhook e estorno.
- Campanhas segmentadas e metas por unidade não têm endpoints.
- A carga é medida só em desenvolvimento.

## Referências
BRASIL. **Lei nº 13.709, de 14 de agosto de 2018**. Lei Geral de Proteção de Dados Pessoais (LGPD). Brasília, DF: Presidência da República, 2018.

FOWLER, M. **UML essencial**: um breve guia para linguagem padrão. 3. ed. Porto Alegre: Bookman, 2005.

LARMAN, C. **Utilizando UML e padrões**. 3. ed. Porto Alegre: Bookman, 2007.

PRESSMAN, R. S.; MAXIM, B. R. **Engenharia de software**: uma abordagem profissional. 9. ed. Porto Alegre: AMGH, 2021.

SOMMERVILLE, I. **Engenharia de software**. 10. ed. São Paulo: Pearson, 2018.
