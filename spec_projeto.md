# PROJETO: AutoDiagramAWS (CLI Agent)

## 1. VISÃO GERAL E OBJETIVO

Atue como um Arquiteto de Software Sênior. Seu objetivo é construir um projeto Python modular chamado "AutoDiagramAWS".
A aplicação deve receber uma descrição textual de arquitetura AWS (via CLI) e gerar automaticamente uma imagem (`.png`) usando a biblioteca python `diagrams`.
O fluxo deve ser orquestrado pelo framework **LangGraph** com capacidade de auto-correção de código (Self-healing).

## 2. STACK TECNOLÓGICO

- **Linguagem:** Python 3.10+
- **Orquestração:** `langgraph`
- **LLM:** `langchain-google-genai` (Google Generative AI)
- **Diagramação:** Biblioteca `diagrams` (mingrammer)
- **Gerenciamento de Env:** `python-dotenv`

## 3. ESTRUTURA DE DIRETÓRIOS OBRIGATÓRIA

Você deve gerar a seguinte estrutura de arquivos e pastas:

```text
/autodiagram
│
├── .env.example              # Template para GEMINI_API_KEY
├── .gitignore                # Ignorar venv, .env, output/ e __pycache__
├── requirements.txt          # Dependências
├── main.py                   # Entrypoint e Definição do Graph (Workflow)
│
└── src
    ├── __init__.py
    ├── state.py              # Definição do GraphState (TypedDict)
    │
    ├── agents                # Implementação dos nós do LangGraph
    │   ├── __init__.py
    │   ├── analyst.py        # Nó 1: Texto -> JSON Genérico
    │   ├── architect.py      # Nó 2: JSON Genérico -> JSON AWS (Imports)
    │   ├── coder.py          # Nó 3: JSON AWS -> Código Python
    │   └── tester.py         # Nó 4: Execução e Validação (Tool Node)
    │
    └── prompts               # Arquivos de texto (.txt) com os System Prompts
        ├── analyst.txt
        ├── architect.txt
        └── coder.txt
```

## 4. DETALHAMENTO DOS COMPONENTES

### A. Dependências (`requirements.txt`)

Inclua as seguintes bibliotecas com versões recentes:

- `langgraph`
- `langchain-google-genai`
- `langchain-core`
- `diagrams`
- `python-dotenv`

### B. Estado do Grafo (`src/state.py`)

Crie um `TypedDict` chamado `GraphState` contendo:

- `user_request`: str (Input inicial)
- `entities_json`: dict (Output do Analista/Arquiteto)
- `diagram_code`: str (Output do Coder)
- `error_log`: Optional[str] (Para o loop de feedback)
- `iteration_count`: int (Contador de retries, default 0)
- `image_path`: str (Caminho final do arquivo gerado)

### C. Prompts de Sistema (`src/prompts/*.txt`)

Gere os arquivos com o seguinte conteúdo exato (copie o texto abaixo):

**1. `src/prompts/analyst.txt`**

```text
Você é um Analista de Infraestrutura Sênior.
Converta o texto do usuário em um JSON estrito com chaves: "nodes", "edges", "clusters".
Nodes devem ter "id", "label" e "type" genérico (Server, DB, LoadBalancer, etc).
Identifique clusters lógicos (VPCs, Subnets) e coloque os IDs dos nós dentro da lista "contains".
Ignore detalhes de código Python. Foque na topologia lógica.
```

**2. `src/prompts/architect.txt`**

```text
Você é um Arquiteto AWS especialista na lib `diagrams`.
Receba o JSON genérico e adicione os campos "class_name" e "import_path" a cada nó.
Mapeie os tipos genéricos para as classes AWS mais adequadas (ex: "Server" -> "EC2", "Bucket" -> "S3").
Retorne o JSON enriquecido mantendo a estrutura original.
```

**3. `src/prompts/coder.txt`**

```text
Você é um Engenheiro de Software Python Sênior.
Gere APENAS o código Python cru (sem markdown) para a biblioteca `diagrams`.

# CHEAT SHEET DE IMPORTS (OBRIGATÓRIO)
Use estes caminhos exatos:
- Compute: diagrams.aws.compute (EC2, Lambda, ECS, EKS)
- Database: diagrams.aws.database (RDS, DynamoDB, ElastiCache, Redshift)
- Network: diagrams.aws.network (VPC, ELB, Route53, APIGateway, CloudFront)
- Storage: diagrams.aws.storage (S3, EBS)
- Integration: diagrams.aws.integration (SQS, SNS, EventBridge)

# REGRAS
1. O código deve começar com os imports.
2. Use `with Diagram("Nome", show=False, filename="output/arquitetura"):`.
3. Use `with Cluster("Nome"):` para agrupamentos.
4. Se receber um `error_log` no input, corrija APENAS a linha que causou o erro.
```

### D. Implementação dos Agentes (`src/agents/*.py`)

**1. `analyst.py` e `architect.py`:**

- Devem ler seus respectivos arquivos `.txt` em `src/prompts/`.
- Usar `ChatGoogleGenerativeAI` com modelo `gemini-1.5-flash` (rápido).
- Retornar a atualização da chave `entities_json` no estado.

**2. `coder.py`:**

- Ler `src/prompts/coder.txt`.
- Usar modelo `gemini-1.5-pro` (melhor raciocínio lógico).
- **Lógica de Retry:** Verificar se existe `error_log` no estado. Se sim, adicionar ao prompt do usuário: "O código anterior falhou com este erro:\n{error_log}\n\nCorrija o código."
- Retornar atualização de `diagram_code`.

**3. `tester.py`:**

- **NÃO** usa LLM. É uma função Python pura.
- **Preparação:** Verificar se a pasta `output/` existe. Se não, criá-la (`os.makedirs`).
- **Salvar:** Salvar a string `diagram_code` em um arquivo `output/temp_diagram.py`.
- **Executar:** Usar `subprocess.run` chamando o interpretador Python atual (`sys.executable`).
- **Verificação Crítica de Dependência:** Envolver a execução num bloco `try/except` para capturar `FileNotFoundError`. Se ocorrer, verificar se é falta do **Graphviz** instalado no SO e retornar um erro claro no log sugerindo a instalação.
- **Retorno:**
  - Se `returncode == 0`: Limpar `error_log` (None), definir `image_path`.
  - Se `returncode != 0`: Capturar `stderr`, preencher `error_log`, incrementar `iteration_count`.

### E. Orquestração (`main.py`)

Implemente o `StateGraph` com o seguinte fluxo:

1.  **Nós:** Adicione `analyst`, `architect`, `coder`, `tester`.
2.  **Arestas (Edges):**
    - `analyst` -> `architect`
    - `architect` -> `coder`
    - `coder` -> `tester`
3.  **Arestas Condicionais (Conditional Edges):**
    - Na saída de `tester`, crie uma função `should_continue(state)`:
      - Se `error_log` for None -> Retorna "end" (Fim com sucesso).
      - Se `error_log` existe E `iteration_count` < 3 -> Retorna "retry" (Vai para nó `coder`).
      - Se `error_log` existe E `iteration_count` >= 3 -> Retorna "end" (Fim com falha após tentativas).

## 5. INSTRUÇÃO FINAL DE EXECUÇÃO

No `main.py`, adicione um bloco `if __name__ == "__main__":` que:

1.  Carregue as variáveis de ambiente (`load_dotenv`).
2.  Verifique se há argumentos na CLI (`sys.argv`). Se não, use um prompt default para teste.
3.  Execute o grafo (`app.invoke`).
4.  Imprima o resultado final:
    - Se Sucesso: "✅ Diagrama gerado em: {image_path}"
    - Se Falha: "❌ Falha após 3 tentativas. Erro final: {error_log}"