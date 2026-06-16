# Economics Assistant

Repositório de **agents de economia e finanças** construídos com [smolagents](https://huggingface.co/docs/smolagents/index) (Hugging Face). Cada agent tem um domínio específico — controle financeiro pessoal, leitura de relatórios gerenciais, análise fundamentalista — e compartilha ferramentas e infraestrutura comum. A visão de longo prazo é evoluir para um **sistema multi-agent** orquestrado, capaz de combinar especialistas em tarefas complexas de economia e investimentos.

## Visão

| Fase | Objetivo |
| --- | --- |
| **Agora** | Agents isolados, cada um com tools e prompts focados em um problema |
| **Próximo** | Biblioteca compartilhada de tools (APIs, parsers de documentos, cálculos) |
| **Futuro** | Orquestração multi-agent: agents delegam subtarefas entre si (ex.: leitor de relatório → analista fundamentalista → resumo executivo) |

## Agents planejados

| Agent | Responsabilidade | Status |
| --- | --- | --- |
| **Personal Finance** | Controle de gastos, orçamento, categorização e insights sobre finanças pessoais | Implementado |
| **Report Reader** | Leitura e extração estruturada de relatórios gerenciais (PDF, HTML, planilhas) | Planejado |
| **Fundamental Analysis** | Análise de dados fundamentalistas (P/L, ROE, DY, balanços) via Status Invest e outras fontes | Em progresso |
| **Portfolio Advisor** | Consolidação de posições e recomendações com base em múltiplas fontes | Planejado |

## Stack

- **Python** 3.10–3.12
- **[smolagents](https://huggingface.co/docs/smolagents/index)** — framework de agents (CodeAgent, ToolCallingAgent, tools, MCP)
- **Poetry** — gerenciamento de dependências
- **Pydantic** — validação de dados
- **Groq / LiteLLM** — inferência de LLMs (configurável via env)

## Estrutura de pastas

```
economics-assistant/
├── config/                     # Configuração global (env vars, constantes)
│   └── constants.py
├── src/
│   ├── agents/                 # Um subpacote por agent
│   │   ├── personal_finance/   # Controle financeiro pessoal
│   │   ├── report_reader/      # Leitura de relatórios gerenciais
│   │   ├── fundamental_analysis/  # Análise fundamentalista
│   │   └── portfolio_advisor/  # Consolidação de carteira
│   ├── core/                   # Infraestrutura compartilhada
│   │   ├── models/             # Wrappers de LLM (LiteLLMModel, etc.)
│   │   └── orchestration/      # Coordenação multi-agent (futuro)
│   ├── tools/                  # Tools smolagents reutilizáveis
│   │   ├── status_invest/      # Tools sobre a API Status Invest
│   │   └── documents/          # Parsers e leitores de documentos
│   └── utils/                  # Helpers que não são tools de agent
│       └── status_invest_api/  # Cliente HTTP da Status Invest
├── notebooks/                  # Experimentos e protótipos
├── scripts/                    # Entry points CLI (smolagent, runners)
├── tests/                      # Testes por módulo/agent
├── .env.example                # Variáveis de ambiente documentadas
├── pyproject.toml
└── README.md
```

### Convenções

- **`src/agents/{nome}/`** — cada agent expõe uma factory (ex.: `create_agent()`) que monta o `CodeAgent` ou `ToolCallingAgent` com suas tools e prompts.
- **`src/tools/`** — classes que estendem `smolagents.Tool`; agents importam daqui, não duplicam lógica.
- **`src/utils/`** — código de baixo nível (HTTP clients, parsers) usado pelas tools; não é exposto diretamente ao LLM.
- **`src/core/orchestration/`** — reservado para composição multi-agent (delegação, roteamento, memória compartilhada).

## Getting started

### Pré-requisitos

- Python 3.10+
- [Poetry](https://python-poetry.org/docs/#installation)

### Instalação

```bash
git clone <repo-url>
cd economics-assistant
poetry install
```

### Variáveis de ambiente

Copie o exemplo e preencha com suas chaves:

```bash
cp .env.example .env
```

| Variável | Descrição |
| --- | --- |
| `GROQ_API_KEY` | Chave da API Groq |
| `GROQ_API_URL` | URL base da API (ex.: `https://api.groq.com`) |
| `MODEL_NAME` | Modelo LLM (default: `meta-llama/llama-4-scout-17b-16e-instruct`) |

### Exemplo mínimo com smolagents

```python
from smolagents import CodeAgent, LiteLLMModel

model = LiteLLMModel(model_id="groq/llama-3.3-70b-versatile")
agent = CodeAgent(tools=[], model=model)

result = agent.run("Qual a diferença entre P/L e P/VP?")
print(result)
```

> Para LiteLLM com Groq, instale o extra: `poetry add 'smolagents[litellm]'`.

## Desenvolvimento

### Usando o Personal Finance Agent

```python
from src.agents.personal_finance import create_agent

agent = create_agent()

result = agent.run("Gastei 75 reais no restaurante hoje")
print(result)
```

O agent suporta:
- Registro de transações em linguagem natural
- Classificação automática de categorias
- Relatórios por período (mensal, semanal, etc.)
- Insights sobre padrões de gasto

Dados são armazenados em `~/.economics-assistant/data/` (transactions.csv + categories.json).

### Rodar um agent (quando implementado)

```bash
poetry run python scripts/run_agent.py fundamental_analysis --ticker PETR4
```

### Notebooks

Experimentos exploratórios ficam em `notebooks/`. Não são parte do runtime dos agents.

### Testes

```bash
poetry run pytest
```

## Referências

- [smolagents — documentação oficial](https://huggingface.co/docs/smolagents/index)
- [smolagents — building custom tools](https://huggingface.co/docs/smolagents/tutorials/tools)
- [smolagents — multi-agent systems](https://huggingface.co/docs/smolagents/tutorials/building_good_agents)

## Licença

Ver [LICENSE](LICENSE).
