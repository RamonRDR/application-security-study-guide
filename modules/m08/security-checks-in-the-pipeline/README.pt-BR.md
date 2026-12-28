# Verificações de segurança no pipeline

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escolher que verificações de segurança barram uma mudança e quais só informam

## Pré-requisitos

[Uma lista de componentes](../a-list-of-components/README.pt-BR.md). Nesta aula você só lê o workflow: a sua pasta não está no GitHub, e nada aqui pede para você colocá-la lá.

## Conceitos

Agora você tem testes, um analisador, uma auditoria e uma lista de componentes. Todos dependem de alguém lembrar de executá-los, e as pessoas esquecem mais no dia da pressa. Então um pipeline os executa a cada mudança. Aí vem a pergunta mais difícil: quando uma verificação falha, a mudança para?

Parar tem um preço. Uma verificação que barra mudanças boas ensina as pessoas a contorná-la, e aí ela também não barra as ruins. Uma verificação pode barrar quando as três respostas são sim:

1. O resultado depende só da mudança? O mesmo código deve dar a mesma resposta hoje e amanhã.
2. Quem fez a mudança consegue corrigir agora, naquela mudança?
3. Uma falha da verificação é quase sempre um problema real?

Todo o resto informa. Mas informação sem leitor é ruído, então cada verificação que só informa precisa do nome de quem lê e do prazo.

## Exemplos

Abra `stockgate/1.0/.github/workflows/security.yml` no clone. Ele tem dois jobs. Estes são os comandos que decidem:

| Job | Comando | Depende de | Decisão |
|---|---|---|---|
| `checks` | `python -m pytest -q` | Da mudança | Barra |
| `checks` | `bandit -q -r app` | Da mudança | Barra |
| `packages` | `pip-audit` em `runtime.txt` | Da lista pública daquele dia | Informa |

Por que a auditoria só informa? Se ela barrasse mudanças, uma falha publicada hoje de manhã pararia um colega que só corrige um texto, e a correção pode nem existir ainda. Pelo mesmo motivo, a auditoria também roda toda segunda-feira: um pacote sem nenhuma mudança pode ter uma falha conhecida nova.

O arquivo não diz qual job é obrigatório. Isso é uma configuração do repositório, os [required status checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) de uma branch protegida. Sem ela, os dois jobs só informam.

O pipeline executa código de outras pessoas, então também é um alvo. Procure estas linhas:

- `permissions: contents: read`: um job atacado não consegue mudar o repositório.
- `uses: actions/checkout@` e 40 caracteres: exatamente este código, e não um nome como `v7`, que o dono pode mover.
- `persist-credentials: false`: o token do job não fica disponível para as próximas etapas.
- `--require-hashes` e `timeout-minutes`: os pacotes que testamos, e um fim para um job travado.

Os comandos são os mesmos que você tem, então execute o job obrigatório na sua máquina:

```bash
python -m pytest -q
.venv-tools/bin/bandit -q -r app
echo $?
```

No PowerShell, a última linha é `echo $LASTEXITCODE`.

## Resultados esperados

Os testes passam, e o Bandit termina com `0`, depois das quatro decisões da primeira aula. Antes delas, ele terminava com `1`, e o job barraria todas as mudanças, inclusive as boas. Executamos os comandos dos dois jobs no Linux, com a etapa 1.0, e não o workflow no GitHub.

## Erros comuns

Ligar um analisador como obrigatório no primeiro dia, com 200 achados antigos: decida antes os antigos, ou comece só informando. Fazer uma verificação passar com `|| true`: ela fica verde para sempre e não diz nada. Colocar um segredo de produção em um job que executa o código de qualquer mudança. Contar verificações como se mais fosse sempre mais seguro: dez que ninguém lê protegem menos do que duas.

## Segurança

O log de um job em um repositório público pode ser lido por qualquer pessoa. Um achado ali conta ao mundo onde está a falha, antes de você corrigir. Não imprima segredos e pense em quem vê os relatórios.

## Atividade guiada

1. Para cada verificação, escolha entre barrar a mudança, informar ou ficar fora do pipeline. Escreva o motivo, e quem lê quando ela só informa: (a) o teste da tabela de papéis do M04; (b) uma busca por chaves nas linhas da mudança; (c) uma página que mede quão "seguro" é o código, de 0 a 100; (d) os hashes dos pacotes; (e) um ataque de 40 minutos contra uma cópia de teste do portal; (f) uma regra do analisador que errou em 9 dos últimos 10 avisos.
2. O job `packages` está vermelho há três semanas, e todo mundo faz merge mesmo assim. Um colega propõe torná-lo obrigatório, "para levarem a sério". Outro propõe apagá-lo. O que você faz, hoje e depois de hoje?

Compare com a [resposta](../answers/README.pt-BR.md#verificações-de-segurança-no-pipeline).

## Resumo

O pipeline lembra o que as pessoas esquecem. Uma verificação barra uma mudança quando o resultado depende só da mudança, quem a fez consegue corrigir e ela raramente erra. As outras informam uma pessoa com nome e prazo. O próprio pipeline precisa de poucas permissões e de versões fixas.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Uma lista de componentes](../a-list-of-components/README.pt-BR.md) · [Próxima: Eventos que merecem alerta](../events-worth-an-alert/README.pt-BR.md)
