# Arquivos compactados

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Limitar o tamanho, a quantidade e os caminhos dos arquivos dentro de um compactado

## Pré-requisitos

[Caminhos que escapam](../paths-that-escape/README.pt-BR.md).

## Conceitos

O Bruno quer enviar vinte documentos em um ZIP. O portal recusa, porque um ZIP não está na lista de tipos. Isso é uma decisão, e é boa enquanto ninguém precisa de mais. Esta aula mostra o que a decisão evita e o que escrever no dia em que a resposta for sim.

Um arquivo compactado é uma lista de nomes, tamanhos e conteúdos, e o visitante escreveu tudo. As conferências das duas últimas aulas olham o lado de fora de um arquivo. Dentro, tudo começa de novo:

- **Tamanho.** Zeros são compactados cerca de mil vezes. Um limite para o que chega não diz nada sobre o que sai.
- **Quantidade.** Muitos arquivos minúsculos também usam o disco e o tempo.
- **Caminhos.** Uma entrada pode se chamar `../../outside.txt`.
- **Links.** Uma entrada pode ser um link para um arquivo que não está no compactado.

A lista também tem o tamanho de cada arquivo. Recuse por ele primeiro, porque quase não custa. Mas quem enviou escreveu esse número, então conte de novo os bytes que saem de verdade e pare no meio quando passarem do limite.

## Exemplos

Copie a pasta da aula, a partir da pasta que contém `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m07/archives-and-their-contents my-archives
cd my-archives
python make_archives.py
```

Ele cria oito compactados pequenos. Antes de abri-los com um programa, leia `open_archives.py`. `check_list` olha o que cada um diz de si mesmo, e `read_all` conta o que chega de verdade:

```python
def read_all(archive):
    """Read in small pieces and count the bytes that really arrive."""
    entries = [entry for entry in archive.infolist() if not entry.is_dir()]
    check_list(entries)
    found, total = {}, 0
    for entry in entries:
        content = b""
        with archive.open(entry) as file:
            while piece := file.read(65536):
                total += len(piece)
                content += piece
                if len(content) > LARGEST_FILE or total > LARGEST_TOTAL:
                    raise Refused("more bytes than it said")
        found[entry.filename] = content
    return found
```

Pelos nomes dos compactados, anote quais você espera que ele recuse e execute:

```bash
python open_archives.py
```

## Resultados esperados

O primeiro programa mostra os tamanhos. O maior conteúdo, 5 MB de zeros, viaja em 5 KB:

```text
good.zip        262 bytes
many.zip       2929 bytes
large.zip      4988 bytes
total.zip      3962 bytes
outside.zip     259 bytes
link.zip        140 bytes
false.zip      2068 bytes
twice.zip       261 bytes
```

E o segundo:

```text
false.zip    refused: Bad CRC-32 for file 'scan.pdf'
good.zip     2 file(s) read
large.zip    refused: a file that is too large
link.zip     refused: a link
many.zip     refused: too many files
outside.zip  refused: a path that leaves the folder
total.zip    refused: too large in total
twice.zip    2 file(s) read
```

Veja o `false.zip`. A lista dele diz 100 bytes, e são 2.000.000. Na nossa execução, o Python 3.12 parou no byte 100 e percebeu que a soma de controle estava errada, então a nossa contagem não precisou agir. O programa `unzip` da mesma máquina acreditou no conteúdo e escreveu os 2.000.000 de bytes. Mantenha a contagem: ela não depende de como uma biblioteca se comporta.

## Erros comuns

Chamar `extractall` primeiro e conferir a pasta depois: o disco já está cheio. Limitar só cada arquivo: `total.zip` passa com quatro arquivos pequenos o bastante. Confiar que a biblioteca limpa os caminhos: a [documentação do Python](https://docs.python.org/3/library/zipfile.html#zipfile.ZipFile.extractall) diz que ela tenta, e ainda pede que você inspecione o compactado antes. Abrir os compactados que estão dentro do compactado: os limites recomeçam em cada nível.

## Segurança

Os compactados da prática são pequenos de propósito: poucos megabytes provam a ideia. Não crie nem baixe um enorme "para ver", porque ele pode parar o seu computador, e nunca envie um a um serviço. Enviar é um ataque, mesmo como teste.

## Atividade guiada

1. O `twice.zip` foi aceito. Liste os nomes dele com `python -m zipfile -l archives/twice.zip`. O que acontece com quem o extrai no Windows? Escreva uma regra em `check_list` que o recuse e confira se `good.zip` ainda passa.
2. O arquivo de `large.zip` são só zeros, não um PDF. Diga por quais funções de `app/documents.py` cada conteúdo deveria passar antes de o portal guardá-lo, e que limite do pedido também conta aqui.
3. O Bruno insiste no ZIP. Dê à Nortefrio duas opções, com o custo de cada uma, e recomende uma.

Compare com a [resposta](../answers/README.pt-BR.md#arquivos-compactados).

## Resumo

Um compactado são muitos arquivos de fora. Limite a quantidade, cada tamanho, o total e os caminhos, e recuse links, antes de escrever qualquer coisa. Leia a lista primeiro e depois conte os bytes reais. E pergunte se você precisa mesmo de compactados.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Caminhos que escapam](../paths-that-escape/README.pt-BR.md) · [Próxima: Endereços vindos de visitantes](../addresses-from-visitors/README.pt-BR.md)
