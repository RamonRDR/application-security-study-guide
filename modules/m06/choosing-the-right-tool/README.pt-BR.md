# Hash, assinatura ou cifra

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escolher entre hash, assinatura e cifra pela pergunta que precisa ser respondida

## Pré-requisitos

[Cabeçalhos com motivo](../../m05/headers-with-a-reason/README.pt-BR.md) e a sua pasta `my-stockgate`, com as correções do M05.

## Conceitos

"Ciframos as senhas com SHA-256." "A chave está segura, está em base64." As duas frases aparecem em projetos reais, e as duas citam a ferramenta errada. Comece pela pergunta que você precisa responder, e a ferramenta vem dela:

| Pergunta | Ferramenta | Quem consegue fazer | Dá para desfazer? |
|---|---|---|---|
| Mudou por acidente? | Hash, como o SHA-256 | Qualquer pessoa | Não |
| Veio de alguém que tem a nossa chave? | HMAC | Quem tem a chave | Não |
| Quem fez, para pessoas que não podem conseguir fazer? | Assinatura | O dono da chave privada. Todos podem conferir | Não |
| Quem pode ler? | Cifra | Quem tem a chave | Sim, com a chave |
| Esta é a senha certa? | Hash lento com sal | Qualquer pessoa, devagar | Não |

O base64 não está na tabela. Ele só escreve bytes com letras comuns, e qualquer pessoa lê de volta. Não protege nada.

Você já usa duas dessas ferramentas. O portal guarda o SHA-256 de cada identificador de sessão, o campo escondido dos formulários é um HMAC, e os códigos do celular são um HMAC da hora.

Nunca invente o seu próprio algoritmo, e não junte à mão as peças de um conhecido. Um engano ali não causa erro: tudo parece funcionar. O Python traz hashes e HMAC, e não traz cifra. Para isso, use uma biblioteca mantida, como o [Fernet, da cryptography](https://cryptography.io/fernet.html), que esconde o texto e também percebe uma mudança.

## Exemplos

A Nortefrio envia uma lista de preços, e alguém a muda no caminho. Leia `practice/m06/choosing-the-right-tool/three_tools.py`. Estas são as duas funções importantes:

```python
def fingerprint(message):
    """A hash. Anyone can calculate it."""
    return hashlib.sha256(message).hexdigest()


def seal(message, key):
    """An HMAC. Only who has the key can calculate it."""
    return hmac.digest(key, message, "sha256").hex()
```

Execute a partir de `my-stockgate`:

```bash
python ../application-security-study-guide/practice/m06/choosing-the-right-tool/three_tools.py
```

## Resultados esperados

```text
base64, on the way:            UGFwZXIgYm94ZXM6IDEyMDAw
base64, read by anyone:        Paper boxes: 12000
hash, list changed:            refused
hash, list and hash changed:   accepted
HMAC, nothing changed:         accepted
HMAC, list and seal changed:   refused
```

Veja a quarta linha. Um hash enviado junto com a mensagem não para um atacante, que muda a mensagem e calcula o hash de novo. Na última linha, o atacante precisa adivinhar a chave, e o selo é recusado. Os comandos deste módulo foram executados no Linux.

## Erros comuns

Cifrar senhas: quem pega a chave lê todas, e o portal nunca precisa ler uma. Esconder um telefone atrás de um hash: os telefones possíveis são poucos, e um programa tenta todos. Juntar a chave e a mensagem em um SHA-256 comum: use HMAC, que foi feito para isso. Acreditar que a cifra prova quem enviou um texto: algumas formas não percebem uma mudança.

## Segurança

A chave do exemplo é criada em cada execução e desaparece. Nunca cole uma chave ou uma senha reais em um site que "decodifica" ou "calcula" para você: a partir dali, outra pessoa a tem.

## Atividade guiada

1. Escolha a ferramenta para cada caso e escreva a pergunta que ela responde: (a) conferir se um backup foi copiado sem danos; (b) a transportadora precisa provar que um aviso de entrega é dela; (c) guardar a conta bancária de um fornecedor, que os funcionários precisam ler; (d) publicar um programa que milhares de pessoas vão conferir; (e) guardar um código de recuperação com 256 bits aleatórios; (f) guardar uma senha.
2. Em `people`, a coluna `second_factor` tem o segredo do celular em texto puro. Por que o portal não pode guardar só o hash dele? Um colega propõe cifrá-lo com uma chave escrita no mesmo banco. Diga o que muda para quem copia o arquivo e proponha um lugar melhor para a chave.
3. Com o seu lugar melhor, cite dois ataques que ainda leem o segredo.

Compare com a [resposta](../answers/README.pt-BR.md#hash-assinatura-ou-cifra).

## Resumo

Pergunte primeiro: mudou, quem fez, quem pode ler, ou é a senha certa? Hash, HMAC ou assinatura, cifra e hash lento respondem nesta ordem. O base64 não responde nenhuma. Use uma ferramenta conhecida e decida onde a chave dela mora.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Atualizar senhas guardadas](../upgrading-stored-passwords/README.pt-BR.md)
