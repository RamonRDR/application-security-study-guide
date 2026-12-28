# Receptor de webhook assinado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Receber avisos assinados, recusar os antigos e os repetidos e trocar a chave sem perder nenhum.

**Nível:** Mid-level · **Tempo:** 6-8 horas · **Antes:** [Webhooks assinados](../../modules/m07/signed-webhooks/README.pt-BR.md), [Trocar uma chave em uso](../../modules/m06/changing-a-key-in-use/README.pt-BR.md)

## Contexto

Um teatro vende ingressos, e uma empresa de pagamentos avisa sobre cada pagamento. Algumas pessoas pagam em partes, então um pagamento pode ter vários avisos. Os avisos são assinados, e o receptor do teatro deveria conferir a assinatura.

Não confere. Avisos bons foram recusados na primeira semana, ninguém sabia por quê, e alguém deixou a assinatura opcional "até a gente entender". Também houve dinheiro contado duas vezes, alguns pagamentos voltaram de `refunded` para `paid`, e um aviso chegou antes de a bilheteria salvar o pagamento, e se perdeu. Agora a empresa de pagamentos pede que você troque a chave.

Este é o contrato com a empresa. Ela lê o seu status como uma instrução:

| A sua resposta | O que a empresa faz |
|---|---|
| 200 | O aviso foi entregue. Não é enviado de novo |
| 4xx | Não é enviado de novo. Vai para uma lista que uma pessoa lê |
| 5xx, ou nenhuma resposta | É enviado de novo por três dias, com o mesmo `id`, uma hora nova e uma assinatura nova |

## Requisitos

1. `POST /notices` tem os cabeçalhos `Notice-Time`, em segundos desde 1970, e `Notice-Signature`, o HMAC-SHA256 em hexadecimal da hora, um ponto e os bytes exatos do corpo. Sem uma assinatura boa, 401.
2. A hora pode diferir da nossa em 300 segundos, para os dois lados. Mais do que isso, ou uma hora que não é um número inteiro, é 401.
3. O corpo tem `id`, `payment`, `sequence`, `status` (`partial`, `paid` ou `refunded`) e `amount` em centavos, negativo quando o dinheiro volta. Um corpo assinado que não tem essa forma é 422. Um campo desconhecido é ignorado.
4. Cada `id` conta uma vez, também três dias depois. Um repetido recebe 200 e não muda nada.
5. Os avisos podem chegar em qualquer ordem. `received` é a soma de todos os valores, e `status` é o da maior `sequence`.
6. Um pagamento que ainda não conhecemos recebe 503 com `Retry-After`. Quando o mesmo aviso volta e o pagamento existe, ele conta.
7. Uma falha nossa, como um banco ocupado, é 5xx e não deixa nada pela metade.
8. `create_app` recebe uma ou duas chaves, cada uma com 32 caracteres ou mais, e aceita avisos de qualquer uma delas. Com outras chaves, lança `ValueError`.
9. O log diz qual chave assinou um aviso, pela posição, e nunca a chave.
10. `key-change.md` tem os passos da troca, para nenhum aviso receber 401 por causa dela. Escreva em qualquer idioma.

## Início

Execute os dois comandos na pasta do guia, com o ambiente do seu Stockgate ativo. O primeiro cria o projeto ao lado do guia. O segundo o verifica quantas vezes você quiser, e nunca o muda:

```bash
python practice/exercise.py start m09/signed-webhook-receiver ../signed-webhook-receiver
python practice/exercise.py check m09/signed-webhook-receiver ../signed-webhook-receiver
```

O serviço recebe as chaves da variável `WEBHOOK_KEYS`, com uma vírgula entre duas delas. Crie uma só para a prática e inicie o serviço na pasta nova. No Bash:

```bash
export WEBHOOK_KEYS=$(python -c "import secrets; print(secrets.token_hex(32))")
echo $WEBHOOK_KEYS
python -m app
```

No PowerShell:

```powershell
$env:WEBHOOK_KEYS = python -c "import secrets; print(secrets.token_hex(32))"
echo $env:WEBHOOK_KEYS
python -m app
```

O programa `send.py` faz o papel da empresa. Em outro terminal, comece um pagamento e envie um aviso, com a sua chave no lugar de `KEY`:

```bash
python -c "import httpx2; print(httpx2.put('http://127.0.0.1:8010/payments/P-1').status_code)"
python send.py KEY P-1 1 partial 1500
```

`--id` repete um identificador e `--age` deixa um aviso velho. O pagamento está em `http://127.0.0.1:8010/payments/P-1`. A sua primeira pergunta é por que esse aviso bom recebe 401. A resposta também é o motivo da assinatura opcional.

## O que o verificador vê

O verificador faz o papel de uma empresa com outro programa: outros espaços, outra ordem dos campos e um campo que você não conhece. Ele move o relógio, troca a chave em três passos, trava o banco por um momento e lê `status` e `received`.

Ele não vê se você compara assinaturas em tempo constante, o que o seu log diz, nem se o seu documento é bom: só procura um `TODO` esquecido. A [solução](solution/README.pt-BR.md) tem um exemplo do documento.

## Rubrica

| Critério | Precisa melhorar | Bom | Muito bom |
|---|---|---|---|
| Prova de origem | Algum caminho entra sem assinatura | Bytes exatos, com a hora, tempo constante | Nada lê o corpo antes da conferência |
| Uma vez, em qualquer ordem | Uma repetição ou um aviso atrasado muda o resultado | O estado final é o mesmo em toda ordem | Você sabe dizer por que `id` e `sequence` são necessários |
| Respostas | Todo problema tem o mesmo status | Cada status causa a ação certa da empresa | Você pensou em quem lê a lista dos 4xx |
| Troca da chave | Há um passo em que um aviso bom é recusado | O receptor aprende primeiro e esquece por último | Diz como saber que cada passo acabou, como voltar e o que muda se a chave vazou |

## Extensões

1. A tabela `notices` só cresce. Quando você pode apagar uma linha?
2. Um pagamento tem um erro de digitação e nunca vai existir aqui. O que acontece com o aviso dele, e o que você melhoraria?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Envio de documentos](../document-upload/README.pt-BR.md) · [Próximo: Revisão de um serviço herdado](../inherited-service-review/README.pt-BR.md)
