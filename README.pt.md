# Micro Service Document

Este é um microsserviço para processamento de documentos, desenvolvido em Python utilizando Clean Architecture. O serviço consome mensagens de uma fila RabbitMQ, processa documentos e os armazena em um banco de dados PostgreSQL/MongoDB.

## Arquitetura

O projeto segue os princípios da Clean Architecture, com separação clara de responsabilidades:

- **Entidades (Models)**: Representam os dados do domínio (Document).
- **Casos de Uso (Services)**: Contêm a lógica de negócio (DocumentService).
- **Adaptadores (Repositories)**: Abstraem o acesso aos dados (PostgresDBRepository, MongoDBRepository).
- **Frameworks (Connections)**: Interfaces com sistemas externos (RabbitMQ, PostgreSQL, MongoDB).

## Tecnologias Utilizadas

- **Python 3.13+**
- **SQLAlchemy** para ORM
- **Pika** para RabbitMQ
- **PyMongo** para MongoDB
- **Alembic** para migrações de banco
- **Poetry** para gerenciamento de dependências
- **Docker** para containerização

## Pré-requisitos

- Docker e Docker Compose
- Python 3.13+
- Poetry

## Instalação e Configuração

1. **Clone o repositório e navegue para o diretório:**
   ```bash
   git clone <url-do-repositorio>
   cd micro-document
   ```

2. **Instale as dependências com Poetry:**
   ```bash
   poetry install
   ```

3. **Configure as variáveis de ambiente:**
   Copie o arquivo `.env` e ajuste as configurações conforme necessário.

4. **Inicie os serviços externos com Docker Compose:**
   ```bash
   docker-compose up -d
   ```
   Isso iniciará:
   - PostgreSQL na porta 5433
   - MongoDB na porta 27017
   - RabbitMQ na porta 5672 (gerenciamento em 15672)
   - Redis na porta 6379

5. **Execute as migrações do banco de dados:**
   ```bash
   poetry run alembic upgrade head
   ```

## Como Usar

### 1. Iniciar o Consumidor

Para iniciar o microsserviço e começar a consumir mensagens da fila RabbitMQ:

```bash
poetry run python main.py
```

O serviço ficará escutando a fila `document_queue` e processará automaticamente as mensagens recebidas.

### 2. Enviar Mensagens de Teste

Para gerar e enviar mensagens de teste para a fila:

```bash
poetry run python generete_data.py
```

Este script gera 100.000 mensagens de exemplo com dados de documentos (farms, slaughterhouses, etc.) e as publica na fila.

### 3. Estrutura da Mensagem

As mensagens devem ser enviadas em formato JSON seguindo o padrão IPE (do projeto [https://github.com/kennedyarantes/ipe](https://github.com/kennedyarantes/ipe)). Exemplo de estrutura:

```json
{
  "version": "2.0",
  "type": "document",
  "status": "active",
  "validity": "invalid",
  "content": ["Farm ABC", "Slaughterhouse XYZ", "2023-05-15T10:30:00Z"],
  "signature": "QmFzZTY0U2lnbmF0dXJl",
  "created_at": "2023-05-15T10:30:00Z",
  "hash": "uuid-string",
  "url_validation": "https://validation.micro.org/doc/uuid",
  "pass_key": "ATA",
  "modified_at": "2023-05-15T11:00:00Z",
  "modified_by": "Inspector-1234"
}
```

### 4. Validação e Processamento

- O serviço valida a assinatura da mensagem (atualmente sempre retorna `true`).
- Se válida, o documento é inserido no banco PostgreSQL/MongoDb.
- Logs são gerados para acompanhar o processamento.

### 5. Monitoramento

- **RabbitMQ Management**: Acesse `http://localhost:15672` (usuário: guest, senha: guest) para monitorar filas e mensagens.
- **Logs**: O serviço gera logs detalhados no console durante o processamento.

## Desenvolvimento


### Adicionar Novas Dependências

```bash
poetry add <pacote>
```

### Criar Nova Migração

```bash
poetry run alembic revision --autogenerate -m "Descrição da migração"
```

## Estrutura do Projeto

```
micro-document/
├── connection/          # Conexões com sistemas externos
├── consumer/            # Consumidores de mensagens
├── models/              # Modelos de dados (Entidades)
├── repositories/        # Repositórios de dados (Adaptadores)
├── services/            # Serviços de negócio (Casos de Uso)
├── migrations/          # Migrações do banco
├── main.py              # Ponto de entrada
├── generete_data.py     # Script para gerar dados de teste
├── docker-compose.yml   # Configuração Docker
├── pyproject.toml       # Dependências e configuração Poetry
└── README.md
```

## Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.
