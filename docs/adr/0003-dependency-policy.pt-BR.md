# Pacotes e versões fixadas

[English](0003-dependency-policy.md) · [Português](0003-dependency-policy.pt-BR.md) · [Español](0003-dependency-policy.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

O Stockgate usa FastAPI, Jinja2, python-multipart, Uvicorn, pytest e o SQLite do Python. Todas as etapas compartilham um só conjunto de pacotes travados em `stockgate/requirements`, com versões exatas e hashes para Linux e Windows. Um pacote entra na trava só no sprint que o usa. As falhas do guia são plantadas no próprio código: ele nunca instala um pacote com falha conhecida para ensinar sobre ela. As actions são fixadas pelo SHA completo do commit. Os ataques, os validadores e os testes deles usam só a biblioteca padrão do Python. As versões são revisadas antes de cada release, e uma atualização é um PR focado.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
