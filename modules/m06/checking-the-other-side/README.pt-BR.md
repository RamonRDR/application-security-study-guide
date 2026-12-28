# Conferir o outro lado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Manter a conferência de certificados ligada em um cliente e explicar o que se perde sem ela

## Pré-requisitos

[Números que ninguém adivinha](../numbers-nobody-can-guess/README.pt-BR.md) e o programa `openssl`. A maioria dos sistemas Linux o tem. No Windows, o script encontra o que vem com o Git. Se você não tem nenhum, leia os resultados abaixo.

## Conceitos

Um programa envia a chave do feed a um parceiro por HTTPS. Um dia, ele para com `CERTIFICATE_VERIFY_FAILED`. Alguém procura a mensagem, encontra `verify=False`, e o programa volta a funcionar. Ele também funcionaria se estivesse falando com outra pessoa.

O HTTPS esconde a conversa da rede. Mas esconde entre você e quem? O certificado responde, e o cliente faz duas conferências antes de enviar qualquer coisa:

- **Quem assinou?** Uma autoridade em que esta máquina confia, direto ou por meio de outras. As datas também são conferidas aqui.
- **De quem é?** O nome no certificado é o nome que você chamou. Qualquer pessoa pode ter um certificado válido para um domínio próprio.

No Python, `ssl.create_default_context()` faz as duas, e o `urllib.request` também, sem nenhuma opção. Desligá-las mantém a cifra e perde a resposta de "quem". Um atacante no meio, como o dono de uma rede Wi-Fi falsa, recebe a sua chave bem cifrada.

Às vezes o erro é legítimo: uma empresa tem a própria autoridade para os servidores internos, e a sua máquina não a conhece. A correção é acrescentar essa autoridade, e não parar de conferir. Para o que mais o TLS protege, veja [HTTPS e certificados](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/https-tls/README.pt-BR.md), opcional.

## Exemplos

Copie a pasta da aula, a partir da pasta que contém `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m06/checking-the-other-side my-tls
cd my-tls
```

O arquivo `clients.py` tem quatro formas de preparar um cliente. Estas são três delas:

```python
def no_checks(authority):
    """What `verify=False` does in other libraries."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


def no_name(authority):
    """It checks who signed the certificate, and not whose certificate it is."""
    context = ssl.create_default_context(cafile=authority)
    context.check_hostname = False
    return context


def one_more_authority(authority):
    """Every check stays on, and the authority of the practice is accepted too."""
    context = ssl.create_default_context()
    context.load_verify_locations(authority)
    return context
```

A quarta, `default`, não muda nada. O programa `try_clients.py` cria certificados em uma pasta temporária e inicia três servidores em `127.0.0.1`, um de cada vez. O `partner` é o certo. O `impostor` diz que é o mesmo endereço, com um certificado de uma autoridade que ele inventou. O `neighbor` tem um certificado verdadeiro da nossa autoridade, para outro nome. Cada cliente tenta enviar uma chave de prática a cada servidor. Anote os doze resultados que você espera e execute:

```bash
python try_clients.py
```

## Resultados esperados

```text
partner   default             refused: unable to get local issuer certificate
partner   no_checks           has the key
partner   no_name             has the key
partner   one_more_authority  has the key
impostor  default             refused: unable to get local issuer certificate
impostor  no_checks           has the key
impostor  no_name             refused: unable to get local issuer certificate
impostor  one_more_authority  refused: unable to get local issuer certificate
neighbor  default             refused: unable to get local issuer certificate
neighbor  no_checks           has the key
neighbor  no_name             has the key
neighbor  one_more_authority  refused: IP address mismatch, certificate is not valid for '127.0.0.1'.
```

Só o último cliente entrega a chave ao parceiro e a mais ninguém. O `no_checks` entrega a todos. O `no_name` parece cuidadoso e cai com qualquer um que tenha um certificado da mesma autoridade. O primeiro cliente também é seguro: ele recusou o parceiro, e um erro é melhor que uma chave na mão errada.

## Erros comuns

"É só para os testes": a linha vai para a produção com o resto, então use uma autoridade de testes ali. "É só a rede interna": o atacante do M01 pode ser um colega ou uma máquina infectada. Esconder o aviso que a biblioteca mostra sobre isso: a brecha é a mesma, e mais silenciosa. Um erro depois de meses de trabalho normal: o certificado provavelmente venceu, e o dono do servidor precisa renovar. "This program needs openssl": veja os pré-requisitos.

## Segurança

As chaves privadas da prática vivem por um segundo e são apagadas com a pasta. Nunca faça commit de uma chave privada, nem de uma de testes. E nunca acrescente uma autoridade ao seu sistema inteiro por causa de um exercício: a partir dali, quem tem a chave dela consegue imitar qualquer site para você. Aqui, só um contexto confia nela.

## Atividade guiada

1. O `one_more_authority` confia nas autoridades da máquina e também na nossa. Escreva `only_ours`, um cliente que confia só na nossa, e acrescente a `CLIENTS`. Preveja os três resultados dele. Quando ele é uma escolha melhor?
2. Quatro solicitações chegam à sua equipe. Diga o que você faz com cada uma: (a) "expired certificate" em um parceiro, e o relatório precisa sair hoje; (b) um servidor interno com a autoridade da empresa; (c) "certificate is not valid for" quando você chama o servidor pelo número, como `10.0.0.5`; (d) um programa que desligou as conferências há dois anos e "nunca teve problema".
3. Escreva as palavras que você procuraria no código da sua equipe para achar conferências desligadas.

Compare com a [resposta](../answers/README.pt-BR.md#conferir-o-outro-lado).

## Resumo

Cifra sem conferir o outro lado protege a conversa com qualquer um, inclusive com o atacante. Mantenha a conferência da autoridade e do nome. Quando um servidor bom é recusado, corrija o certificado ou acrescente a autoridade dele àquele cliente.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Números que ninguém adivinha](../numbers-nobody-can-guess/README.pt-BR.md) · [Próxima: Trocar uma chave em uso](../changing-a-key-in-use/README.pt-BR.md)
