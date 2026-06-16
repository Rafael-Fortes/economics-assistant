# Design Patterns - Economics Assistant

Este documento descreve os padrões arquiteturais e de código utilizados no projeto Economics Assistant.

## Visão Geral

O projeto segue uma **arquitetura modular orientada a tools** baseada no framework [smolagents](https://huggingface.co/docs/smolagents/index), onde agentes LLM atuam como orquestradores inteligentes que decidem dinamicamente quais ferramentas chamar baseado no contexto da conversa.

## Padrões Arquiteturais

### 1. Factory Pattern

**Localização**: `src/agents/{agent_name}/agent.py`

**Propósito**: Encapsular a criação complexa de agents, permitindo configuração flexível sem expor detalhes de implementação.

**Implementação**:

```python
def create_agent(model_id: str = "groq/llama-3.3-70b-versatile") -> ToolCallingAgent:
    """Factory para criar Personal Finance Agent."""
    model = LiteLLMModel(model_id=model_id)
    
    tools = [
        AddTransactionTool(),
        ClassifyCategoryTool(),
        # ... outras tools
    ]
    
    agent = ToolCallingAgent(
        tools=tools,
        model=model,
        system_prompt=PERSONAL_FINANCE_SYSTEM_PROMPT,
        max_steps=10,
    )
    
    return agent
```

**Benefícios**:
- Esconde complexidade de configuração do agent
- Facilita testes (pode mockar o factory)
- Permite diferentes configurações de modelo LLM

**Uso**:
```python
from src.agents.personal_finance import create_agent

agent = create_agent()  # Usa defaults
# ou
agent = create_agent(model_id="groq/llama-3.1-70b-versatile")  # Custom model
```

---

### 2. Tool Pattern (smolagents)

**Localização**: `src/tools/{domain}/`

**Propósito**: Criar ferramentas que o LLM pode descobrir e chamar automaticamente baseado em suas descrições e schemas.

**Implementação**:

Cada tool herda de `smolagents.Tool` e define:

```python
class AddTransactionTool(Tool):
    # Nome da tool (usado pelo LLM para chamá-la)
    name = "add_transaction"
    
    # Descrição clara do que a tool faz
    description = """
    Registers a new transaction in the CSV file.
    Validates amount > 0, generates incremental ID.
    """
    
    # Schema JSON dos parâmetros de entrada
    inputs = {
        "amount": {
            "type": "number",
            "description": "Transaction amount (must be positive)"
        },
        "description": {
            "type": "string",
            "description": "Transaction description"
        },
        # ...
    }
    
    # Tipo de saída
    output_type = "string"
    
    # Lógica de execução
    def forward(self, amount: float, description: str, ...) -> str:
        """Implementação da tool."""
        # validações
        # processamento
        # persistência
        return result
```

**Componentes essenciais**:

| Atributo | Propósito | Obrigatório |
| --- | --- | --- |
| `name` | Identificador único da tool | ✅ |
| `description` | Explica ao LLM quando e como usar | ✅ |
| `inputs` | Schema JSON dos parâmetros | ✅ |
| `output_type` | Tipo de retorno (`string`, `number`, etc.) | ✅ |
| `forward()` | Método que executa a lógica | ✅ |

**Benefícios**:
- LLM descobre tools automaticamente via introspection
- Schema garante type safety
- Descriptions guiam o LLM sobre quando usar cada tool
- Fácil adicionar novas capabilities (basta criar nova tool)

---

### 3. Separation of Concerns (3-Layer Architecture)

**Estrutura**:

```
src/
├── agents/              # Camada de Orquestração
│   └── {agent_name}/
│       ├── agent.py     # Factory + configuração
│       └── prompts.py   # System prompts
│
├── tools/               # Camada de Lógica de Negócio
│   └── {domain}/
│       ├── __init__.py
│       ├── tool_1.py    # Tools expostas ao LLM
│       ├── tool_2.py
│       └── utils.py     # Helpers internos
│
└── utils/               # Camada de Infraestrutura
    └── {module}/
        └── api.py       # HTTP clients, parsers, etc.
```

**Responsabilidades por camada**:

#### Camada de Orquestração (`agents/`)
- **O quê**: Combina tools + system prompt + modelo LLM
- **Quando**: Configura comportamento e personalidade do agent
- **Não faz**: Lógica de negócio, I/O, manipulação de dados

#### Camada de Lógica de Negócio (`tools/`)
- **O quê**: Define OPERAÇÕES que o agent pode executar
- **Quando**: Validações, transformações, regras de negócio
- **Exposto**: Diretamente ao LLM via Tool Pattern
- **Não faz**: Detalhes de persistência, HTTP, parsing

#### Camada de Infraestrutura (`utils/`)
- **O quê**: COMO fazer operações de baixo nível
- **Quando**: I/O de arquivos, chamadas HTTP, parsing
- **Não exposto**: Ao LLM (usado internamente pelas tools)

**Exemplo prático**:

```python
# AGENT (orquestração)
agent = ToolCallingAgent(tools=[AddTransactionTool()], ...)

# TOOL (lógica de negócio)
class AddTransactionTool(Tool):
    def forward(self, amount, description, category):
        # Validação
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        # Usa utils para persistência
        df = load_transactions()  # ← chama utils
        # ... lógica ...
        save_transactions(df)     # ← chama utils
        
        return confirmation_message

# UTILS (infraestrutura)
def load_transactions() -> pd.DataFrame:
    """Lê CSV e retorna DataFrame."""
    return pd.read_csv(TRANSACTIONS_FILE)

def save_transactions(df: pd.DataFrame):
    """Persiste DataFrame no CSV."""
    df.to_csv(TRANSACTIONS_FILE, index=False)
```

**Benefícios**:
- Testabilidade (cada camada pode ser testada isoladamente)
- Reusabilidade (utils podem ser usadas por múltiplas tools)
- Clareza (responsabilidades bem definidas)
- Manutenibilidade (mudanças em I/O não afetam lógica de negócio)

---

### 4. Dependency Injection

**Propósito**: Tools recebem dependências via imports, facilitando testes e reduzindo acoplamento.

**Implementação**:

```python
# Tool depende de funções utilitárias
from .utils import load_transactions, save_transactions, ensure_data_dir

class AddTransactionTool(Tool):
    def forward(self, ...):
        ensure_data_dir()              # ← dependência injetada
        df = load_transactions()       # ← dependência injetada
        # ... lógica ...
        save_transactions(df)          # ← dependência injetada
```

**Benefícios**:
- Tools focam em lógica, não em detalhes de I/O
- Fácil mockar dependências em testes
- Reduz duplicação (utils reutilizados por várias tools)

---

### 5. Module Pattern

**Propósito**: Cada módulo expõe apenas sua API pública via `__init__.py`, escondendo implementação interna.

**Implementação**:

```python
# src/agents/personal_finance/__init__.py
from .agent import create_agent

__all__ = ["create_agent"]
```

```python
# src/tools/personal_finance/__init__.py
from .add_transaction import AddTransactionTool
from .classify_category import ClassifyCategoryTool
# ...

__all__ = [
    "AddTransactionTool",
    "ClassifyCategoryTool",
    # ...
]
```

**Benefícios**:
- Encapsulamento (detalhes internos ficam privados)
- API clara e estável
- Facilita refatoração interna sem quebrar código cliente
- Controle sobre o que é importável

**Uso correto**:
```python
# ✅ Importa da API pública
from src.agents.personal_finance import create_agent

# ❌ Não importa diretamente de módulos internos
from src.agents.personal_finance.agent import create_agent
```

---

### 6. Single Responsibility Principle (SRP)

**Propósito**: Cada tool tem UMA responsabilidade clara e bem definida.

**Exemplos**:

| Tool | Responsabilidade única | NÃO faz |
| --- | --- | --- |
| `AddTransactionTool` | Registrar nova transação | Ler, atualizar ou deletar |
| `UpdateTransactionTool` | Atualizar transação existente | Criar ou deletar |
| `GetReportTool` | Gerar relatório agregado | Modificar dados |
| `ClassifyCategoryTool` | Classificar categoria | Persistir transação |

**Benefícios**:
- Fácil entender o que cada tool faz
- Tools menores e mais testáveis
- LLM escolhe a tool certa (nomes e descriptions claros)
- Mudanças localizadas (modificar uma tool não afeta outras)

**Anti-pattern (evitar)**:
```python
# ❌ Tool faz muitas coisas
class TransactionManagerTool(Tool):
    def forward(self, action, ...):
        if action == "add":
            # adiciona
        elif action == "update":
            # atualiza
        elif action == "delete":
            # deleta
        # ... confuso!
```

**Pattern correto (seguir)**:
```python
# ✅ Uma tool por operação
class AddTransactionTool(Tool):
    def forward(self, amount, description, category):
        # apenas adiciona

class UpdateTransactionTool(Tool):
    def forward(self, transaction_id, field, new_value):
        # apenas atualiza

class DeleteTransactionTool(Tool):
    def forward(self, transaction_id):
        # apenas deleta
```

---

### 7. Declarative Configuration

**Propósito**: Tools declaram suas interfaces via schemas JSON, permitindo que o LLM entenda como usá-las.

**Implementação**:

```python
inputs = {
    "amount": {
        "type": "number",
        "description": "Transaction amount (must be positive)"
    },
    "description": {
        "type": "string",
        "description": "Transaction description"
    },
    "category": {
        "type": "string",
        "description": "Transaction category"
    },
    "location": {
        "type": "string",
        "nullable": True,  # ← indica que é opcional
        "description": "Optional location/place of transaction"
    }
}
```

**Tipos suportados**:
- `string`, `number`, `integer`, `boolean`
- `array` (com `items` especificando tipo dos elementos)
- `object` (dicts)

**Nullable**: Use `"nullable": True` para parâmetros opcionais.

**Benefícios**:
- LLM sabe quais parâmetros passar
- Type safety (framework valida tipos)
- Autodocumentação (schema serve como documentação)
- Melhor experience para o LLM (menos erros de chamada)

---

## Convenções de Código

### Nomenclatura

- **Agents**: `{domain}_agent` (ex: `personal_finance`, `report_reader`)
- **Tools**: `{action}{entity}Tool` (ex: `AddTransactionTool`, `GetReportTool`)
- **Utils**: funções verbais descritivas (ex: `load_transactions`, `ensure_data_dir`)

### Docstrings

Todas as funções públicas devem ter docstrings no formato Google:

```python
def create_agent(model_id: str = "groq/llama-3.3-70b-versatile") -> ToolCallingAgent:
    """
    Factory para criar Personal Finance Agent.
    
    Args:
        model_id: ID do modelo LiteLLM (default: Groq Llama 3.3)
    
    Returns:
        ToolCallingAgent configurado com tools de finanças pessoais
    """
```

### Type Hints

- Use type hints em todas as assinaturas públicas
- Importe tipos de `typing` quando necessário

```python
from typing import Dict, Optional
from pathlib import Path

def load_categories() -> Dict:
    """Reads categories.json and returns dict."""
    ...

def save_transactions(df: pd.DataFrame) -> None:
    """Overwrites transactions.csv with DataFrame."""
    ...
```

---

## Fluxo de Dados

### Exemplo: Registrar uma transação

```
1. Usuário → Agent
   "Gastei 75 reais no restaurante"

2. Agent (LLM) → ClassifyCategoryTool
   classifica("gastei 75 reais no restaurante")
   ← retorna: {"category": "Alimentação", "confidence": 1.0}

3. Agent → Usuário
   "Entendi: R$ 75 em Alimentação - restaurante. Posso registrar?"

4. Usuário → Agent
   "Sim"

5. Agent (LLM) → AddTransactionTool
   add_transaction(amount=75, description="restaurante", category="Alimentação")
   
   ↓ AddTransactionTool chama utils
   ├─ ensure_data_dir()       # cria diretórios se necessário
   ├─ load_transactions()     # carrega CSV
   ├─ [adiciona nova linha]
   └─ save_transactions()     # salva CSV
   
   ← retorna: "Transaction #42 added: R$ 75.00 in Alimentação"

6. Agent → Usuário
   "✅ Transação registrada (ID #42)"
```

---

## Extensibilidade

### Adicionar uma nova tool

1. Criar arquivo em `src/tools/{domain}/new_tool.py`
2. Herdar de `smolagents.Tool`
3. Definir `name`, `description`, `inputs`, `output_type`
4. Implementar `forward()`
5. Exportar em `src/tools/{domain}/__init__.py`
6. Adicionar à lista de tools no agent factory

### Adicionar um novo agent

1. Criar diretório `src/agents/{agent_name}/`
2. Criar `agent.py` com factory `create_agent()`
3. Criar `prompts.py` com system prompt
4. Criar tools específicas em `src/tools/{agent_name}/`
5. Exportar em `src/agents/{agent_name}/__init__.py`

---

## Referências

- [smolagents Documentation](https://huggingface.co/docs/smolagents/index)
- [Building Custom Tools](https://huggingface.co/docs/smolagents/tutorials/tools)
- [Multi-agent Systems](https://huggingface.co/docs/smolagents/tutorials/building_good_agents)
