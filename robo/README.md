
# ContaFacil BPO — Automação de Contas a Pagar

**Projeto acadêmico de RPA em Python 3.10+**

**Desenvolvedor:** Enzo Perez Martinez  
**RA:** 6326122

---

# 1. Visão geral

O ContaFacil BPO é um projeto de Automação Robótica de Processos (RPA) desenvolvido em Python para automatizar atividades do departamento de Contas a Pagar de uma empresa fictícia.

A solução integra processamento de arquivos, validação financeira, extração de documentos PDF, consultas externas, automação desktop, integração com API REST, automação web e envio de relatórios por e-mail.

O projeto utiliza uma arquitetura modular, na qual cada etapa possui um módulo independente e pode ser executada individualmente ou por meio de uma execução completa.

## 1.1 Funcionalidades

| Módulo | Responsabilidade |
|---|---|
| `lote.py` | Processamento e validação de lotes CSV |
| `desktop.py` | Lançamento de pagamentos no ERP Legado |
| `catalogo.py` | Extração de produtos de catálogo web |
| `faturas.py` | Leitura e consolidação de faturas PDF |
| `erp.py` | Integração com ERP por API REST |
| `portal.py` | Extração e aprovação no Portal de Fornecedores |
| `email.py` | Consolidação e envio de relatórios |

---

# 2. Arquitetura do projeto

A arquitetura foi organizada para separar configuração, orquestração, regras de negócio, persistência e arquivos gerados.

## 2.1 Estrutura de diretórios

```text
robo/
│
├── main.py
│
├── config/
│   └── settings.py
│
├── modules/
│   ├── lote.py
│   ├── desktop.py
│   ├── catalogo.py
│   ├── faturas.py
│   ├── erp.py
│   ├── portal.py
│   └── email.py
│
├── dados/
│   └── faturas/
│
├── estado/
│   └── estado.json
│
├── saida/
│   ├── evidencias/
│   ├── logs/
│   │   └── robo.log
│   ├── lote_resultado.csv
│   ├── catalogo.csv
│   ├── relatorio_faturas.xlsx
│   ├── lancamentos_erp.csv
│   ├── portal_pendencias.csv
│   └── portal_aprovacoes.csv
│
├── docs/
│   ├── PDD.md
│   └── USO_DE_IA.md
│
├── tests/
│   └── test_lote.py
│
├── .env
├── .env.example
├── .gitignore
└── requirements.txt
```

## 2.2 Responsabilidades dos componentes

### `main.py`

É o ponto de entrada da aplicação.

Responsável por:

- Apresentar o menu interativo.
- Receber comandos individuais.
- Orquestrar a execução completa.
- Interpretar a opção `--limpar-estado`.
- Encaminhar a execução para os módulos correspondentes.

### `config/settings.py`

Centraliza a leitura e tipagem das configurações.

Responsável por:

- Carregar variáveis de ambiente.
- Ler o arquivo `.env`.
- Converter valores para os tipos adequados.
- Disponibilizar configurações aos módulos.
- Mascarar informações sensíveis na apresentação da configuração.

### `modules/`

Contém a implementação das sete etapas operacionais.

Cada módulo possui responsabilidade específica, permitindo manutenção e execução independente.

### `estado/estado.json`

Armazena informações persistentes sobre os itens processados, especialmente os lançamentos do ERP e as aprovações do Portal.

### `saida/`

Armazena os resultados das operações, relatórios, evidências e logs.

## 2.3 Diagrama de arquitetura

```mermaid
flowchart TD
    A["main.py - Orquestrador CLI"] --> B["config/settings.py"]
    A --> C["modules/"]

    C --> D["lote.py"]
    C --> E["desktop.py"]
    C --> F["catalogo.py"]
    C --> G["faturas.py"]
    C --> H["erp.py"]
    C --> I["portal.py"]
    C --> J["email.py"]

    B --> C

    D --> K["saida/lote_resultado.csv"]
    E --> L["saida/evidencias/"]
    F --> M["saida/catalogo.csv"]
    G --> N["saida/relatorio_faturas.xlsx"]
    H --> O["saida/lancamentos_erp.csv"]
    I --> P["saida/portal_pendencias.csv"]
    I --> Q["saida/portal_aprovacoes.csv"]

    H <--> R["estado/estado.json"]
    I <--> R

    K --> E
    N --> H
    N --> I

    K --> J
    M --> J
    N --> J
    O --> J
    Q --> J

    J --> S["Servidor SMTP"]
    C --> T["saida/logs/robo.log"]
```

---

# 3. Tecnologias utilizadas

| Tecnologia / biblioteca | Aplicação |
|---|---|
| Python 3.10+ | Linguagem principal |
| CSV | Entrada e saída de dados tabulares |
| OpenPyXL | Leitura e geração de arquivos Excel |
| Requests | Requisições HTTP |
| BeautifulSoup | Extração de informações HTML |
| urllib.robotparser | Respeito às regras do robots.txt |
| Regex | Extração de dados dos PDFs |
| asyncio | Coordenação de operações assíncronas |
| threading | Execução concorrente dos workers |
| queue | Fila produtor-consumidor |
| Tenacity | Repetição controlada de operações |
| Selenium | Automação do Portal de Fornecedores |
| PyAutoGUI | Automação desktop |
| smtplib | Comunicação com servidor SMTP |
| EmailMessage | Construção de mensagens e anexos |
| pytest | Testes automatizados |
| RotatingFileHandler | Rotação dos arquivos de log |

---

# 4. Instalação e preparação do ambiente

## 4.1 Pré-requisitos

- Python 3.10 ou superior.
- Git.
- Visual Studio Code ou outro editor compatível.
- Google Chrome para a automação Selenium.
- Acesso aos sistemas e serviços externos utilizados.
- Arquivo de dependências `requirements.txt`.

Para a automação desktop, também é necessário um ambiente gráfico compatível com PyAutoGUI.

## 4.2 Criar o ambiente virtual

No terminal PowerShell, entre no diretório do projeto:

```powershell
cd caminho\do\projeto\robo
```

Crie o ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente:

```powershell
.\.venv\Scripts\Activate.ps1
```

Caso o PowerShell bloqueie a ativação por política de execução, utilize a orientação de configuração adequada ao ambiente Windows.

## 4.3 Instalar dependências

Com o ambiente virtual ativado:

```powershell
pip install -r requirements.txt
```

O arquivo `requirements.txt` deve conter as bibliotecas utilizadas pelos módulos do projeto.

## 4.4 Configurar o arquivo `.env`

Crie o arquivo `.env` a partir do modelo:

```powershell
Copy-Item .env.example .env
```

Abra o `.env` no editor e preencha os valores correspondentes ao ambiente de execução.

As configurações incluem:

- Identificação do robô.
- RA do aluno.
- Limites financeiros.
- URLs de APIs e sistemas.
- Credenciais do ERP.
- Credenciais do Portal.
- Configurações de SMTP.
- Parâmetros de timeout e tentativas.

### Exemplo ilustrativo de configuração

```dotenv
BOT_NAME=ContaFacilBot
RA_ALUNO=6326122

MAX_RETRIES=3
TIMEOUT_SEGUNDOS=10

MODO_PRODUCAO=false

LIMITE_ALCADA=10000.00
LIMITE_MARKETING=5000.00

API_ERP_URL=https://erp.exemplo.local/api/erp/lancamentos
API_ERP_TOKEN=TOKEN_DE_EXEMPLO

PORTAL_URL=https://portal.exemplo.local/
PORTAL_USUARIO=USUARIO_DE_EXEMPLO
PORTAL_SENHA=SENHA_DE_EXEMPLO

EMAIL_REMETENTE=robo@contafacil.example
EMAIL_DESTINATARIO=financeiro@contafacil.example

SMTP_HOST=smtp.exemplo.local
SMTP_PORT=587
SMTP_USUARIO=robo@contafacil.example
SMTP_SENHA=SENHA_DE_EXEMPLO
SMTP_USE_TLS=true
```

Os valores acima são exemplos ilustrativos. Devem ser substituídos pelos parâmetros efetivamente disponibilizados para o ambiente acadêmico.

**Segurança:** o arquivo `.env` não deve ser enviado ao GitHub. Utilize `.env.example` para documentar os nomes das variáveis sem expor credenciais reais.

---

# 5. Execução do robô

O ponto de entrada da aplicação é:

`main.py`

O sistema permite executar módulos individualmente ou realizar o processamento completo.

## 5.1 Comandos individuais

| Comando | Função |
|---|---|
| `config` | Exibe as configurações com mascaramento de segredos |
| `lote` | Processa e valida os arquivos CSV |
| `desktop` | Executa os lançamentos no ERP Legado |
| `catalogo` | Consulta e extrai produtos do catálogo |
| `faturas` | Processa os documentos PDF |
| `erp` | Envia os lançamentos para a API do ERP |
| `portal` | Extrai pendências e executa aprovações permitidas |
| `email` | Consolida e envia o resumo por e-mail |
| `tudo` | Executa o fluxo completo |

### Exemplos no PowerShell

```powershell
python main.py config
```

```powershell
python main.py lote
```

```powershell
python main.py desktop
```

```powershell
python main.py catalogo
```

```powershell
python main.py faturas
```

```powershell
python main.py erp
```

```powershell
python main.py portal
```

```powershell
python main.py email
```

A execução completa:

```powershell
python main.py tudo
```

A disponibilidade dos comandos depende da implementação do orquestrador e das configurações necessárias para cada módulo.

## 5.2 Menu interativo

O `main.py` também disponibiliza um menu interativo baseado em `while True`.

O operador pode selecionar a etapa desejada, acompanhar a execução e retornar ao menu para realizar outra operação.

O menu permite utilizar as mesmas opções dos comandos individuais.

Para encerrar, deve-se selecionar a opção de saída disponibilizada pelo menu.

## 5.3 Limpar o estado

A aplicação oferece a flag:

```powershell
python main.py tudo --limpar-estado
```

Essa opção permite iniciar o processamento sem utilizar o histórico local anterior.

O arquivo de estado é:

`estado/estado.json`

**Atenção:** limpar o estado não remove registros do ERP nem do Portal. Antes de utilizar essa opção, é necessário verificar se os lançamentos e aprovações ainda existem nos sistemas de destino, evitando duplicidades.

---

# 6. Fluxo completo de execução

O comando `tudo` executa as etapas na seguinte ordem:

```text
1. lote
   |
   v
2. catalogo
   |
   v
3. faturas
   |
   v
4. erp
   |
   v
5. portal
   |
   v
6. email
```

### Descrição da sequência

**1. Lote**

Lê os três arquivos CSV, normaliza valores e datas, valida CNPJs e aplica as regras de negócio.

**2. Catálogo**

Consulta o catálogo web, respeitando as restrições de acesso e extraindo os 27 produtos.

**3. Faturas**

Processa os PDFs, identifica fornecedores, consulta cotações e gera o relatório Excel.

**4. ERP**

Lê as faturas válidas, envia os lançamentos pela API REST e registra os resultados.

**5. Portal**

Consulta as pendências, aplica as regras de alçada e registra as aprovações e protocolos.

**6. E-mail**

Consolida os resultados e envia o resumo ao destinatário configurado.

---

# 7. Decisões e limitações

## 7.1 Decisões técnicas

### Decisão 1 — Consultas assíncronas com asyncio.to_thread

**Implementação:** utilização de `asyncio.gather` em conjunto com `asyncio.to_thread` e `requests` para consultar as cotações USD-BRL e EUR-BRL em paralelo.

**Alternativa descartada:** implementar toda a comunicação utilizando `aiohttp`.

**Justificativa técnica:**

A biblioteca Requests já atende às necessidades de comunicação HTTP do projeto. Utilizar `asyncio.to_thread` permite executar as requisições bloqueantes em threads, sem introduzir outra biblioteca de comunicação assíncrona.

A solução reduziu o tempo aproximado das consultas de 2 segundos para 1 segundo.

### Decisão 2 — Fila de processamento com concorrência controlada

**Implementação:** utilização de `queue.Queue`, dois workers com `threading.Thread` e repetição seletiva por meio de `tenacity`.

**Alternativa descartada:** processamento sequencial com um único loop de envio.

**Justificativa técnica:**

A fila permite separar a distribuição das faturas do processamento realizado pelos workers.

A execução concorrente aumenta a capacidade de processamento, enquanto o Tenacity trata falhas temporárias sem repetir indiscriminadamente erros definitivos.

O retry é aplicado a HTTP 503 e erros de conexão ou timeout, mas não a HTTP 400 e 401.

### Decisão 3 — Persistência incremental do estado

**Implementação:** gravação de `estado/estado.json` após cada lançamento ou aprovação concluída.

**Alternativa descartada:** salvar todas as alterações somente ao final da execução.

**Justificativa técnica:**

A persistência incremental reduz a perda de progresso caso o processo seja interrompido.

O histórico também permite evitar reprocessamentos de itens já concluídos em execuções posteriores.

O mecanismo é complementado pela resposta HTTP 409 da API do ERP.

Essa decisão melhora a continuidade operacional, embora não substitua uma consulta de reconciliação aos sistemas de destino.

### Decisão 4 — Sincronização explícita no Selenium

**Implementação:** utilização de `WebDriverWait` e `expected_conditions`.

**Alternativa descartada:** utilização de `time.sleep()` para aguardar carregamentos e mudanças de página.

**Justificativa técnica:**

O `WebDriverWait` permite aguardar condições específicas, como visibilidade de elementos, disponibilidade de iframes, presença de alertas e abertura de novas abas.

Essa abordagem reduz esperas desnecessárias e torna a automação mais previsível diante de tempos variáveis de carregamento.

O projeto utiliza essa estratégia sem depender de pausas fixas com `time.sleep()`.

---

## 7.2 Limitações conhecidas

### Limitação 1 — Sensibilidade da automação desktop

O módulo `desktop.py` utiliza PyAutoGUI para interagir com a janela:

`ERP Legado - Contas a Pagar`

A automação depende de condições do ambiente gráfico, como:

- Resolução da tela.
- Posição e tamanho da janela.
- Foco da aplicação.
- Disponibilidade dos elementos visuais.
- Tempo de resposta do ERP Legado.

**Risco:** alterações na interface ou perda de foco podem provocar falhas na interação.

**Melhoria proposta para produção:**

Priorizar uma API oficial de integração, caso disponibilizada pelo fornecedor do ERP. Enquanto a automação visual for necessária, implementar validação de imagens, controle de resolução, verificação de foco e recuperação de falhas.

### Limitação 2 — Ausência de reconciliação automática

O projeto utiliza `estado.json` para evitar duplicidades, mas não realiza uma consulta GET de reconciliação antes de confiar em registros anteriormente processados.

**Risco:**

Se um lançamento ou uma aprovação for removido manualmente do sistema de destino, o estado local poderá continuar indicando que a operação foi concluída.

**Melhoria proposta para produção:**

Implementar consultas aos sistemas de destino antes de reutilizar os estados `LANCADO` e `APROVADA`.

A reconciliação deve comparar identificadores, números de documentos, valores e protocolos.

Também deve existir um procedimento controlado para corrigir divergências.

### Limitação 3 — Extração de PDFs baseada em Regex

O módulo `faturas.py` reconhece três leiautes específicos de documentos PDF.

A extração é baseada em padrões Regex e depende da estrutura textual conhecida dos documentos.

**Risco:**

Alterações no layout, mudança de nomenclatura dos campos, documentos digitalizados ou PDFs com texto desorganizado podem comprometer a extração.

**Melhoria proposta para produção:**

Criar uma arquitetura de extratores independentes por fornecedor, ampliar os testes com documentos reais e implementar OCR para arquivos digitalizados.

Também é recomendável manter validações de consistência após a extração.

---

# 8. Logs, evidências e testes

## 8.1 Logs

O projeto utiliza `RotatingFileHandler` para registrar eventos operacionais.

Arquivo:

`saida/logs/robo.log`

Configuração:

- Tamanho máximo: 1 MB.
- Quantidade de backups: 3.
- Rotação automática.

Os logs permitem acompanhar a execução e investigar erros.

## 8.2 Evidências desktop

As capturas de tela são armazenadas em:

`saida/evidencias/`

São produzidas evidências antes e depois das operações realizadas pelo módulo desktop.

## 8.3 Testes unitários

O projeto possui 27 testes unitários em:

`tests/test_lote.py`

Para executar:

```powershell
pytest
```

Para visualizar os resultados de forma detalhada:

```powershell
pytest -v
```

---

# 9. Arquivos gerados

| Arquivo | Descrição |
|---|---|
| `lote_resultado.csv` | Resultado dos lotes |
| `catalogo.csv` | Produtos extraídos |
| `relatorio_faturas.xlsx` | Relatório consolidado de faturas |
| `lancamentos_erp.csv` | Resultado da integração com ERP |
| `portal_pendencias.csv` | Faturas extraídas do Portal |
| `portal_aprovacoes.csv` | Resultado das aprovações |
| `estado.json` | Histórico persistente |
| `robo.log` | Registro operacional |

O relatório Excel contém quatro abas:

1. `faturas`
2. `pendencias`
3. `resumo_fornecedor`
4. `anomalias`

---

# 10. Segurança e boas práticas

- Não versionar o arquivo `.env`.
- Não registrar tokens ou senhas nos logs.
- Utilizar permissões mínimas para as contas de automação.
- Proteger os arquivos de estado e relatórios financeiros.
- Preservar as evidências das operações.
- Validar os limites de alçada antes da execução.
- Não utilizar `--limpar-estado` sem conferência prévia.
- Manter revisão humana para operações excepcionais.
- Testar alterações em ambiente controlado antes de utilizar sistemas reais.

---

# 11. Conclusão

O ContaFacil BPO demonstra a aplicação de Python em um fluxo de automação financeira que integra arquivos estruturados, documentos PDF, APIs, sistemas web e aplicações desktop.

A organização modular facilita a manutenção, os testes e a evolução da solução.

O projeto também aplica conceitos importantes de desenvolvimento profissional, como configuração por variáveis de ambiente, concorrência, programação assíncrona, tratamento de exceções, persistência, logs e testes unitários.

**Desenvolvedor:** Enzo Perez Martinez  
**RA:** 6326122  
**Projeto acadêmico:** ContaFacil BPO
