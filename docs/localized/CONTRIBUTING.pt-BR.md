# Como contribuir

[English](../../CONTRIBUTING.md) · [Português](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md)

Todo PR passa pelos mesmos gates: escopo aprovado, base conferida, branch focada, implementação com testes, logs do Actions lidos no HEAD exato, Codex Review no HEAD exato, achados corrigidos e revalidados, auditoria final separada, autorização explícita do squash e conferência da `main` depois do merge. Sem push direto na `main`, auto-merge, bypass, force push ou conversa de revisão sem resolver. Sinal verde não é autorização, e nenhum check é desativado para fazer merge. Os commits usam Conventional Commits em inglês e o e-mail noreply do mantenedor.

Um PR pode reunir os módulos de um mesmo sprint, com pelo menos um commit por módulo. Colaboradores podem escrever em paralelo, cada um em sua pasta; um só integrador altera os arquivos comuns, revisa o conjunto e responde pelo PR.

## Verificações

Você precisa do Python 3.12 e do Git. Estas usam só a biblioteca padrão:

```bash
python scripts/validate.py
python -m scripts.validate_curriculum
python -m scripts.presentation
python -m scripts.validate_assets
python -m unittest discover -s tests -v
```

Para testar o Stockgate e executar os ataques na sua máquina, instale os pacotes travados em um ambiente virtual:

```bash
python -m pip install --require-hashes -r stockgate/requirements/dev.txt
python -m scripts.security_smoke
```

O mesmo comando prova o verificador da prática, `practice/check.py`, contra os exemplos de `practice/fixes.json`.

Os projetos do M09 e os desafios do M11 ficam em `practice/m09` e `practice/m11`, cada um com um início, uma resposta, testes fixos e defeitos plantados. As páginas dos quizzes, desafios e entrevistas vêm dos arquivos de `assessments`: edite esses arquivos e crie as páginas de novo. No mesmo ambiente, prove um exercício e os quizzes que têm uma conferência:

```bash
python -m scripts.practice_contract m09/search-without-injection
python -m scripts.assessments --write
python -m scripts.assessments --run
```
