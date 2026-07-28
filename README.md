# Project Root

Este repositório contém um setup básico para um projeto RAG com serviços Docker para API, indexação e modelo.

## Como usar

1. Verifique se as pastas existem:
   - `./vault`
   - `./data/vectorstore`
   - `./data/logs`
   - `./data/models`

2. Coloque seus dados de entrada em `./vault`.
   - O serviço `indexer` usa `VAULT_PATH=/vault` para ler o conteúdo montado.

3. Ajuste o modelo em `./data/models` se for necessário.
   - O serviço `model` monta `./data/models` como `/data/models`.

4. Ligue os serviços com Docker Compose:

```bash
cd /home/felipe/project-root
docker compose up --build
```

5. A API ficará disponível em `http://localhost:8000`.
   - Atualmente o serviço `app/api/app/main.py` contém um endpoint de exemplo.

## Notas

- O `docker-compose.yml` já está ajustado para usar caminhos relativos ao diretório do projeto.
- Não há um arquivo `docker/.env.example` no repositório, então o serviço `model` usa apenas variáveis de ambiente definidas no Compose.
- Os scripts atuais são placeholders (`indexer.py`, `model_server.py`), então pode ser necessário implementar a lógica de indexação/modelo antes de usar em produção.
