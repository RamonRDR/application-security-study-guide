# Contratos preliminares

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Versão 0.1.0. Nenhuma integração está ativa.

## Manifesto do currículo

O [manifesto](../../../../curriculum/manifest.json) é o inventário planejado, conferido com o seu [schema](../../../../schemas/curriculum-manifest.schema.json).

- Os IDs das entradas seguem `mNN.semantic-slug` e não mudam com títulos ou traduções.
- A ordem é a de navegação. Os pré-requisitos só apontam para módulos e entradas anteriores, então ciclos são impossíveis.
- Títulos e objetivos existem em `en`, `pt-BR` e `es`, com o mesmo número de objetivos.
- Um caminho planejado ainda não pode existir. Uma entrada publicada precisa dos três arquivos, e uma aula publicada também precisa da estrutura fixa de seções.

## Referência

Doze categorias, com 100 registros no total. O número de registros de cada categoria é o `targetEntries` do manifesto. Cada categoria é uma página de [`reference`](../../../../reference/README.pt-BR.md), e cada registro tem um título único e estes campos, nesta ordem: para que serve, forma, exemplo, cuidado e links para a aula e para uma página oficial. Os títulos e o código são iguais nos três idiomas. [`tests/test_reference.py`](../../../../tests/test_reference.py) prova este contrato.

## Stockgate

O [Stockgate](../../../../stockgate/0.1/app/main.py) guarda o banco e os documentos na pasta de `STOCKGATE_DATA`, ou em `data`. `GET /health` devolve 200 e a versão. A versão tem uma só fonte, `app/__init__.py`, e começa com o nome da pasta da etapa. Qualquer outra máquina ou nome de host recebe 403. A [lista de falhas](../../../../stockgate/flaws.json) tem os campos `id`, `module`, `fixedIn` e `owasp`; cada falha aberta é marcada no código com `PLANTED FLAW:` e o ID dela, e uma etapa seguinte remove a marca junto com a falha. A partir da etapa 0.6, `STOCKGATE_FEED_KEYS`, `STOCKGATE_CARRIER_KEYS` e `STOCKGATE_CARRIERS` dão as chaves e as transportadoras conhecidas, e sem elas o portal recusa. A etapa 1.0 escreve uma linha JSON para cada evento de segurança em `events/<day>.jsonl`, na mesma pasta, e `python -m app.alerts` lê esses arquivos. O `.github/workflows/security.yml` dela é um exemplo para ler, e o GitHub não o executa dali.

## Prática

[`practice/check.py`](../../../../practice/check.py) recebe o ID de uma falha, ou um módulo, e confere a cópia do Stockgate do aluno na pasta atual. Ele inicia cópias novas desse portal em `127.0.0.1`, com dados temporários e sem confiar nos cabeçalhos de um proxy. Primeiro executa o ataque de cada falha e depois os usos de [`practice/uses.py`](../../../../practice/uses.py). Mostra cada problema e termina com 1 quando existe algum. Um ataque que não pôde ser tentado, ou que terminou em um erro interno, também é um problema. Ele executa o código do aluno, sempre na máquina do aluno: o CI nunca faz isso.

[`practice/fixes.json`](../../../../practice/fixes.json) tem exemplos de correção, certos e errados, com os problemas exatos que cada um deve causar. `scripts/security_smoke.py` prova esses exemplos no CI e também que toda etapa passa nos usos normais.

## Projetos e avaliações

O [`practice/exercise.py`](../../../../practice/exercise.py) inicia um projeto ou um desafio em uma pasta nova e o confere. Ele copia o trabalho, executa ali os testes fixos do exercício e nunca muda a pasta do aluno. O `test_attacks.py` tenta a falha e o `test_uses.py` usa o serviço normalmente, então uma correção que quebra a função é recusada. Quando o exercício pede testes, ele também planta defeitos e espera que os testes do aluno os percebam. Em um documento, ele só procura partes em aberto. Ele executa o código daquela pasta, então use-o só com o seu próprio trabalho.

Cada `exercise.json` indica a etapa, quando há uma, os problemas do início e os defeitos plantados, com os testes que precisam falhar. O [`scripts/practice_contract.py`](../../../../scripts/practice_contract.py) prova tudo isso. Os arquivos errados de propósito dizem isso nas primeiras linhas. O [`scripts/projects.py`](../../../../scripts/projects.py) compara as páginas dos projetos com os arquivos.

Os arquivos de [`assessments`](../../../../assessments/quizzes.json) são a fonte de `quizzes`, `challenges` e `interviews`. Ninguém edita essas páginas à mão: `python -m scripts.assessments --write` as cria, e o CI recusa uma página diferente. Cada registro tem um ID que não muda e pelo menos uma aula.

## Learning Hub

Um site usa um único commit aprovado, com um lock que ele mesmo guarda. O [contrato](../../../../integration/contract.json) lista os arquivos de dados e os caminhos congelados, a [página de entrega](../../../learning-hub/handoff.pt-BR.md) tem as regras, e o [consumidor de referência](../../../../scripts/consumer.py) as aplica. O CI confere que ele recusa cada caso inválido.
