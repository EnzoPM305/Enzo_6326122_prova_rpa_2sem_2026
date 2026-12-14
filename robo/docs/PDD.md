
# PDD — Documento de Desenho do Processo
## Automação de Contas a Pagar — ContaFacil BPO

**Aluno:** Enzo Perez Martinez  
**RA:** 6326122  
**Projeto:** ContaFacil BPO — Automação de Contas a Pagar  
**Tecnologia:** Python 3.10+  
**Tipo de solução:** RPA (Robotic Process Automation)

---

# 1. Visão geral do processo

O projeto ContaFacil BPO tem como objetivo automatizar etapas operacionais do processo de Contas a Pagar, desde a recepção e validação de lotes de pagamentos até a extração de informações de faturas, integração com ERP, aprovação no Portal de Fornecedores e envio de relatórios por e-mail.

A solução foi desenvolvida em Python, com arquitetura modular, separando responsabilidades por etapa do processo.

O robô executa validações determinísticas, consulta dados externos, manipula arquivos estruturados, interage com aplicações desktop e web, registra evidências e mantém um histórico de processamento para reduzir duplicidades entre execuções.

## 1.1 Objetivos

- Reduzir atividades manuais e repetitivas do departamento financeiro.
- Padronizar a validação de fornecedores, documentos, valores e vencimentos.
- Identificar inconsistências antes do lançamento financeiro.
- Automatizar a extração de dados de documentos PDF.
- Integrar lançamentos ao ERP por API.
- Automatizar aprovações permitidas no Portal de Fornecedores.
- Preservar rastreabilidade por meio de logs, evidências e estado persistente.
- Encaminhar situações excepcionais para análise humana.

## 1.2 Escopo

O projeto contempla sete etapas operacionais:

1. Processamento e validação de lotes CSV.
2. Lançamento de pagamentos no ERP Legado por automação desktop.
3. Consulta e extração de produtos de um catálogo web.
4. Leitura, validação e consolidação de faturas PDF.
5. Integração de lançamentos com o ERP por API REST.
6. Extração e aprovação de faturas no Portal de Fornecedores.
7. Consolidação dos resultados e envio de e-mail.

---

# 2. Matriz de viabilidade

A matriz avalia a adequação de cada etapa à automação, considerando clareza das regras, estrutura dos dados, repetitividade, estabilidade e justificativa técnica.

| Etapa | Regras claras | Dados estruturados | Volume / repetição | Estabilidade | Decisão | Justificativa técnica |
|---|---|---|---|---|---|---|
| Lote | Alta | Alta | Alta | Alta | Automatizar | Regras determinísticas, CSV delimitado por `;`, validações matemáticas e classificação por critérios objetivos. |
| Desktop | Alta | Média | Alta | Média | Automatizar | A janela do ERP Legado possui fluxo repetitivo e permite interação por PyAutoGUI, com evidências de execução. |
| Catálogo | Alta | Alta | Alta | Média | Automatizar | Páginas HTML estruturadas, paginação identificável e regras de acesso disponíveis em `robots.txt`. |
| Faturas | Alta | Média | Alta | Média | Automatizar | Os três leiautes conhecidos permitem extração por Regex, validação cadastral e consolidação em Excel. |
| ERP | Alta | Alta | Alta | Alta | Automatizar | API REST com respostas HTTP identificáveis, autenticação Bearer e tratamento seletivo de falhas temporárias. |
| Portal | Alta | Alta | Alta | Média | Automatizar | Formulários, tabelas, paginação e elementos de aprovação possuem seletores identificáveis e sincronização explícita. |
| E-mail | Alta | Alta | Alta | Alta | Automatizar | Resumo consolidado e envio SMTP são operações padronizadas e repetíveis. |

**Observação:** a estabilidade indicada representa a previsibilidade técnica do fluxo implementado, não uma garantia de disponibilidade permanente dos sistemas externos.

## 2.1 Justificativa geral

As sete etapas apresentam características favoráveis à automação porque possuem entradas identificáveis, regras de processamento documentáveis e resultados verificáveis.

As etapas que dependem de interfaces gráficas ou sistemas externos possuem riscos adicionais de disponibilidade, alteração de layout e autenticação. Por isso, a automação inclui mecanismos de espera, tratamento de exceções, logs e persistência de estado.

---

# 3. Fluxo AS-IS vs. TO-BE

## 3.1 Processo atual — AS-IS

No cenário manual, o analista de Contas a Pagar realiza as atividades de forma individualizada:

1. Recebe os arquivos CSV e documentos PDF.
2. Abre os lotes e confere os dados dos pagamentos.
3. Verifica manualmente CNPJ, valores, categorias e vencimentos.
4. Consulta o cadastro de fornecedores.
5. Identifica pagamentos que precisam de auditoria.
6. Acessa o ERP Legado para lançar pagamentos.
7. Consulta catálogos e sistemas externos quando necessário.
8. Abre faturas PDF e transcreve seus dados para planilhas.
9. Consulta cotações de moedas estrangeiras.
10. Realiza lançamentos no ERP.
11. Acessa o Portal de Fornecedores para consultar e aprovar faturas.
12. Registra protocolos e pendências.
13. Consolida os resultados e encaminha relatórios por e-mail.

Esse processo depende de diversas intervenções manuais, aumentando o risco de erros de digitação, duplicidade, inconsistência e demora operacional.

## 3.2 Processo automatizado — TO-BE

Com a implementação do robô, as atividades são organizadas em módulos independentes e executadas por meio de um orquestrador central.

1. O `main.py` recebe o comando do operador.
2. O módulo `lote.py` processa os três arquivos CSV e aplica as regras de negócio.
3. O módulo `catalogo.py` consulta o catálogo respeitando as regras do `robots.txt`.
4. O módulo `faturas.py` extrai e valida os documentos PDF, consulta cotações e gera o relatório Excel.
5. O módulo `erp.py` envia os lançamentos à API do ERP, controla tentativas e registra o estado.
6. O módulo `portal.py` consulta as pendências, aprova as faturas dentro da alçada e registra protocolos.
7. O módulo `email.py` consolida os resultados e envia o relatório.
8. Os módulos registram logs, arquivos de saída e informações de execução.

## 3.3 Comparativo

| Aspecto | AS-IS | TO-BE |
|---|---|---|
| Entrada de dados | Conferência manual | Leitura automatizada de CSV, Excel e PDF |
| Validação cadastral | Consulta manual | Validação automática de CNPJ e fornecedores |
| Regras financeiras | Interpretação individual | Regras determinísticas configuradas |
| Extração de PDF | Transcrição manual | Extração por Regex |
| Conversão de moedas | Consulta e cálculo manual | Consulta paralela de cotações |
| Lançamento no ERP | Digitação manual | API REST e automação desktop |
| Aprovação | Acesso e preenchimento manual | Selenium com regras de alçada |
| Duplicidade | Conferência manual | Estado persistente e resposta HTTP 409 |
| Evidências | Registros manuais | Logs e capturas de tela |
| Relatórios | Consolidação manual | CSV, XLSX e resumo por e-mail |

---

# 4. Regras de negócio e exceções

## 4.1 Processamento de lotes

O módulo `lote.py` processa:

- `lote_01.csv`
- `lote_02.csv`
- `lote_03.csv`

Os arquivos utilizam ponto e vírgula (`;`) como delimitador.

O robô normaliza os valores monetários, removendo símbolos de moeda e padronizando vírgulas e pontos. Também normaliza datas para `dd/mm/aaaa`.

A validação de CNPJ considera os dígitos verificadores.

### Ordem das regras

| Prioridade | Condição | Resultado |
|---|---|---|
| 1 | Valor inválido ou menor/igual a zero | `ERRO_CRITICO` |
| 2 | CNPJ inválido | `REJEITADO_CADASTRO` |
| 3 | Valor acima de `LIMITE_ALCADA` | `AUDITORIA` |
| 4 | Categoria Marketing e valor acima de `LIMITE_MARKETING` | `AUDITORIA` |
| 5 | Nenhuma regra de rejeição ou auditoria acionada | `APROVADO` |

Quando ocorre `ERRO_CRITICO`, o robô interrompe o processamento do lote atual por meio de `break`.

Os registros restantes recebem o status `NAO_PROCESSADO`.

O resultado é gravado em:

`saida/lote_resultado.csv`

### Tratamento humano

- `REJEITADO_CADASTRO`: exige conferência ou regularização do cadastro do fornecedor.
- `AUDITORIA`: exige análise financeira ou autorização conforme a alçada.
- `ERRO_CRITICO`: exige correção do registro que interrompeu o lote.
- `NAO_PROCESSADO`: exige revisão após a correção do erro crítico.

O robô não deve transformar automaticamente registros rejeitados ou não processados em pagamentos aprovados.

## 4.2 Automação desktop

O módulo `desktop.py` utiliza PyAutoGUI para localizar e interagir com a janela:

`ERP Legado - Contas a Pagar`

Somente registros com status `APROVADO` em `lote_resultado.csv` são considerados para lançamento.

O mecanismo `FAILSAFE = True` permanece habilitado.

São geradas capturas de tela antes e depois das operações em:

`saida/evidencias/`

A automação depende da disponibilidade da janela e das condições visuais do ambiente.

## 4.3 Catálogo de fornecedores

O módulo `catalogo.py` consulta páginas web utilizando:

- `urllib.robotparser`;
- `requests`;
- `BeautifulSoup`.

O robô respeita as restrições do arquivo `/robots.txt`, incluindo:

- Caminhos proibidos, como `/catalogo/interno/`.
- Intervalo de acesso definido por `Crawl-delay`.

O cabeçalho de identificação utilizado é:

`ContaFacilBot/1.0 (RA 6326122)`

São extraídos e organizados 27 produtos, ordenados por `sku`.

O resultado é salvo em:

`saida/catalogo.csv`

## 4.4 Processamento de faturas

O módulo `faturas.py` processa PDFs armazenados em:

`dados/faturas/`

São reconhecidos três leiautes distintos, incluindo documentos de fornecedor estrangeiro com valores em USD e EUR.

A extração é realizada por Regex, seguida de cruzamento com `fornecedores.xlsx`.

As cotações `USD-BRL` e `EUR-BRL` são consultadas em paralelo por meio de:

- `asyncio.gather`;
- `asyncio.to_thread`.

Essa estratégia permite reduzir o tempo aproximado da consulta de 2 segundos para 1 segundo.

### Exceções identificadas

| Ocorrência | Tratamento |
|---|---|
| PDF ilegível | `ARQUIVO_ILEGIVEL` |
| Campo obrigatório ausente | `CAMPO_AUSENTE` |
| Fornecedor não cadastrado | `FORNECEDOR_NAO_CADASTRADO` |
| Número duplicado | `NUMERO_DUPLICADO` |
| Vencimento anterior à emissão | `VENCIMENTO_ANTES_EMISSAO` |
| Valor acima da alçada | `VALOR_ACIMA_ALCADA` |

O relatório Excel possui quatro abas:

- `faturas`: 12 faturas válidas.
- `pendencias`: 3 itens que necessitam de análise.
- `resumo_fornecedor`: consolidação por fornecedor.
- `anomalias`: 1 item identificado com inconsistência.

A aba `pendencias` concentra documentos que não puderam ser processados normalmente. A aba `anomalias` registra inconsistências detectadas durante a análise.

Ambas devem ser avaliadas pelo responsável financeiro antes de qualquer regularização.

## 4.5 Integração com ERP por API

O módulo `erp.py` realiza requisições:

`POST /api/erp/lancamentos`

A autenticação utiliza:

`Authorization: Bearer <token>`

O processamento utiliza uma arquitetura produtor-consumidor com `queue.Queue` e `threading`, executando dois workers.

### Respostas HTTP

| HTTP | Resultado | Comportamento |
|---|---|---|
| 201 | `LANCADO` | Lançamento registrado com sucesso |
| 409 | `JA_LANCADO` | ERP informa que o lançamento já existe |
| 503 | Erro temporário | Nova tentativa por meio do Tenacity |
| 400 | `FALHA` | Erro definitivo, sem repetição |
| 401 | `FALHA` | Falha de autenticação, sem repetição |
| Erro de conexão ou timeout | Erro temporário | Nova tentativa conforme configuração |

O mecanismo de retry utiliza backoff exponencial e respeita `MAX_RETRIES`.

O estado é salvo item a item em:

`estado/estado.json`

O relatório final é:

`saida/lancamentos_erp.csv`

## 4.6 Aprovação no Portal de Fornecedores

O módulo `portal.py` utiliza Selenium em modo headless.

A extração das 13 pendências é realizada por XPath e CSS Selector, com paginação e sincronização por `WebDriverWait`.

O arquivo de extração é:

`saida/portal_pendencias.csv`

### Centros de custo

| Categoria | Código |
|---|---|
| Tecnologia | `CC-100` |
| Limpeza | `CC-200` |
| Logistica | `CC-300` |
| Escritorio | `CC-400` |
| Marketing | `CC-500` |

### Regras de aprovação

| Condição | Resultado |
|---|---|
| Valor menor ou igual a `LIMITE_ALCADA` | Aprovação automatizada |
| Valor acima de `LIMITE_ALCADA` | `AGUARDANDO_HUMANO` |
| Categoria sem centro de custo correspondente | Revisão humana |
| Aprovação concluída | `APROVADA` com protocolo |

O processo de aprovação utiliza:

1. Seleção do centro de custo com `Select`.
2. Preenchimento da observação dentro de um iframe.
3. Confirmação da operação por meio de `alert.accept()`.
4. Abertura de nova aba para consultar o comprovante.
5. Extração do protocolo.
6. Persistência do resultado em `estado.json`.

O arquivo final é:

`saida/portal_aprovacoes.csv`

## 4.7 Resumo por e-mail

O módulo `email.py` consolida os resultados dos arquivos de saída e envia uma mensagem utilizando `smtplib` e `EmailMessage`.

O assunto segue o padrão:

`[RPA ContaFacil] Resumo da execucao`

O arquivo `relatorio_faturas.xlsx` é anexado quando disponível.

---

# 5. Sistemas, credenciais e entradas/saídas

| Sistema ou componente | Finalidade | Entrada / origem | Saída |
|---|---|---|---|
| CLI (`main.py`) | Orquestração | Comandos do operador | Execução dos módulos |
| Configuração | Carregar parâmetros | `.env` e ambiente | Configuração tipada |
| ERP Legado | Lançamento desktop | `lote_resultado.csv` | Evidências em `saida/evidencias/` |
| Catálogo web | Extração de produtos | URL do catálogo e `/robots.txt` | `catalogo.csv` |
| Fornecedores | Validação cadastral | `fornecedores.xlsx` | Dados utilizados na validação |
| Conversão cambial | Cotação USD/BRL e EUR/BRL | APIs de cotação configuradas | Valores convertidos |
| API ERP | Lançamento financeiro | Faturas validadas | `lancamentos_erp.csv` |
| Portal de Fornecedores | Consulta e aprovação | Credenciais e URL do portal | `portal_pendencias.csv` e `portal_aprovacoes.csv` |
| SMTP | Envio de relatórios | Configurações de e-mail | Mensagem enviada |
| Persistência | Controle de execução | `estado.json` | Estado atualizado |
| Logging | Rastreabilidade | Eventos dos módulos | `saida/logs/robo.log` |

## 5.1 Credenciais e variáveis de ambiente

As credenciais são carregadas por `config/settings.py`, que utiliza variáveis de ambiente e arquivo `.env`.

Entre as configurações utilizadas estão:

- `BOT_NAME`
- `RA_ALUNO`
- `MAX_RETRIES`
- `TIMEOUT_SEGUNDOS`
- `MODO_PRODUCAO`
- `LIMITE_ALCADA`
- `LIMITE_MARKETING`
- URLs dos sistemas e serviços externos.
- Credenciais de autenticação do ERP e Portal.
- Configurações SMTP.

A configuração tipada utiliza:

| Tipo | Exemplos |
|---|---|
| `str` | `BOT_NAME`, `RA_ALUNO` |
| `int` | `MAX_RETRIES` |
| `float` | `TIMEOUT_SEGUNDOS`, limites financeiros |
| `bool` | `MODO_PRODUCAO` |

Os valores padrão definidos incluem:

- `LIMITE_ALCADA`: `10000.00`
- `LIMITE_MARKETING`: `5000.00`

O comando `config` mascara segredos com `****`, evitando sua exposição na saída do terminal.

O arquivo `.env` não deve ser versionado no Git.

## 5.2 Arquivos de entrada

| Arquivo | Utilização |
|---|---|
| `lote_01.csv` | Primeiro lote de pagamentos |
| `lote_02.csv` | Segundo lote de pagamentos |
| `lote_03.csv` | Terceiro lote de pagamentos |
| `fornecedores.xlsx` | Cadastro de fornecedores e categorias |
| `dados/faturas/*.pdf` | Documentos financeiros |
| `/robots.txt` | Regras de acesso ao catálogo |
| Páginas do Portal | Dados das faturas e aprovações |

## 5.3 Contratos de saída

| Arquivo | Conteúdo |
|---|---|
| `saida/lote_resultado.csv` | Resultado das validações dos lotes |
| `saida/catalogo.csv` | 27 produtos ordenados por SKU |
| `saida/relatorio_faturas.xlsx` | Faturas, pendências, resumo e anomalias |
| `saida/lancamentos_erp.csv` | Resultado dos lançamentos no ERP |
| `saida/portal_pendencias.csv` | 13 pendências extraídas |
| `saida/portal_aprovacoes.csv` | Resultado das aprovações |
| `estado/estado.json` | Estado persistente do processamento |
| `saida/logs/robo.log` | Registro operacional |
| `saida/evidencias/` | Capturas de tela da automação desktop |

---

# 6. Controles, riscos e divergência de estado

## 6.1 Governança dos limites de alçada

Os limites financeiros devem ser definidos pela gestão financeira da ContaFacil BPO, considerando a política interna de aprovação, o perfil de risco e as responsabilidades de cada função.

O desenvolvedor não deve definir autonomamente os limites de autorização.

A configuração é realizada pelas variáveis de ambiente:

| Variável | Valor padrão | Finalidade |
|---|---:|---|
| `LIMITE_ALCADA` | R$ 10.000,00 | Limite geral de aprovação |
| `LIMITE_MARKETING` | R$ 5.000,00 | Limite específico para Marketing |

A alteração pode ser realizada no `.env`, sem modificar o código-fonte.

Recomenda-se que alterações sejam autorizadas formalmente, registradas e auditáveis.

## 6.2 Segregação de funções

Um risco relevante da solução é a concentração de atividades financeiras no mesmo robô.

O sistema automatiza tanto o lançamento de pagamentos e faturas quanto a aprovação de documentos no Portal de Fornecedores.

Em um ambiente corporativo, essa concentração pode contrariar o princípio de segregação de funções.

### Riscos identificados

- Um mesmo processo automatizado pode registrar e aprovar uma obrigação financeira.
- Uma configuração incorreta pode permitir aprovações acima da alçada pretendida.
- Uma alteração indevida no código pode modificar critérios de aprovação.
- A utilização de uma única identidade de automação pode dificultar a identificação de responsabilidades.
- Um erro operacional pode afetar diferentes etapas do ciclo financeiro.

### Controles recomendados à ContaFacil BPO

1. Separar as identidades de serviço utilizadas para lançamento e aprovação.
2. Exigir aprovação humana para valores acima dos limites estabelecidos.
3. Implementar dupla autorização para operações financeiras sensíveis.
4. Manter logs de auditoria com identificação do documento, usuário, data e resultado.
5. Restringir permissões de API e Portal ao menor privilégio necessário.
6. Controlar alterações nas regras de alçada.
7. Realizar conciliação periódica entre ERP, Portal e estado local.
8. Submeter alterações do robô a revisão técnica e aprovação formal.

**Recomendação:** em produção, a aprovação financeira deve permanecer sob responsabilidade de uma identidade ou função independente daquela que executa os lançamentos.

## 6.3 Prevenção de duplicidade

A solução utiliza dois mecanismos principais.

### Estado persistente

O arquivo `estado/estado.json` mantém registros dos itens já processados.

No ERP, os estados `LANCADO` e `JA_LANCADO` impedem que o robô envie novamente uma fatura que já esteja registrada localmente.

No Portal, o status `APROVADA` permite reutilizar o centro de custo e o protocolo previamente armazenados.

### Resposta HTTP 409

A API do ERP pode retornar HTTP 409 quando identifica um lançamento já existente.

O robô interpreta essa resposta como:

`JA_LANCADO`

Essa resposta complementa o controle local, evitando duplicidades no sistema de destino.

## 6.4 Divergência entre estado local e sistema-alvo

A persistência local melhora a continuidade do processamento, mas não garante que o ERP ou Portal mantenham permanentemente os registros.

Considere a seguinte situação:

1. O robô realiza um lançamento no ERP.
2. O ERP confirma o lançamento com HTTP 201.
3. O robô salva `LANCADO` no `estado.json`.
4. Posteriormente, um operador apaga manualmente o lançamento no ERP.
5. Na próxima execução, o estado local continua indicando `LANCADO`.

Nesse cenário, o robô pode considerar o item já processado e classificá-lo como `JA_LANCADO`, sem realizar uma nova consulta ao ERP.

O mesmo problema pode ocorrer no Portal.

Se uma aprovação for apagada manualmente, mas o `estado.json` continuar registrando `APROVADA`, o robô poderá reutilizar o protocolo local sem verificar se a aprovação ainda existe no sistema.

### Consequências

- Divergência entre o histórico local e o sistema oficial.
- Relatórios que não representam a situação atual do ERP ou Portal.
- Pagamentos que deixam de ser reenviados após exclusão manual.
- Protocolos locais que não correspondem a registros ativos.

### Tratamento recomendado

A ContaFacil BPO deve implementar um procedimento formal de reconciliação.

As ações recomendadas são:

1. Consultar o ERP e o Portal antes de considerar um registro definitivamente processado.
2. Comparar identificadores, valores, documentos e protocolos.
3. Identificar registros locais sem correspondência no sistema-alvo.
4. Submeter divergências à aprovação do responsável financeiro.
5. Corrigir o estado local somente após a validação da situação real.

O parâmetro `--limpar-estado` permite iniciar uma execução sem o histórico local, mas não deve ser utilizado como procedimento automático de reconciliação.

A exclusão do estado pode fazer com que o robô tente reenviar registros que continuam existentes no sistema-alvo.

Por isso, a execução com `--limpar-estado` deve ocorrer somente após conferência e autorização.

---

# 7. Monitoramento, evidências e auditoria

O projeto utiliza `RotatingFileHandler` para controlar o crescimento dos arquivos de log.

Configuração:

- Arquivo: `saida/logs/robo.log`
- Tamanho máximo: 1 MB.
- Backups: 3 arquivos.
- Rotação automática.

Também são utilizadas capturas de tela na etapa desktop.

Esses recursos permitem identificar falhas, acompanhar a execução e preservar evidências operacionais.

## 7.1 Testes

O projeto possui 27 testes unitários em:

`tests/test_lote.py`

A execução é realizada com:

`pytest`

Os testes verificam as regras de processamento do módulo de lotes.

---

# 8. Conclusão

O projeto ContaFacil BPO demonstra a aplicação de conceitos de automação robótica de processos em um fluxo financeiro com múltiplas fontes de dados e sistemas externos.

A arquitetura modular permite separar responsabilidades, facilitar manutenção e reduzir o acoplamento entre as etapas.

A utilização de validações determinísticas, processamento assíncrono, concorrência controlada, persistência de estado, automação web e desktop e integração por API demonstra a aplicação prática de diferentes recursos do ecossistema Python.

A solução também evidencia que a automação financeira não deve eliminar os mecanismos de controle humano. Situações excepcionais, inconsistências cadastrais e operações acima dos limites de autorização continuam exigindo análise e responsabilidade da equipe financeira.

**Responsável pelo desenvolvimento:** Enzo Perez Martinez  
**RA:** 6326122  
**Projeto acadêmico:** ContaFacil BPO
