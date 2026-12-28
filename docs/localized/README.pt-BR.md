# Application Security Study Guide

[English](../../README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

<div align="center">

### Estude. Entenda. Pratique.

<img src="../assets/learning-hub/banner.png" alt="Ramon Rodriguez Learning Hub, Application Security Study Guide. Escudo magenta com um sinal de certo dentro de chaves de código e hexágono ciano, com um livro aberto. Estude. Entenda. Pratique." width="100%" />

<p align="center"><strong>Escolha seu idioma</strong><br/><sub>Disponível em 3 idiomas</sub></p>
<p align="center">
  <a href="../../README.md"><img src="../assets/language-badges/language-en-v2.svg" alt="English (EN)" width="207" height="34" /></a>
  <a href="README.pt-BR.md"><img src="../assets/language-badges/language-pt-br-v2.svg" alt="Português do Brasil (PT-BR)" width="207" height="34" /></a>
  <a href="README.es.md"><img src="../assets/language-badges/language-es-v2.svg" alt="Español (ES)" width="207" height="34" /></a>
</p>

<!-- learning-hub:start -->
<p align="center"><strong>Ramon Rodriguez Learning Hub</strong><br/><sub>Estude. Entenda. Pratique.</sub></p>
<p align="center"><a href="https://github.com/RamonRDR/learning-hub/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/badge-pt-br.svg" alt="Explore o Learning Hub" width="207" height="34" /></a></p>
<p align="center">
  <a href="https://github.com/RamonRDR/python-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-python-pt-br.svg" alt="Estude Python" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/git-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-git-pt-br.svg" alt="Estude Git" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/sql-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-sql-pt-br.svg" alt="Estude SQL" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/terminal-cli-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-terminal-pt-br.svg" alt="Estude Terminal" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/http-api-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-http-api-pt-br.svg" alt="Estude HTTP &amp; API" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/fastapi-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-fastapi-pt-br.svg" alt="Estude FastAPI" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/software-testing-study-guide/blob/main/docs/localized/README.pt-BR.md"><img src="../assets/learning-hub/study-software-testing-pt-br.svg" alt="Estude Software Testing" width="207" height="34" /></a>
  <a href="README.pt-BR.md" title="Guia atual"><img src="../assets/learning-hub/study-application-security-pt-br.svg" alt="Estude Application Security (Guia atual)" width="207" height="34" /></a>
  <br/><sub>Guia atual: Application Security</sub>
</p>
<p align="center"><a href="../specs/project-foundation/overlap-map.pt-BR.md">O que os outros guias já ensinam</a></p>
<!-- learning-hub:end -->

<p align="center"><sub>Criado e mantido por Ramon Rodriguez</sub></p>
<p align="center">
  <a href="https://www.linkedin.com/in/ramon-e-rodriguez/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-0A66C2" /></a>
  <a href="https://ramonrodriguez.com.br/"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-334155" /></a>
  <a href="https://rdrlabs.com.br/"><img alt="RDR Labs" src="https://img.shields.io/badge/RDR%20Labs-0F766E" /></a>
  <a href="https://github.com/RamonRDR"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-24292F" /></a>
</p>

<hr />

<!-- technical-badges:start -->
<p align="center"><strong>Tecnologia e integração contínua</strong></p>
<p align="center">
  <a href="../../.github/workflows/quality.yml"><img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB" /></a>
  <a href="../adr/0010-platform-compatibility.pt-BR.md"><img alt="CI runners Ubuntu · Windows" src="https://img.shields.io/badge/CI%20runners-Ubuntu%20%C2%B7%20Windows-334155" /></a>
  <a href="../../LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/workflows/quality.yml"><img alt="GitHub Actions Quality" src="https://github.com/RamonRDR/application-security-study-guide/actions/workflows/quality.yml/badge.svg?branch=main" /></a>
</p>

<hr />

<p align="center"><strong>Ferramentas e dependências</strong></p>
<p align="center">
  <a href="../../stockgate/requirements/runtime.in"><img alt="FastAPI 0.169.1" src="https://img.shields.io/badge/FastAPI-0.169.1-176B87" /></a>
  <a href="../../stockgate/requirements/runtime.in"><img alt="Jinja2 3.1.6" src="https://img.shields.io/badge/Jinja2-3.1.6-176B87" /></a>
  <a href="../../stockgate/requirements/runtime.in"><img alt="Uvicorn 0.58.0" src="https://img.shields.io/badge/Uvicorn-0.58.0-176B87" /></a>
  <a href="../../stockgate/1.0/app/database.py"><img alt="SQLite comes with Python" src="https://img.shields.io/badge/SQLite-comes%20with%20Python-176B87" /></a>
  <a href="../adr/0003-dependency-policy.pt-BR.md"><img alt="Actions full commit SHA" src="https://img.shields.io/badge/Actions-full%20commit%20SHA-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Testes e execução</strong></p>
<p align="center">
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Repository tests 120 PASS" src="https://img.shields.io/badge/Repository%20tests-120%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Stockgate 1.0 tests 256 PASS" src="https://img.shields.io/badge/Stockgate%201.0%20tests-256%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Exercise proofs 166 PASS" src="https://img.shields.io/badge/Exercise%20proofs-166%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Proved quizzes 16 PASS" src="https://img.shields.io/badge/Proved%20quizzes-16%20PASS-2E7D32" /></a>
</p>

<hr />

<p align="center"><strong>Documentação e integridade do repositório</strong></p>
<p align="center">
  <a href="../curriculum.pt-BR.md"><img alt="Documentation EN · PT-BR · ES" src="https://img.shields.io/badge/Documentation-EN%20%C2%B7%20PT--BR%20%C2%B7%20ES-176B87" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Curriculum PASS" src="https://img.shields.io/badge/Curriculum-PASS-2E7D32" /></a>
  <a href="../learning-hub/handoff.pt-BR.md"><img alt="Integration contract schema 1" src="https://img.shields.io/badge/Integration%20contract-schema%201-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Engenharia e desenvolvimento</strong></p>
<p align="center">
  <a href="../../projects/search-without-injection/README.pt-BR.md"><img alt="Practical projects 8" src="https://img.shields.io/badge/Practical%20projects-8-A21CAF" /></a>
  <a href="../../reference/README.pt-BR.md"><img alt="Reference entries 100" src="https://img.shields.io/badge/Reference%20entries-100-A21CAF" /></a>
  <a href="../specs/project-foundation/specification.pt-BR.md"><img alt="SDD Specifications" src="https://img.shields.io/badge/SDD-Specifications-A21CAF" /></a>
</p>

<sub>Registro verificado: <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959">GitHub Actions run 52395621959</a>, main d5bda17, árvore aecb788f, 28/12/2026 UTC. Os números são dessa execução no Ubuntu, não ao vivo. No Windows, os defeitos plantados dos exercícios não rodam. Os grupos são diferentes: não some os números.</sub>
<!-- technical-badges:end -->

</div>

Um guia gratuito e independente de segurança defensiva de aplicações para quem desenvolve backend, em inglês, português e espanhol. Você recebe um portal com falhas plantadas. Prova cada falha com um teste, corrige a causa e mostra que o ataque parou, sempre na sua própria máquina. O projeto é o Stockgate, o portal de fornecedores de uma empresa fictícia, com Python, FastAPI e SQLite.

> **Aviso:** a pasta `stockgate` e os exercícios têm falhas de propósito. Execute-os só na sua máquina, nunca os publique e nunca teste um sistema sem a permissão do dono.

**Estado:** em desenvolvimento. Os 12 módulos estão publicados, e a versão 1.0.0 ainda não foi lançada.

## Como estudar

Comece pelo M00 e siga a ordem da tabela abaixo. O [currículo completo](../curriculum.pt-BR.md) lista todas as entradas. Você trabalha na sua própria cópia do primeiro portal, que tem 22 falhas, e a deixa mais segura a cada aula. A pasta `stockgate` tem o código pronto de sete etapas, então você pode comparar com o seu ou recomeçar de qualquer ponto. Depois de uma correção, um [verificador](../../practice/check.py) ataca a sua cópia e então a usa dos jeitos normais, porque uma defesa que quebra o portal não é uma correção. Só depois abra as respostas do módulo.

Depois das aulas, use o M09 para os projetos, o M10 para consulta e o M11 para quizzes, desafios e simulados de entrevista.

## Pré-requisitos

Você precisa do básico de Python, SQL, HTTP, FastAPI e testes automatizados. O guia não ensina isso de novo: a página [O que os outros guias já ensinam](../specs/project-foundation/overlap-map.pt-BR.md) diz onde revisar cada assunto. Git, containers e GitHub Actions ajudam em algumas aulas.

Para fazer os exercícios, você precisa de Python 3.12 ou mais recente, Git e um navegador atual. A aula [Preparar o ambiente](../../modules/m00/preparing-the-environment/README.pt-BR.md) mostra cada passo. O SQLite vem com o Python, então não há servidor de banco de dados para instalar. Nenhuma conta ou serviço pago é necessário, e os dados são fictícios. Também dá para ler todas as aulas sem instalar nada.

O CI ataca todas as etapas do Stockgate e testa os exercícios no Ubuntu e no Windows. As aulas foram seguidas passo a passo só no Linux, e o macOS não foi testado. Nenhum verificador prova que um sistema é seguro: cada um só procura as falhas que conhece.

## Trilha de estudo

<table align="center">
<thead><tr><th scope="col">ID</th><th scope="col">Módulo</th><th scope="col">Primeira entrada</th><th scope="col">Entradas</th></tr></thead>
<tbody>
  <tr><td>M00</td><td>Primeiros passos</td><td><a href="../../modules/m00/what-is-application-security/README.pt-BR.md">O que é segurança de aplicações</a></td><td align="right">7</td></tr>
  <tr><td>M01</td><td>Modelagem de ameaças</td><td><a href="../../modules/m01/what-is-worth-protecting/README.pt-BR.md">O que vale proteger</a></td><td align="right">8</td></tr>
  <tr><td>M02</td><td>Entradas e injeção</td><td><a href="../../modules/m02/data-that-becomes-code/README.pt-BR.md">Dados que viram código</a></td><td align="right">8</td></tr>
  <tr><td>M03</td><td>Identidade e sessões</td><td><a href="../../modules/m03/limiting-password-guesses/README.pt-BR.md">Limitar tentativas de senha</a></td><td align="right">8</td></tr>
  <tr><td>M04</td><td>Controle de acesso</td><td><a href="../../modules/m04/the-order-of-someone-else/README.pt-BR.md">O pedido de outra pessoa</a></td><td align="right">8</td></tr>
  <tr><td>M05</td><td>Defesas do navegador</td><td><a href="../../modules/m05/what-the-browser-trusts/README.pt-BR.md">No que o navegador confia</a></td><td align="right">7</td></tr>
  <tr><td>M06</td><td>Criptografia e segredos</td><td><a href="../../modules/m06/choosing-the-right-tool/README.pt-BR.md">Hash, assinatura ou cifra</a></td><td align="right">7</td></tr>
  <tr><td>M07</td><td>Arquivos e integrações</td><td><a href="../../modules/m07/receiving-files/README.pt-BR.md">Receber arquivos</a></td><td align="right">8</td></tr>
  <tr><td>M08</td><td>Verificação e resposta</td><td><a href="../../modules/m08/tools-that-read-code/README.pt-BR.md">Ferramentas que leem código</a></td><td align="right">7</td></tr>
  <tr><td>M09</td><td>Projetos práticos</td><td><a href="../../projects/search-without-injection/README.pt-BR.md">Busca sem injeção</a></td><td align="right">8</td></tr>
  <tr><td>M10</td><td>Referência de segurança</td><td><a href="../../reference/threats-and-risk/README.pt-BR.md">Ameaças e risco</a></td><td align="right">12</td></tr>
  <tr><td>M11</td><td>Prática e entrevistas técnicas</td><td><a href="../../quizzes/junior/README.pt-BR.md">Quiz Junior</a></td><td align="right">8</td></tr>
</tbody>
</table>

Módulos: 12 · Entradas: 96 · Projetos: 8 · Quizzes: 36 · Desafios: 12 · Perguntas técnicas: 24 · Simulados: 3

## Prática e entrevistas

- **Projetos:** [Busca sem injeção](../../projects/search-without-injection/README.pt-BR.md) é o primeiro de oito, cada um com rubrica e solução separada.
- **Quizzes:** [Junior](../../quizzes/junior/README.pt-BR.md) · [Mid-level](../../quizzes/mid/README.pt-BR.md) · [Senior](../../quizzes/senior/README.pt-BR.md)
- **Desafios:** [doze serviços com falhas para corrigir](../../challenges/README.pt-BR.md), com um verificador.
- **Entrevistas:** [perguntas técnicas](../../interviews/questions/README.pt-BR.md) e simulados: [Junior](../../interviews/mocks/junior/README.pt-BR.md) · [Mid-level](../../interviews/mocks/mid/README.pt-BR.md) · [Senior](../../interviews/mocks/senior/README.pt-BR.md)

Os níveis são metas de estudo, sem promessa de emprego nem de certificação.

## Identidade visual

A [identidade visual V1](../assets/learning-hub/README.pt-BR.md) tem a marca, os créditos e os arquivos para baixar.

## Mais sobre o guia

- [Roadmap](../roadmap.pt-BR.md)
- [Entrega para o Learning Hub](../learning-hub/handoff.pt-BR.md)
- [Especificação](../specs/project-foundation/specification.pt-BR.md)
- [O que os outros guias já ensinam](../specs/project-foundation/overlap-map.pt-BR.md)
- [Como contribuir](CONTRIBUTING.pt-BR.md)
- [Licença MIT](../../LICENSE)

Ramon Rodriguez mantém este projeto independente. A Nortefrio, os fornecedores e as pessoas dos exemplos são inventados.
