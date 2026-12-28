# M05: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## No que o navegador confia

1. O caminho nunca conta:

| Endereço | Mesma origem | Mesmo site | Por quê |
|---|---|---|---|
| (a) | Sim | Sim | Só o caminho é diferente |
| (b) | Não | Não | O esquema é diferente, e ele conta para os dois |
| (c) | Não | Sim | Outra porta |
| (d) | Não | Sim | Outro subdomínio do mesmo domínio registrado |
| (e) | Não | Não | O domínio registrado é `other-site.example`. Um nome se lê a partir do fim |

2. A partir de `127.0.0.1:9000` nada muda: o botão causa um 200 e o link abre os pedidos, porque é o mesmo site. A partir de `localhost:9000` o botão continua causando um 401, e agora o link também mostra `Log in first`. `Strict` não envia o cookie nem quando a pessoa segue um link. Ele não diz nada sobre outra porta. Conferimos no Chromium 159.

3. Uma boa resposta cita ações, e não leitura. Por exemplo: um formulário escondido que muda o telefone da Ana, enviado de um endereço do mesmo site; a página de um pedido exibida dentro da outra página, para que a Carla aperte "Approve" sem saber. Outras aulas deste módulo provam essas duas. "Ela lê os preços" está errado aqui: o navegador impede.

[Voltar para a aula](../what-the-browser-trusts/README.pt-BR.md)

## Scripts em um comentário

1. A primeira execução mostra oito problemas. A terceira linha não precisa de aspas nem de tag, e a quinta não tem nenhum caractere que um escape mude:

```text
item   <b>Boxes</b>             the text created an element or an attribute
item   Nuts & bolts < 5 mm      ok
note   x onfocus=practice()     the text created an element or an attribute
note   x" onfocus="practice()   the text created an element or an attribute
site   JavaScript:practice()    the text is an address that runs
site   #" onclick="practice()   the text created an element or an attribute
color  "; practice(); "         the text became code of the script
color  </script><b>blue</b>     the text created an element or an attribute
color  dark "sea" blue          the text became code of the script
```

Uma solução, que também está em `fixed.py`. `python try_label.py fixed` a executa, e as nove linhas terminam em `ok`:

```python
def web_address(text: str) -> str:
    """Escaping does not change what an address does, so only two schemes are accepted."""
    return text if urlsplit(text).scheme in ("http", "https") else "#"


def script_value(text: str) -> str:
    """A JSON text, without the sign that could close the script."""
    return json.dumps(text).replace("<", "\\u003c")


def label(item: str, note: str, site: str, color: str) -> str:
    return f"""<!doctype html>
<h1>{escape(item)}</h1>
<input name="note" value="{escape(note)}">
<a href="{escape(web_address(site))}">Site of the supplier</a>
<script>const color = {script_value(color)};</script>
"""
```

A última linha do exercício não é um ataque. É uma cor honesta com aspas, e ela também quebra a primeira versão: um escape correto também conserta erros comuns. Em uma página de verdade, não escreva HTML com `f"..."`. Um template com escape automático cuida dos dois primeiros lugares. No Jinja2, o filtro `tojson` cuida do quarto. O endereço continua sendo uma decisão sua.

2. Dois bons jeitos. Aceitar uma notação pequena, como `*bold*`: primeiro escape o texto inteiro, e só então troque os asteriscos por uma tag que o portal escreve. Ou aceitar HTML e passá-lo por uma biblioteca mantida, que o reconstrói a partir de uma lista curta de tags e atributos, sempre atualizada. Um filtro seu com expressões regulares não é um terceiro jeito: o navegador aceita HTML quebrado que a sua expressão não espera.

3. Uma solução, com `import re`, `from pathlib import Path` e `from app import pages` no topo. Ela também procura `autoescape`, que pode desligar a proteção de um bloco inteiro:

```python
def test_no_template_turns_the_escape_off():
    folder = Path(pages.__file__).parent / "templates"
    assert not [path.name for path in folder.glob("*.html")
                if re.search(r"\|\s*safe|autoescape", path.read_text(encoding="utf-8"))]
```

[Voltar para a aula](../scripts-in-a-comment/README.pt-BR.md)

## Política de conteúdo (CSP)

1. Testamos os quatro no Chromium 159:

- (a) Passa. A política limita o que é carregado e executado, e não o HTML em si.
- (b) É barrada, por `default-src 'none'`. Uma imagem também é um jeito de mandar dados para fora, dentro do endereço dela.
- (c) O formulário aparece, e o envio é bloqueado por `form-action 'self'`.
- (d) Passa. Quem o segue sai do portal. Nenhuma diretiva substitui o escape.

2. Uma solução, que também está em `fixed.py`. Crie o nonce dentro da função, com `import secrets` no topo, para que cada resposta tenha outro:

```python
def answer() -> tuple[str, str]:
    nonce = secrets.token_urlsafe(16)
    policy = f"default-src 'none'; script-src 'nonce-{nonce}'; base-uri 'none'; report-uri /reports"
    page = f"""<!doctype html>
<title>Total</title>
<p>Script of the page: <b id="own">did not run</b></p>
<p>Inserted script: <b id="inserted">did not run</b></p>
<script nonce="{nonce}">document.getElementById("own").textContent = "ran"</script>
{INSERTED}
"""
    return policy, page
```

A página agora mostra `ran` na primeira linha e `did not run` na segunda. Se você também escreveu o nonce no script inserido, confiou em um texto por causa do lugar em que ele estava.

3. Os dois scripts rodam de novo, e o navegador envia um relatório sobre o inserido. Nós o encurtamos:

```text
report: '{"csp-report":{"document-uri":"http://127.0.0.1:9100/", [...] "disposition":"report","blocked-uri":"inline","line-number":6, [...]}}'
```

Um exemplo de plano:

1. Envie a política rígida em modo só de relatório em todas as páginas, e junte os relatórios por algumas semanas.
2. Agrupe-os. Mova os scripts da loja para arquivos ou dê um nonce a eles, e liste os hosts realmente necessários.
3. Bloqueie primeiro nas páginas que mais importam e menos mudam, como a de pagamento.
4. Bloqueie em todas e mantenha os relatórios ligados, porque um relatório novo pode ser um erro de um colega ou um ataque.

Um bom plano observa antes de bloquear, remove `'unsafe-inline'` em vez de aceitá-lo para sempre e trata os relatórios como textos de visitantes. A página usa `report-uri`, que é antigo e simples. O padrão agora prefere [`report-to`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/report-to), e um serviço de verdade pode enviar os dois.

[Voltar para a aula](../content-security-policy/README.pt-BR.md)

## Formulários de outro site

1. O ataque funciona nos três:

- (a) `http://127.0.0.1:9000` começa com esse texto, e `http://127.0.0.1.other-site.example` também. Compare o valor inteiro.
- (b) O valor é o mesmo para todo mundo. O Bruno o lê na própria página e o escreve no formulário falso.
- (c) `Strict` também compara sites, e a porta 9000 do mesmo host é o mesmo site. Ajudaria contra `localhost:9000`, onde `Lax` já bastava para um formulário.

2. Nada. `check_form` deixa todo GET passar, e `Lax` envia o cookie com um link. Qualquer página com um link para esse endereço, com qualquer texto, faz a Carla aprovar. Programas que abrem links para procurar vírus ou mostrar uma prévia também podem fazer isso, se tiverem uma sessão. Um bom fluxo: o e-mail tem um link para `GET /orders/2`, que só mostra o pedido, e a Carla aperta ali o botão "Approve 3500 cents". É um POST com o token, e a Carla vê o preço antes de decidir.

3. Uma solução, com `from app.forms import token_of` no topo. Um token em `data` substitui o que `Browser` acrescenta:

```python
def test_the_token_of_bruno_does_not_work_for_ana(log_in):
    ana, bruno = log_in("ana"), log_in("bruno")
    form = {"phone": "555-0666", "greeting": "Hello", "form_token": token_of(bruno.cookies["stockgate_session"])}
    assert ana.post("/profile", data=form).status_code == 403
    assert "555-0666" not in ana.get("/profile").text
```

A resposta é 403. A linha com `hmac.compare_digest` decide: ela calcula o token da sessão que veio no cookie, que é a da Ana. O teste não envia `Origin`, então aqui o token trabalha sozinho.

[Voltar para a aula](../forms-from-another-site/README.pt-BR.md)

## CORS sem brechas

1. As quatro aceitam mais alguém:

```text
origin of the page                                  A  B  C  D  E
https://app.nortefrio.example                       R  R  R  R  -
https://other-site.example                          R  -  -  -  -
null                                                R  R  -  -  -
https://evilnortefrio.example                       R  -  R  -  -
https://app.nortefrio.example.other-site.example    R  -  -  R  -
http://app.nortefrio.example                        R  -  R  -  -
```

A última linha é fácil de esquecer. Sem HTTPS, alguém na mesma rede consegue escrever as respostas de `http://app.nortefrio.example`, e a regra C deixa essa página ler os dados privados.

2. Uma solução, que também está em `fixed.py`. `python try_origins.py fixed` a executa:

```python
ALLOWED = {PARTNER}


def rule_e(origin):
    headers = {"Vary": "Origin"}
    if origin in ALLOWED:
        headers.update(allow(origin))
    return headers
```

Um segundo parceiro é mais uma linha em `ALLOWED`. Quando a lista cresce, isso é bom: alguém precisa escrever cada nome.

3. A primeira: todas as origens. O navegador recusa `*` com cookies, então o middleware, na versão deste guia, ajuda demais: responde com a origem que pediu. Enviamos `https://other-site.example` e a recebemos de volta, com a permissão de credenciais. A segunda: qualquer nome que termina com essas letras, como `https://evilnortefrio.example`, porque `.*` aceita tudo, e o ponto antes de `example` aceita qualquer caractere. Uma melhor:

```python
app.add_middleware(CORSMiddleware, allow_origins=["https://app.nortefrio.example"], allow_credentials=True)
```

Uma boa resposta também pergunta antes se o cookie é mesmo necessário. Se os dados são públicos, `*` sem credenciais é mais simples e seguro.

[Voltar para a aula](../cors-without-holes/README.pt-BR.md)

## Páginas dentro de páginas

1. (a) Sim. `default-src` não diz nada sobre quem mostra a página. (b) Sim. O valor é obsoleto, o navegador ignora o cabeçalho, e não sobra nada. (c) Sim. A política cita esse site, e o cabeçalho antigo é ignorado. Testamos o mesmo par em duas portas locais no Chromium 159, e a página apareceu. (d) Não. Só páginas da mesma origem podem mostrá-la.

2. Um exemplo de projeto:

- Uma página nova, `/waiting`, só para os funcionários, com um número e uma lista de itens. As outras páginas continuam com `'none'`.
- Ela envia `frame-ancestors https://intranet.nortefrio.example` e nenhum `X-Frame-Options`, porque o cabeçalho antigo não consegue citar um parceiro.
- Ela não tem formulário. Cada item é um link que abre o portal em uma aba nova, com `target="_blank"`, e a aprovação acontece lá, com o endereço do portal visível.
- Os dois nomes são o mesmo site, então `SameSite=Lax` continua como está. Com um parceiro de outro domínio, o cookie precisaria de `SameSite=None`, e isso enfraquece todas as páginas.

Uma boa resposta abre uma página e não o portal, cita uma origem exata, não tem botão que muda dados e diz o que acontece com o cookie.

3. Por exemplo: "O token prova que o formulário veio da nossa página, e nesse ataque ele veio mesmo. A pessoa foi enganada sobre o que estava apertando, e só o navegador pode evitar isso, não mostrando a nossa página ali."

[Voltar para a aula](../pages-inside-pages/README.pt-BR.md)

## Cabeçalhos com motivo

1. O 403 do estranho e o 500. Os dois são criados dentro de `only_this_machine`, que agora é a mais externa, então saem sem passar pela sua função. O 401, o 404 e o redirecionamento vêm de dentro e mantêm os cabeçalhos. O último middleware acrescentado é o primeiro a receber a requisição e o último a tocar na resposta.

2. Um exemplo de revisão:

- `Cross-Origin-Resource-Policy: same-origin` quebra o serviço: as fotos somem dos sites dos fornecedores. Envie `cross-origin`.
- `Cache-Control: no-store` o prejudica: cada visita baixa todas as fotos de novo. Arquivos públicos pedem um cache longo, como `public, max-age=86400`.
- `nosniff` é o importante aqui, junto com o `Content-Type` certo em cada foto.
- A política, os frames, o referrer e a janela não fazem mal, e fazem pouco por uma foto. Manter a política rígida custa pouco, para o caso de um arquivo ser aberto como página.

Uma boa resposta acha os dois primeiros, dá um valor para cada um e não diz "remova tudo".

3. Quem visita o site principal não consegue mais abrir a página da impressora: o navegador troca `http` por `https`, e ninguém responde ali. Remover o cabeçalho não ajuda, porque cada navegador se lembra dele por até um ano. Um plano:

1. Liste os subdomínios, e dê HTTPS à impressora ou um nome fora desse domínio.
2. Envie `max-age=300`, sem os subdomínios, e observe.
3. Suba para uma semana, acrescente `includeSubDomains` e depois suba para um ano.
4. Se algo der errado, envie `max-age=0` por HTTPS. Só funciona para os navegadores que voltarem a visitar.

4. Os testes da etapa passam no seu portal. As diferenças que sobram devem ser pequenas: o número da versão, comentários e o que você fez do seu jeito nos módulos anteriores. Olhe cada uma e decida se a sua é uma escolha ou algo que você esqueceu. As marcas que ainda estão no código esperam os módulos M06, M07 e M08.

[Voltar para a aula](../headers-with-a-reason/README.pt-BR.md)
