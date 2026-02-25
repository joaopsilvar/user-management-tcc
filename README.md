# User Management — TCC (PUC-RS — Pós Desenvolvimento Full Stack)

Este repositório contém o projeto do Trabalho de Conclusão de Curso (TCC) para a pós-graduação em Desenvolvimento Full Stack da PUC-RS. O objetivo principal deste trabalho foi projetar e implementar uma arquitetura de backend serverless usando AWS Lambda para expor uma API de gerenciamento de usuários e tasks, além de um frontend simples para testar e interagir com a API.

Resumo rápido
- Tipo do projeto: API backend serverless + frontend estático mínimo para testes.
- Contexto: arquitetura serverless (AWS Lambda) responsável por receber requisições HTTP da API.
- Observação: o frontend foi criado apenas para testes locais; não há deploy do frontend.

Arquitetura e tecnologias
- Backend: Python, Beanie (MongoDB), Pydantic, AWS Lambda Powertools. A API é construída como um handler de Lambda (ApiGatewayResolver) e expõe rotas para `users`, `tasks` e `home`.
- Banco de dados: MongoDB (configurado via variáveis de ambiente no `backend`).
- Frontend: HTML, CSS e JavaScript puro (arquivo `frontend/index.html` e `frontend/app.js`) — interface mínima para criar/listar/editar/excluir usuários e tasks.
- Infra (configuração local / deploy): existem arquivos de exemplo e template em `aws/` (por exemplo `config-example.toml` e `template.yml`) para apoio a testes locais com AWS SAM ou ferramentas similares.