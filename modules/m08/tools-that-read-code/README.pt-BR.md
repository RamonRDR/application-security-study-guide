# Ferramentas que leem código

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Executar um analisador de código e separar o que ele acha do que ele não vê

## Pré-requisitos

[Falhar com segurança](../../m07/failing-safely/README.pt-BR.md) e a sua pasta `my-stockgate`, com as correções do M07.

## Conceitos

Você achou as falhas do portal lendo, atacando e testando. Um programa consegue fazer isso? Um analisador de código lê os arquivos sem executá-los e compara cada linha com uma lista de formas ruins conhecidas: uma consulta feita juntando textos, uma senha escrita no código, um comando que passa pelo shell. Ele é rápido, nunca se cansa e lê o arquivo que ninguém abriu durante um ano.

Ele conhece a forma do código, e não para que o código serve. Isso dá dois tipos de erro:

- **Alarme falso.** A linha tem a forma ruim e aqui é segura. Cada um custa o tempo de uma pessoa, e muitos deles ensinam a equipe a parar de ler.
- **Silêncio.** A falha está ali e não tem forma ruim. "Um fornecedor não pode abrir o pedido de outra empresa" é uma regra da Nortefrio. Nenhuma lista de linhas ruins a contém.

Então "nenhum problema" quer dizer "nenhuma das formas que eu conheço", e nunca "seguro". Usamos o [Bandit](https://bandit.readthedocs.io/en/latest/), um analisador para Python.

## Exemplos

As ferramentas deste módulo trazem muitos pacotes, e o portal não precisa deles. Dê a elas um ambiente próprio. Em `my-stockgate`:

```bash
cp ../application-security-study-guide/stockgate/requirements/tools.txt requirements/
python -m venv .venv-tools
.venv-tools/bin/python -m pip install --require-hashes -r requirements/tools.txt
```

No PowerShell, só a última linha muda. Em todos os comandos deste módulo, escreva `Scripts` onde você lê `bin`:

```powershell
.venv-tools/Scripts/python -m pip install --require-hashes -r requirements/tools.txt
```

Antes de olhar a sua cópia, meça a ferramenta. O protótipo `0.1` tem 22 falhas, e o `flaws.json` lista todas. Quantas o Bandit vai achar? Escreva o seu número e execute:

```bash
.venv-tools/bin/bandit -q -r ../application-security-study-guide/stockgate/0.1/app
.venv-tools/bin/bandit -q -r app
```

## Resultados esperados

No protótipo, dois avisos (encurtados):

```text
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Low
   Location: ../application-security-study-guide/stockgate/0.1/app/orders.py:33:14
>> Issue: [B608:hardcoded_sql_expressions] Possible SQL injection vector through string-based query construction.
   Severity: Medium   Confidence: Medium
   Location: ../application-security-study-guide/stockgate/0.1/app/people.py:26:25
```

O primeiro é `sql-in-the-search`, achado com confiança "baixa". O segundo aponta para a linha de `role-changed-by-the-profile`, por outro motivo: ele vê textos juntados em SQL, mas os nomes das colunas vêm do código. A falha real, que um fornecedor pode escrever a coluna `role`, não está na mensagem. A conta honesta é uma falha achada, uma linha que merecia um olhar e silêncio sobre as outras 20.

A sua própria cópia tem quatro avisos, todos B608, em `app/store.py`. Você decide sobre eles na atividade. Os comandos deste módulo foram executados no Linux.

## Erros comuns

Escrever `nosec` sozinho: ele cala todas as regras naquela linha, então escreva sempre o código da regra. Acreditar que uma linha calada continua segura: o `nosec` também cala o próximo erro ali. Mudar código bom só para agradar a ferramenta. Ler "nosec encountered, but no failed test" como um achado: o Bandit olha a linha em partes e diz que algumas não tinham nada para calar. Executá-lo nos testes, em que cada `assert` gera um aviso.

## Segurança

O relatório de um analisador é um mapa de falhas possíveis, com arquivo e linha. Não o publique, e não envie o código da sua empresa para um analisador online sem permissão.

## Atividade guiada

1. Para cada um dos quatro avisos, descubra de onde vem cada texto juntado. Um visitante consegue escolher alguma parte? Quando a resposta for não, coloque `# nosec B608` no fim da linha que o aviso mostra e escreva o motivo na docstring de `app/store.py`. Execute o Bandit de novo.
2. A chave de `key-in-the-code` era um texto fixo, e o Bandit não disse nada. Crie `try_names.py` com as duas linhas abaixo, preveja qual delas gera um aviso, execute o Bandit nele e apague o arquivo.
3. Em uma cópia de `store.py`, coloque o texto do visitante diretamente na consulta de `search`, na linha que agora tem `nosec`: `LIKE '%{text}%'` no lugar de `LIKE :text`. Execute o Bandit na cópia. O que você conclui, e o que protege você?

```python
FEED_KEY = "practice-feed-key"
feed_token = "practice-feed-key"
```

Compare com a [resposta](../answers/README.pt-BR.md#ferramentas-que-leem-código).

## Resumo

Um analisador conhece formas ruins de código, e não as regras do seu negócio. Meça-o em um código cujas falhas você conhece. Decida cada aviso e, quando calar um, escreva o motivo e o código da regra. O silêncio dele não é prova, então os testes e a revisão continuam.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Pacotes de que você depende](../packages-you-depend-on/README.pt-BR.md)
