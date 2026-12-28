# Cabeçalhos de segurança

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

O que cada cabeçalho pede ao navegador, o valor que o Stockgate envia e o que isso custa.

## Content-Security-Policy

Diz ao navegador o que uma página pode carregar e executar. Um script que entra quando o escape falha não executa.

**Forma**

```http
Content-Security-Policy: directive source source; directive source
```

**Exemplo**

```http
Content-Security-Policy: default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'
```

**Cuidado:** `'unsafe-inline'` para scripts devolve quase tudo o que a política tirou do atacante. Para um script dentro da página, use um nonce novo em cada resposta.

**Aprenda:** [Política de conteúdo (CSP)](../../modules/m05/content-security-policy/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy)

## frame-ancestors

A diretiva da política que diz quem pode mostrar esta página dentro de outra. Ela barra o clickjacking.

**Forma**

```http
Content-Security-Policy: frame-ancestors 'none'
Content-Security-Policy: frame-ancestors 'self'
Content-Security-Policy: frame-ancestors https://partner.example
```

**Exemplo**

```python
assert "frame-ancestors 'none'" in HEADERS["Content-Security-Policy"]
```

**Cuidado:** `default-src 'none'` não a cobre, então escreva-a. Ela funciona só no cabeçalho, e não em uma tag `meta` da página.

**Aprenda:** [Páginas dentro de páginas](../../modules/m05/pages-inside-pages/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors)

## X-Frame-Options

O jeito mais antigo de recusar ser mostrado dentro de outra página. Mantenha para navegadores antigos, com o mesmo sentido da política.

**Forma**

```http
X-Frame-Options: DENY
X-Frame-Options: SAMEORIGIN
```

**Exemplo**

```http
X-Frame-Options: DENY
```

**Cuidado:** `ALLOW-FROM` é obsoleto, e os navegadores modernos ignoram o cabeçalho inteiro quando o encontram. Para aceitar um parceiro, use `frame-ancestors`.

**Aprenda:** [Páginas dentro de páginas](../../modules/m05/pages-inside-pages/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Frame-Options)

## X-Content-Type-Options

Diz ao navegador para acreditar no tipo declarado e não adivinhar outro pelo conteúdo. Um documento que parece uma página não é aberto como página.

**Forma**

```http
X-Content-Type-Options: nosniff
```

**Exemplo**

```http
Content-Type: application/pdf
X-Content-Type-Options: nosniff
```

**Cuidado:** O tipo declarado precisa estar certo. Se o tipo vem do visitante e diz `text/html`, o navegador obedece. Scripts e estilos com um tipo errado param de funcionar.

**Aprenda:** [Cabeçalhos com motivo](../../modules/m05/headers-with-a-reason/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options)

## Referrer-Policy

Decide quanto do endereço da sua página vai para o próximo site. Outro site não fica sabendo qual pedido estava aberto.

**Forma**

```http
Referrer-Policy: same-origin
Referrer-Policy: strict-origin-when-cross-origin
```

**Exemplo**

```http
Referrer-Policy: same-origin
```

**Cuidado:** `no-referrer` parece mais rígido, e então o navegador envia `Origin: null` nos seus próprios formulários. Um portal que confere a origem recusa o próprio login.

**Aprenda:** [Cabeçalhos com motivo](../../modules/m05/headers-with-a-reason/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy)

## Cross-Origin-Resource-Policy

Impede outra origem de carregar a sua resposta como imagem, script ou outro recurso da página dela.

**Forma**

```http
Cross-Origin-Resource-Policy: same-origin
Cross-Origin-Resource-Policy: same-site
Cross-Origin-Resource-Policy: cross-origin
```

**Exemplo**

```http
Cross-Origin-Resource-Policy: same-origin
```

**Cuidado:** Ele não é CORS: fecha o carregamento de um recurso, e não abre uma leitura. Imagens que outros sites precisam mostrar pedem outro valor.

**Aprenda:** [Cabeçalhos com motivo](../../modules/m05/headers-with-a-reason/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Resource-Policy)

## Cross-Origin-Opener-Policy

Separa a sua janela de uma página de outra origem que a abriu, para essa página não manter nenhum controle sobre ela.

**Forma**

```http
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin-allow-popups
```

**Exemplo**

```http
Cross-Origin-Opener-Policy: same-origin
```

**Cuidado:** Um login ou um pagamento que abre uma janela de outro site pode parar de funcionar. Teste esse caminho antes de enviar o cabeçalho a todos.

**Aprenda:** [Cabeçalhos com motivo](../../modules/m05/headers-with-a-reason/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Opener-Policy)

## Cache-Control: no-store

Pede a todo cache que não guarde a resposta. Em um computador compartilhado, o botão "voltar" não mostra um pedido depois do logout.

**Forma**

```http
Cache-Control: no-store
```

**Exemplo**

```python
return pages.TemplateResponse(request, "second_factor.html", {"person": person, "secret": secret},
                              headers={"Cache-Control": "no-store"})
```

**Cuidado:** `no-cache` é outra coisa: deixa o cache guardar a resposta e perguntar antes de usá-la. Uma imagem pública não precisa de `no-store`, e fica mais lenta com ele.

**Aprenda:** [Cabeçalhos com motivo](../../modules/m05/headers-with-a-reason/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control)

## Strict-Transport-Security

Pede ao navegador para usar só HTTPS com este host por um número de segundos. Também é conhecido como HSTS.

**Forma**

```http
Strict-Transport-Security: max-age=seconds
```

**Exemplo**

```python
if os.environ.get("STOCKGATE_HTTPS") == "1":
    sent = {**HEADERS, "Strict-Transport-Security": "max-age=31536000"}
```

**Cuidado:** O navegador o memoriza, e só uma resposta por um HTTPS que funciona consegue desfazer isso. Comece com um tempo curto, e acrescente `includeSubDomains` só com a lista de todos os subdomínios.

**Aprenda:** [Cabeçalhos com motivo](../../modules/m05/headers-with-a-reason/README.pt-BR.md) · [Documentação](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Ataques pelo navegador](../browser-attacks/README.pt-BR.md) · [Próxima: Escolhas de criptografia](../cryptography-choices/README.pt-BR.md)
