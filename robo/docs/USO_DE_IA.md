
# Declaração de Uso de Inteligência Artificial
## Projeto ContaFacil BPO — Automação de Contas a Pagar

**Aluno:** Enzo Perez Martinez  
**RA:** 6326122  
**Projeto acadêmico:** ContaFacil BPO  
**Linguagem:** Python 3.10+

---

# 1. Objetivo

Este documento registra a utilização de ferramentas de Inteligência Artificial como apoio ao desenvolvimento do projeto ContaFacil BPO.

O assistente de IA utilizado foi o **Google Gemini**, empregado como ferramenta de suporte técnico durante atividades de desenvolvimento, revisão, diagnóstico e organização da documentação.

A utilização da ferramenta teve caráter auxiliar, não substituindo a análise, as decisões técnicas e a responsabilidade do aluno sobre o código produzido.

# 2. Aplicações da Inteligência Artificial

## 2.1 Revisão da arquitetura modular

O Gemini foi utilizado como apoio na revisão da organização do projeto, contribuindo para:

- Análise da separação de responsabilidades entre módulos.
- Revisão da estrutura de diretórios.
- Organização das funções e importações.
- Identificação de oportunidades de melhoria na comunicação entre componentes.
- Avaliação da sequência de execução do orquestrador principal.

A arquitetura foi organizada em módulos independentes, centralizando a configuração em `config/settings.py` e a execução em `main.py`.

## 2.2 Diagnóstico de configuração e problemas de desenvolvimento

A ferramenta também foi utilizada para auxiliar na identificação e correção de problemas relacionados ao ambiente de desenvolvimento.

Entre os assuntos analisados:

- Diagnóstico de erros de configuração.
- Revisão de variáveis de ambiente.
- Verificação do caminho e carregamento do arquivo `.env`.
- Análise de problemas de importação.
- Identificação de inconsistências de indentação e sintaxe.
- Interpretação de alertas do Flake8.
- Revisão de padrões de organização e qualidade do código.

O apoio foi utilizado para compreender as causas dos problemas e avaliar possíveis correções.

## 2.3 Revisão da automação Selenium

O Gemini foi utilizado como apoio na conferência dos requisitos de sincronização e interação com o Portal de Fornecedores.

Foram analisados:

- Seletores CSS e XPath.
- Identificação de elementos HTML.
- Utilização de `WebDriverWait`.
- Aplicação de `expected_conditions`.
- Seleção de opções com `Select`.
- Interação com iframes.
- Tratamento de alertas de confirmação.
- Gerenciamento de múltiplas abas.
- Extração de protocolos de aprovação.

Também foi considerada a necessidade de evitar `time.sleep()`, priorizando esperas explícitas baseadas nas condições reais da interface.

## 2.4 Estruturação da documentação técnica

A Inteligência Artificial foi utilizada como apoio para organizar e redigir a documentação do projeto.

Os documentos estruturados foram:

- `docs/PDD.md`: Documento de Desenho do Processo, contendo viabilidade, fluxos AS-IS e TO-BE, regras de negócio, riscos e controles.
- `README.md`: documentação de instalação, configuração, arquitetura, execução, decisões técnicas e limitações.
- `docs/USO_DE_IA.md`: registro transparente da utilização de ferramentas de IA.

A ferramenta auxiliou na organização das informações, padronização da linguagem técnica e estruturação dos conteúdos em Markdown.

# 3. Responsabilidade e validação humana

A utilização do Gemini não elimina a responsabilidade do desenvolvedor sobre a solução.

As sugestões fornecidas pela ferramenta devem ser avaliadas antes de sua incorporação ao projeto.

Cabe ao aluno:

- Compreender o funcionamento do código.
- Verificar se as sugestões atendem aos requisitos do exercício.
- Validar a sintaxe e a lógica das implementações.
- Executar testes e analisar os resultados.
- Corrigir inconsistências identificadas.
- Garantir que a documentação corresponda às funcionalidades efetivamente desenvolvidas.

A ferramenta foi utilizada como apoio à aprendizagem e ao desenvolvimento, não como substituta do conhecimento técnico necessário para construir e manter a automação.

# 4. Considerações finais

A utilização de Inteligência Artificial contribuiu para apoiar o desenvolvimento do projeto ContaFacil BPO, especialmente nas atividades de revisão de arquitetura, diagnóstico de problemas, conferência de requisitos técnicos e organização documental.

O uso da ferramenta permitiu discutir alternativas de implementação e aprofundar a compreensão de tecnologias utilizadas no projeto, como Python, Selenium, Requests, Tenacity, threading e configuração por variáveis de ambiente.

As decisões finais de implementação, validação e responsabilidade pelo projeto permanecem atribuídas ao aluno.

---

**Ferramenta de IA utilizada:** Google Gemini  
**Desenvolvedor:** Enzo Perez Martinez  
**RA:** 6326122  
**Projeto:** ContaFacil BPO — Automação de Contas a Pagar
