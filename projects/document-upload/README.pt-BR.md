# Envio de documentos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Receber, guardar e entregar documentos sem confiar no nome, no tipo ou no tamanho deles.

**Nível:** Mid-level · **Tempo:** 6-8 horas · **Antes:** [Receber arquivos](../../modules/m07/receiving-files/README.pt-BR.md), [Caminhos que escapam](../../modules/m07/paths-that-escape/README.pt-BR.md)

## Contexto

Um escritório de contabilidade pede aos clientes notas fiscais e fotos de recibos. Um protótipo os recebe, e era para durar uma semana. Ele guarda cada arquivo com o nome que o cliente deu, acredita no fim desse nome e mostra o arquivo no navegador.

O corpo da requisição é o próprio arquivo, sem formulário. É uma forma comum de um aplicativo enviar um documento, e aqui tem uma vantagem: o seu código vê cada pedaço quando ele chega, antes de alguém salvá-lo.

O dono quer abri-lo para 400 clientes na segunda-feira. O login e as listas por pessoa já estão certos. O resto é trabalho seu, quase todo em `app/documents.py`.

## Requisitos

1. `POST /documents?name=` recebe o documento no corpo e responde 201 com `{"id"}`. `GET /documents` lista `id`, `name`, `type` e `size` dos próprios documentos, `GET /documents/{id}` entrega um, e `DELETE /documents/{id}` responde 204. Um documento de outra pessoa é 404.
2. Três tipos entram: PDF, PNG e JPEG. Os primeiros bytes decidem o tipo, que é `application/pdf`, `image/png` ou `image/jpeg`, e o fim do nome precisa concordar: `.pdf`, `.png`, `.jpg` ou `.jpeg`, também em maiúsculas. Todo o resto recebe 415.
3. Um documento tem no máximo `largest` bytes. O serviço os conta enquanto chegam, digam o que disserem os cabeçalhos, para no primeiro pedaço que passa do limite e responde 413.
4. Cada pessoa tem no máximo `most` documentos e `space` bytes no total. Acima disso, 409, também quando dois documentos de uma pessoa chegam ao mesmo tempo. Um documento lento não para os outros. Apagar devolve o espaço.
5. O nome é só mostrado. Ele tem de 1 a 100 caracteres, todos imprimíveis, ou recebe 422. Volta como foi digitado, com acentos, aspas e até `../`. Dois documentos podem ter o mesmo nome.
6. Os arquivos ficam na pasta `files` dos dados. Os nomes deles no disco são aleatórios, com 16 caracteres ou mais, e não dizem nada sobre a pessoa ou o documento.
7. Depois de qualquer recusa, de um visitante que vai embora no meio ou de uma exclusão, nenhum arquivo sobra no disco.
8. Um documento entregue tem o tipo dele, `Content-Disposition: attachment` com o nome, e `X-Content-Type-Options: nosniff`.

## Início

Execute os dois comandos na pasta do guia, com o ambiente do seu Stockgate ativo. O primeiro cria o projeto ao lado do guia. O segundo o verifica quantas vezes você quiser, e nunca o muda:

```bash
python practice/exercise.py start m09/document-upload ../document-upload
python practice/exercise.py check m09/document-upload ../document-upload
```

Na pasta nova, `python -m app` inicia o serviço em `http://127.0.0.1:8010`, e Ctrl+C o para. O que ele salva fica na pasta `data`. Pare o serviço e apague essa pasta para começar de novo.

Os tokens são `practice-ines` e `practice-tomas`. Com o serviço rodando, abra o Python em outro terminal, com o mesmo ambiente, e envie uma página que diz ser um documento:

```python
import httpx2
ines = httpx2.Client(base_url="http://127.0.0.1:8010", headers={"Authorization": "Bearer practice-ines"})
print(ines.post("/documents", params={"name": "../moved.pdf"}, content=b"<h1>practice</h1>").text)
```

Depois olhe a pasta `data`. O protótipo tem um limite do exercício que recusa um caminho fora dessa pasta, para que uma tentativa nunca toque nos seus arquivos. Ele não é a correção, e sai junto com ela.

## O que o verificador vê

O verificador usa limites pequenos. Ele envia alguns documentos pedaço por pedaço, para saber quantos pedaços você pegou, para ir embora no meio e para deixar um segundo documento terminar enquanto o primeiro chega. Depois de cada recusa, ele olha o disco.

Ele não vê o que acontece se a máquina parar entre o arquivo e a tabela, e não abre um PDF. Pense nos dois antes de ler a [solução](solution/README.pt-BR.md).

## Rubrica

| Critério | Precisa melhorar | Bom | Muito bom |
|---|---|---|---|
| Nome | É limpo e usado no disco | É só um texto da tabela | Nenhuma função que toca o disco o recebe |
| Recursos | Mede no fim | Conta enquanto chega | Recusa cedo quem já está cheio e decide de novo no fim |
| Limpeza | Alguma recusa deixa um arquivo | Um só lugar limpa depois de toda saída | Você sabe qual falha ainda deixa um arquivo e como achá-lo |
| Leitor | O navegador pode mostrar o documento | Anexo, tipo certo e `nosniff` | Você sabe dizer o que um documento ainda pode fazer com quem o abre |

## Extensões

1. A máquina para logo depois de o arquivo ser escrito e antes de a linha ser salva. O que sobra, e como você acha?
2. Um visitante envia um byte por minuto. Qual dos seus limites o para?
3. O escritório quer ver as fotos dentro da página, sem salvá-las. O que você muda?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Serviço de recuperação de senha](../password-reset-service/README.pt-BR.md) · [Próximo: Receptor de webhook assinado](../signed-webhook-receiver/README.pt-BR.md)
