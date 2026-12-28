# Plataformas e versões

[English](0010-platform-compatibility.md) · [Português](0010-platform-compatibility.pt-BR.md) · [Español](0010-platform-compatibility.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

O CI verifica Python 3.12 nos runners `ubuntu-latest` e `windows-latest` do GitHub. Os rótulos dos runners e os programas deles mudam com o tempo, então um resultado vale para a data da execução. Os ataques falam HTTP diretamente e não abrem um navegador: uma aula sobre defesa do navegador diz o que foi visto em um navegador real e em qual. macOS e máquinas ARM não são testados no CI, e o guia diz isso. Os comandos aparecem em Bash e PowerShell quando são diferentes.

As categorias seguem o OWASP Top 10 de 2025. O guia aponta para os documentos do OWASP e os explica com texto próprio, porque a licença deles (CC BY-SA) não é a licença deste guia.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
