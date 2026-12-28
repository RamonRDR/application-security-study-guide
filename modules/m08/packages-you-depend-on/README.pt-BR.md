# Pacotes de que você depende

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Conferir se os pacotes têm falhas conhecidas e decidir o que atualizar primeiro

## Pré-requisitos

[Ferramentas que leem código](../tools-that-read-code/README.pt-BR.md), com o ambiente `.venv-tools`.

## Conceitos

Você escreveu cerca de mil linhas do portal. O FastAPI, o Jinja2 e os outros trazem muitas mais, e uma falha ali é uma falha do seu portal. Você não as escreveu, mas pode saber quando alguém publica uma falha nelas e decidir o que fazer.

Duas perguntas são parecidas e têm ferramentas diferentes:

- **Este é o mesmo arquivo que testamos?** Os hashes do M00 respondem. Um arquivo mudado no caminho é recusado, e um pacote que não está na lista não entra por acidente.
- **Esta versão tem uma falha conhecida?** Uma ferramenta como o pip-audit compara cada nome e versão com uma lista pública. A resposta muda com o dia, mesmo que o seu código não mude.

Nenhuma das duas vê uma falha que ninguém publicou, nem um pacote que era nocivo desde o primeiro dia. Por isso um pacote novo é uma decisão, como na [cadeia de suprimentos de software](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/security/10-software-supply-chain/README.pt-BR.md), opcional.

Quando há vários achados, ordene por quatro fatos:

- **Alcance.** O seu portal chama a parte com a falha, com dados de um visitante? Precisa de login?
- **Severidade.** O que o atacante ganha? O número publicado é sobre um caso geral, e não sobre o seu portal.
- **Exploração conhecida.** Alguém já está usando? A CISA mantém um [catálogo](https://www.cisa.gov/known-exploited-vulnerabilities) delas, e o [EPSS](https://www.first.org/epss/) estima a chance para os próximos 30 dias.
- **Custo.** Uma atualização pequena que passa nos testes pode ir hoje. Uma versão maior nova precisa de um plano, e talvez de uma proteção temporária até lá.

## Exemplos

Audite os pacotes que o portal usa quando roda:

```bash
.venv-tools/bin/pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
```

Para ver achados sem nenhum perigo, crie `old-versions.txt` com estas duas linhas. O arquivo só é lido pela ferramenta. **Nunca o instale**:

```text
jinja2==3.1.5
python-multipart==0.0.29
```

```bash
.venv-tools/bin/pip-audit --no-deps --disable-pip --aliases on --desc off -r old-versions.txt
```

## Resultados esperados

Em 28 de dezembro de 2026, o primeiro comando respondeu `No known vulnerabilities found`. O seu pode responder outra coisa, e a ideia é essa: a lista cresce todo dia. O segundo achou isto, no mesmo dia (tiramos dois avisos e as linhas repetidas):

```text
Name             Version ID              Fix Versions Aliases
---------------- ------- --------------- ------------ -----------------------------------
jinja2           3.1.5   PYSEC-2026-1471 3.1.6        GHSA-cpwx-vrp4-4pq7, CVE-2025-27516
python-multipart 0.0.29  PYSEC-2026-3040 0.0.31       CVE-2026-53540, GHSA-v9pg-7xvm-68hf
python-multipart 0.0.29  PYSEC-2026-3036 0.0.30       GHSA-5rvq-cxj2-64vf, CVE-2026-53539
python-multipart 0.0.29  PYSEC-2026-3037 0.0.30       GHSA-6jv3-5f52-599m, CVE-2026-53538
```

A ferramenta mostrou cada achado duas vezes, então o total que ela imprimiu, 8, significa 4 falhas. Uma falha tem vários nomes, porque listas diferentes a numeram. Os dois comandos terminam com um código: 0 sem achados e 1 com eles.

## Erros comuns

Ordenar só pelo número da severidade: uma "crítica" em uma parte que você nunca chama pode esperar por uma "média" na página de login. Atualizar tudo de uma vez com `--fix`: quando algo quebra, você não sabe qual pacote foi. Atualizar sem ler o que mudou. Ignorar um achado para sempre, sem motivo e sem data. Auditar só o `runtime.txt` e esquecer que os pacotes dos testes também rodam na sua máquina.

## Segurança

Para conhecer uma falha de um pacote, leia a página dela e olhe o seu código. Não instale a versão antiga e não execute um programa da internet que "prova" a falha. A auditoria envia os nomes e as versões dos seus pacotes para um serviço público, então pergunte antes de fazer isso com pacotes privados.

## Atividade guiada

1. Imagine que o portal usa as duas versões antigas. Execute o último comando com `--desc on` e leia cada descrição. Para cada uma das quatro falhas, procure no seu `app` e escreva o alcance. Dicas: quem lê os formulários do portal, e é preciso login para isso? Ainda existe uma sandbox de templates?
2. Escreva a ordem em que você atualizaria, com uma frase de motivo para cada passo, e o que você faz antes e depois de cada atualização.
3. Copie a linha do `h11` e o segundo hash dele de `requirements/runtime.txt` para `changed.txt`, em uma só linha, e mude o último dígito do hash. Preveja a resposta do comando abaixo. A qual das duas perguntas desta aula ele responde?

```bash
.venv-tools/bin/python -m pip install --dry-run --no-deps --require-hashes -r changed.txt
```

Compare com a [resposta](../answers/README.pt-BR.md#pacotes-de-que-você-depende).

## Resumo

Os hashes dizem que o arquivo é o mesmo, e a auditoria diz o que se sabe sobre ele hoje. Repita a auditoria mesmo quando o código não muda. Ordene os achados por alcance, severidade, exploração conhecida e custo, leia antes de atualizar e dê um motivo e uma data ao que espera.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Ferramentas que leem código](../tools-that-read-code/README.pt-BR.md) · [Próxima: Uma lista de componentes](../a-list-of-components/README.pt-BR.md)
