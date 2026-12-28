# Preparar o ambiente

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Instalar os pacotes travados e executar o portal só na sua máquina

## Pré-requisitos

[O portal Stockgate](../the-stockgate-portal/README.pt-BR.md) e o [Python 3.12](https://www.python.org/downloads/) ou mais novo. Nenhum servidor de banco e nenhum container: o SQLite vem com o Python.

## Conceitos

Você vai trabalhar em uma cópia, em uma pasta sua chamada `my-stockgate`. A pasta do guia fica como está, então você sempre pode comparar.

Duas proteções já estão nesta preparação, e vale conhecer as duas pelo nome:

- **Pacotes travados.** O `requirements/dev.txt` tem a versão exata de cada pacote e um hash, que é uma impressão digital do conteúdo. Com `--require-hashes`, o pip recusa um arquivo diferente do que nós testamos, mesmo que ele tenha o mesmo nome e a mesma versão.
- **Endereço local.** Um servidor escuta em um endereço. Em `127.0.0.1`, só os programas da mesma máquina chegam até ele. Em `0.0.0.0`, ele escuta em todas as redes da máquina, e a pessoa da mesa ao lado em um café também pode chegar. O Stockgate inicia no primeiro e ainda recusa qualquer requisição que não venha da sua máquina.

## Exemplos

Abra um terminal na pasta que contém `application-security-study-guide`, não dentro dela. Estes comandos funcionam no Bash e no PowerShell. Se `python` não existir na sua máquina Linux ou macOS, use `python3` para criar o ambiente:

```bash
cp -r application-security-study-guide/stockgate/0.1 my-stockgate
cp -r application-security-study-guide/stockgate/requirements my-stockgate/
cd my-stockgate
python -m venv .venv
```

Ative o ambiente. No Bash:

```bash
source .venv/bin/activate
```

No PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instale os pacotes, execute os testes e inicie o portal:

```bash
python -m pip install --require-hashes -r requirements/dev.txt
python -m pytest -q
python -m app
```

O terminal fica ocupado. Abra `http://127.0.0.1:8000` em um navegador, vá para `/login` e entre como `ana`, com a senha `ana-practice`. Ctrl+C no terminal para o portal.

## Resultados esperados

Os testes passam. O tempo muda a cada execução:

```text
....................................                                     [100%]
36 passed in 1.34s
```

Leia este resultado com cuidado. Os 36 testes dizem que o portal faz o trabalho dele, e o portal tem 22 falhas. Testes que conferem só o uso normal não veem nenhuma.

Ao iniciar, o portal mostra o endereço, e é o local:

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Antes do login, a primeira página responde `{"detail":"Log in first"}`. Depois, Ana vê dois pedidos, os dois da Serra Azul. Os comandos foram executados no Linux. O projeto executa os testes e o portal também no Windows, a cada mudança, mas a ativação pelo PowerShell não foi executada lá.

## Erros comuns

"No module named app": você não está na pasta `my-stockgate`. "No module named pytest" ou "No module named uvicorn": o ambiente não está ativo neste terminal. O PowerShell se recusa a executar o `Activate.ps1`: permita só para esta janela, com `Set-ExecutionPolicy -Scope Process RemoteSigned`. "Address already in use": outra cópia do portal ainda está rodando. Uma pasta `my-stockgate/0.1`: a pasta `my-stockgate` já existia quando você copiou. Apague e copie de novo.

## Segurança

Não mude o `127.0.0.1` para ver o portal no celular e não use um serviço que dá um endereço público a um programa local. As senhas da prática são públicas. Não digite uma senha sua no portal: o banco dele guarda senhas de um jeito fraco, de propósito.

## Atividade guiada

1. Com o portal rodando, ache a pasta `data` dentro de `my-stockgate`. Mude o telefone da Ana na página "Profile". Pare o portal, inicie de novo e olhe o perfil. O que aconteceu com a mudança e com o seu login?
2. Pare o portal, apague a pasta `data` e inicie de novo. O que mudou agora?
3. Abra `app/main.py` e ache a função `is_local`. Que duas coisas ela confere? O que o visitante recebe quando uma delas está errada?

Compare com a [resposta](../answers/README.pt-BR.md#preparar-o-ambiente).

## Resumo

Uma cópia sua, pacotes travados e um endereço local: esse é o laboratório inteiro. Apague a pasta `data` sempre que quiser voltar ao começo. Os testes que passam dizem que o portal funciona, não que ele é seguro.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: O portal Stockgate](../the-stockgate-portal/README.pt-BR.md) · [Próxima: Seguir uma requisição](../following-a-request/README.pt-BR.md)
