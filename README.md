# Agent Swarm Orchestrator

Um framework baseado em LangGraph para orquestrar swarms de múltiplos agentes usando o padrão supervisor-worker com fan-out dinâmico via `Send`, memória em múltiplas camadas (estado compartilhado, vetorial, relacional) e gerenciamento do ciclo de vida dos agentes.

## Por que Agent Swarms

Arquiteturas de agente único atingem um limite quando tarefas exigem processamento paralelo, especialização de domínio ou refinamento iterativo através de múltiplas perspectivas. Um swarm resolve essas limitações:

- **Tarefas complexas demais para um único agente**: Analisar um relatório trimestral pode exigir um pesquisador para coletar dados, um escritor para redigir a narrativa e um revisor para verificar a precisão. Um único agente fazendo os três produz resultados piores do que agentes especializados colaborando.
- **Processamento paralelo**: A primitiva `Send` do LangGraph despacha tarefas para múltiplos workers simultaneamente. Um supervisor que identifica cinco subtarefas independentes pode fazer fan-out para cinco workers em um único passo do grafo, em vez de processá-las sequencialmente.
- **Especialização via system prompts e ferramentas**: Cada worker agent tem seu próprio system prompt e conjunto de ferramentas. Um agente "pesquisador" tem acesso a ferramentas de busca e um prompt orientado a pesquisa; um agente "escritor" tem ferramentas diferentes e um prompt orientado a escrita. Isso espelha como equipes humanas dividem o trabalho.

## Arquitetura

```
User Task --> Supervisor --> Send(worker_a) --> Worker A --> Aggregator --> Loop/END
                         --> Send(worker_b) --> Worker B ------^
                         --> Send(worker_n) --> Worker N ------^
```

```mermaid
graph TD
    A[User Task] --> B[Supervisor Node]
    B -->|Send fan-out| C[Worker A]
    B -->|Send fan-out| D[Worker B]
    B -->|Send fan-out| E[Worker N]
    C --> F[Aggregator]
    D --> F
    E --> F
    F -->|Continue?| B
    F -->|Done| G[Result]

    subgraph Memory
        H[Shared State - In-Memory Dict]
        I[Vector Store - ChromaDB]
        J[Relational - SQLite/SQLAlchemy]
    end

    C -.-> Memory
    D -.-> Memory
    E -.-> Memory
```

## Decisões de Arquitetura

### Por que LangGraph Send em vez de Threading Manual

`threading` ou `asyncio.gather` do Python podem paralelizar trabalho, mas operam fora do gerenciamento de estado do grafo. Tarefas despachadas via threads não participam de checkpointing, não podem ser roteadas condicionalmente e exigem merge de estado manual. A primitiva `Send` do LangGraph cria branches paralelas dentro do próprio grafo -- cada branch recebe sua própria cópia de estado, executa como um nó de grafo adequado, e sua saída é mesclada de volta através do aggregator. Isso significa que a execução paralela ganha checkpointing, logging e roteamento condicional gratuitamente.

### Por que o Padrão Supervisor

O padrão supervisor-worker centraliza a decomposição de tarefas e o roteamento em um único nó. O supervisor inspeciona a tarefa recebida, decide quais workers despachar e cria atribuições de tarefas. Isso é preferível a uma arquitetura peer-to-peer plana porque: (1) o supervisor tem uma visão global dos workers disponíveis e suas capacidades, (2) a lógica de atribuição de tarefas fica em um único lugar em vez de ser distribuída entre os agentes, e (3) o supervisor pode implementar lógica de retry redespachando tarefas que falharam em iterações subsequentes.

### Por que Camadas de Memória Separadas (Estado Compartilhado, Vetorial, Relacional)

Cada camada de memória atende a um padrão de acesso diferente:

- **Estado Compartilhado** (`SharedStateManager`): Dicionário em memória para dados de coordenação de curta duração entre agentes dentro de uma única execução. Leituras/escritas rápidas, perdidos ao reiniciar. Usado para passar resultados intermediários entre nós.
- **Vector Store** (`VectorMemory` via ChromaDB): Busca semântica sobre texto não estruturado. Workers armazenam suas saídas como embeddings; outros workers podem buscar resultados passados semanticamente similares. Útil para retrieval-augmented generation dentro do swarm.
- **Relacional** (`RelationalMemory` via SQLAlchemy/SQLite): Armazenamento estruturado para resultados de tarefas com timestamps e atribuição de agente. Suporta consultas como "mostrar todos os resultados do agente X na última hora". Sobrevive a reinicializações.

Essa abordagem de três camadas evita forçar todos os dados através de uma única abstração. Dados de coordenação permanecem rápidos e efêmeros; conhecimento pesquisável vai para o vector store; histórico auditável vai para o armazenamento relacional.

## Padrões de Design

### Fan-Out Dinâmico com Send

A função `route_tasks` em `supervisor.py` inspeciona a lista de tarefas do estado e cria um objeto `Send` para cada tarefa, direcionando-o ao nó worker atribuído. O LangGraph executa todos os alvos `Send` em paralelo. O utilitário `fan_out` em `dynamic.py` fornece o mesmo padrão com filtragem explícita de workers. Isso substitui paralelismo manual por concorrência nativa do grafo.

### Padrão Supervisor-Worker

O nó supervisor (`create_supervisor_node`) analisa mensagens, cria atribuições de tarefas e incrementa o contador de iterações. Workers (`create_worker_node`) processam sua tarefa atribuída e retornam resultados. O aggregator (`aggregate_results`) mescla as saídas dos workers e decide se deve continuar (redirecionar de volta ao supervisor) ou finalizar. Esse loop continua até atingir o máximo de iterações ou um status terminal.

### Arquitetura de Memória em Múltiplas Camadas

Workers podem ler e escrever em todas as três camadas de memória durante a execução. O shared state manager fornece acesso chave-valor síncrono para coordenação dentro da execução. O vector store habilita recuperação semântica de saídas passadas. O armazenamento relacional fornece consultas estruturadas e persistência. Cada camada é instanciada e injetada independentemente -- sem acoplamento entre elas.

## Trade-offs

- **Fan-out com Send é limitado por `MAX_WORKERS`**: As configurações limitam o número de workers concorrentes. Se um supervisor criar mais tarefas do que `MAX_WORKERS`, as tarefas excedentes precisam ser enfileiradas (não implementado atualmente) ou o supervisor precisa agrupá-las em lotes através de iterações. Não há mecanismo de backpressure.
- **Message bus em memória não escala**: O `MessageBus` é um sistema pub/sub de processo único baseado em listas Python. Não consegue fazer broadcast entre múltiplos processos ou máquinas. Um deployment em produção substituiria isso por Redis Pub/Sub ou um message broker como RabbitMQ.
- **Supervisor é um ponto único de controle**: Toda decomposição de tarefas e roteamento passa por um único nó supervisor. Se a lógica do supervisor for falha, todo o swarm se comporta incorretamente. Não há mecanismo de consenso ou failover multi-supervisor. Para cargas de trabalho críticas, a lógica do supervisor precisa de testes extensivos e possivelmente supervisão human-in-the-loop.
- **Checkpointer MemorySaver perde estado ao reiniciar**: Assim como o workflow engine, o checkpointer padrão é em memória. Execuções de swarm de longa duração devem usar um checkpointer persistente.
- **Sem registro dinâmico de workers em runtime**: Workers são definidos no momento de construção do grafo. Adicionar um novo tipo de worker requer reconstruir o grafo. Hot-plugging de workers durante a execução não é suportado.

## O que Aprendi

- **LangGraph `Send` para paralelismo dinâmico**: `Send` não é apenas açúcar sintático para `asyncio.gather`. Ele cria branches paralelas na topologia do grafo em tempo de execução. Cada branch é um nó de grafo completo com seu próprio estado, checkpointing e ciclo de vida. O insight chave é que o número de branches paralelas pode variar por execução -- é determinado pelo valor de retorno da função de roteamento, não pela definição do grafo.
- **Combinando múltiplos backends de memória**: Diferentes necessidades de memória demandam diferentes engines de armazenamento. Tentar forçar busca vetorial no SQLite ou consultas estruturadas no ChromaDB leva a abstrações desajeitadas. Mantê-los separados e deixar os nós escolherem qual consultar produz código mais limpo e melhor performance.
- **Gerenciamento do ciclo de vida de agentes**: Rastrear quais agentes estão ativos, saudáveis e disponíveis é uma preocupação separada da execução do grafo. O dataclass `AgentLifecycle` fornece um registro que pode ser consultado antes de despachar tarefas. Em um sistema de produção, isso se integraria com health checks e auto-scaling.
- **A etapa de agregação é crítica**: Sem um aggregator adequado, resultados de workers paralelos chegam como atualizações de estado separadas que sobrescrevem umas às outras. A função `aggregate_results` mescla resultados explicitamente e computa um status resumido. Errar nisso causa perda silenciosa de dados quando workers executam em paralelo.
- **Limites de iteração do supervisor previnem loops infinitos**: Sem uma verificação de máximo de iterações, um supervisor que sempre redespacha cria um loop infinito. A função `_should_continue` verifica tanto o contador de iterações quanto o campo de status para decidir se deve iterar ou terminar.

## Início Rápido

### Instalação

```bash
uv sync --dev
```

### Executar o Servidor da API

```bash
uv run uvicorn src.api.routes:create_app --factory --reload
```

### Uso da CLI

```bash
uv run swarm run --task "Analyze the quarterly report"
uv run swarm status
uv run swarm agents
```

### Docker

```bash
cp .env.example .env
# Edit .env with your API keys
docker compose up -d
```

## Endpoints da API

| Método | Caminho         | Descrição                |
|--------|-----------------|--------------------------|
| POST   | `/tasks`        | Submeter uma tarefa      |
| GET    | `/swarm/status` | Obter status do swarm    |
| GET    | `/health`       | Verificação de saúde     |

## Desenvolvimento

```bash
# Lint and format
uv run ruff check --fix .
uv run ruff format .

# Type checking
uv run mypy src/

# Tests with coverage
uv run pytest --cov=src --cov-report=term-missing -v
```

## Estrutura do Projeto

```
src/
  config.py              # Pydantic settings (env vars, defaults)
  cli.py                 # Typer CLI (run, status, agents commands)
  core/
    agent_node.py        # Worker node factory
    supervisor.py        # Supervisor node + route_tasks fan-out
    lifecycle.py         # Agent lifecycle management (register/deregister/health)
  swarm/
    graph.py             # LangGraph graph builder (StateGraph assembly)
    state.py             # SwarmState TypedDict with add_messages reducer
    dynamic.py           # Fan-out and aggregation utilities
  memory/
    shared_state.py      # In-memory key-value shared state
    vector_store.py      # ChromaDB vector memory for semantic search
    relational.py        # SQLAlchemy/SQLite relational memory
  comms/
    message_bus.py       # In-memory pub/sub message bus
  tools/
    registry.py          # Tool registry for agent capabilities
  api/
    routes.py            # FastAPI endpoints
    models.py            # Pydantic request/response models
  metrics/
    tracker.py           # Performance tracker (per-agent metric stats)
```

## Licença

MIT
