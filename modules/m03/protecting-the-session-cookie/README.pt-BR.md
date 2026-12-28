# Proteger o cookie de sessão

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escolher cada atributo do cookie pelo ataque que ele impede

## Pré-requisitos

[Identificadores de sessão](../session-identifiers/README.pt-BR.md), com `app/sessions.py` pronto.

## Conceitos

Agora ninguém consegue adivinhar o identificador. Ele ainda pode ser roubado do lugar onde vive, o navegador, ou no caminho até o servidor. Quando o portal envia um cookie, ele pode dar instruções ao navegador, chamadas de atributos. Cada uma fecha um caminho e deixa outros abertos:

| Atributo | O ataque que impede | O que não impede |
|---|---|---|
| `HttpOnly` | Um script na página lê o cookie e o manda para fora | O mesmo script faz requisições de dentro da página, e o navegador inclui o cookie |
| `Secure` | Alguém na rede lê uma requisição sem HTTPS | Qualquer coisa que aconteça no navegador ou no servidor |
| `SameSite=Lax` | Outro site envia um formulário ao portal com o seu cookie | Um link que abre uma página, e ataques vindos do mesmo site |

Mais dois atributos dizem para onde o cookie vai. `Path` escolhe os endereços que o recebem, e não é uma defesa: as páginas de um mesmo site conseguem alcançar umas às outras. `Domain` faz o cookie viajar para todos os subdomínios. Sem ele, só o host que criou o cookie o recebe, e é isso que queremos.

Um nome que começa com `__Host-` transforma essas escolhas em regra. O navegador só aceita um cookie assim com `Secure`, com `Path=/` e sem `Domain`, então outro subdomínio não consegue plantar um no lugar. A [MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) descreve cada atributo.

Scripts em uma página e formulários de outro site têm aulas próprias no módulo M05. Aqui você só escolhe o que o cookie faz quando eles acontecem.

## Exemplos

Inicie o portal, faça login como `ana`, aperte F12 e digite isto no console. É o que um script na página faria:

```text
document.cookie
```

A mesma prova como teste, em `tests/test_security.py`:

```python
def test_the_cookie_is_closed_to_scripts(visitor):
    answer = visitor.post("/login", data={"name": "ana", "password": "ana-practice"}, follow_redirects=False)
    cookie = answer.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=lax" in cookie
```

Em `app/sessions.py`, substitua as duas últimas linhas de `start`, o comentário e o `set_cookie`:

```python
    # Over HTTPS, set STOCKGATE_HTTPS=1 and the browser never sends the cookie without encryption.
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=os.environ.get("STOCKGATE_HTTPS") == "1")
```

`Secure` é uma configuração porque o portal da prática não tem HTTPS. Em um serviço de verdade, ele fica sempre ligado.

## Resultados esperados

Antes da correção, o console mostra a sessão, e o teste falha. Depois dela, o console mostra um texto vazio, o teste passa e o verificador aceita `cookie-readable-by-scripts`. Testamos no Chromium 159, em `http://127.0.0.1:8000`:

| Configuração | `document.cookie` | `fetch("/orders")` no console |
|---|---|---|
| Antes | O identificador inteiro | 200 |
| `HttpOnly` | Vazio | 200 |
| `HttpOnly` e `Secure`, sem HTTPS | Vazio | 200 |

Leia a última coluna. `HttpOnly` mantém o identificador dentro do navegador, e um script ainda age como a Ana enquanto a página está aberta. A última linha é uma exceção para a sua própria máquina: o Chromium aceita um cookie `Secure` em um endereço local sem HTTPS. Em qualquer outro endereço `http`, ele recusa o cookie. Programas e outros navegadores podem não fazer essa exceção.

## Erros comuns

Achar que `HttpOnly` impede XSS: ele só impede o roubo do cookie. Definir `Domain` "para ser explícito": isso abre o cookie a todos os subdomínios. Confiar no padrão do navegador para `SameSite`: nem todos têm o mesmo, então escreva. O FastAPI já envia `Lax` sozinho, e uma escolha escrita é mais difícil de perder. Ver que o login "não funciona" depois de `Secure`: o site provavelmente está em `http`.

## Segurança

Leia só o cookie da sua própria sessão de prática. Nunca cole no console um texto que alguém enviou: ele roda com a sua sessão, e esse é um jeito comum de roubar contas.

## Atividade guiada

1. Para cada caso, diga o atributo que ajuda, ou que nenhum ajuda: (a) um comentário com script tenta enviar o cookie a outro servidor; (b) uma pessoa usa o portal em um café e digita o endereço sem `https`; (c) uma página de outro site envia um formulário escondido para `/orders/2/price`; (d) alguém copia o arquivo `data/stockgate.db`; (e) um script em um comentário muda um preço enquanto a Ana lê.
2. Mude `COOKIE` para `__Host-stockgate_session` e inicie o portal sem `STOCKGATE_HTTPS`. Preveja o que acontece quando a Ana faz login e depois teste no navegador. Desfaça a mudança.
3. Escreva a linha `Set-Cookie` para a sessão de um banco, em `https://bank.example`, que não precisa ser aberto por links de outros sites. Explique cada parte.

Compare com a [resposta](../answers/README.pt-BR.md#proteger-o-cookie-de-sessão).

## Resumo

Escolha cada atributo por um ataque: `HttpOnly` contra scripts que leem, `Secure` contra a rede, `SameSite` contra outros sites. Deixe `Domain` de fora. Nenhum deles conserta uma página que executa o script de outra pessoa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Identificadores de sessão](../session-identifiers/README.pt-BR.md) · [Próxima: Encerrar uma sessão](../ending-a-session/README.pt-BR.md)
