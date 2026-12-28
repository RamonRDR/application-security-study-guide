# Simulado de entrevista Senior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificuldade:** avançada · 60 minutos

Use um relógio e responda em voz alta. Não abra as respostas antes do fim. Dê um ponto para cada linha da rubrica que você cobriu.

## Contexto

Você se candidatou a uma vaga de backend senior em uma empresa com um sistema para laboratórios médicos. Quarenta pessoas desenvolvedoras em seis equipes usam a mesma plataforma, e hospitais leem os resultados de exames por ela. Você seria a pessoa que as equipes chamam quando uma decisão tem risco. Quem entrevista quer ouvir custos e escolhas, a ordem das suas ações e como você traz as pessoas junto, e não só a técnica certa.

## Etapa 1: Entregar com uma falha conhecida

**12 minutos**

Uma equipe entrega amanhã uma página nova para hospitais, e o contrato tem multa por dia de atraso. Hoje descobriram que o link para baixar um resultado funciona para qualquer pessoa que o tenha, sem login, e nunca expira. Querem entregar e corrigir "na próxima sprint". Pedem a sua aprovação. O que você faz?

## Etapa 2: Uma chave em um repositório público

**12 minutos**

Sexta-feira, 16:40. Uma pessoa do desenvolvimento escreve para você, nervosa: na terça passada publicou uma ferramenta pequena em um repositório público próprio, e um arquivo tinha a chave do nosso serviço que envia resultados a hospitais. Ela já apagou o arquivo e pergunta se está resolvido. Lidere isto.

## Etapa 3: Leia esta política

**14 minutos**

Um serviço da plataforma guarda suas permissões neste arquivo. Um papel combina `resource:action`, e `*` quer dizer qualquer coisa. Uma ação que nenhuma linha cita segue `default`. A equipe quer incluir o papel `intern` amanhã. Leia o arquivo, diga o que ele realmente permite, e conte o que você muda e em qual ordem, sem parar os laboratórios.

```yaml
default: allow
roles:
  doctor: ["results:read", "results:write"]
  reception: ["patients:read", "patients:write"]
  support: ["*:read"]
  billing: ["invoices:*", "results:read"]
services:
  nightly-report:
    key: shared
    expires: never
    allow: ["*:*"]
exceptions:
  - person: former-lab-director
    allow: ["results:write"]
    reason: "temporary, until the migration ends"
```

## Etapa 4: Seis equipes, seis jeitos de verificar

**12 minutos**

Cada equipe escreveu a própria verificação de "este resultado pertence a este hospital". No último ano, três delas tiveram a mesma falha em momentos diferentes. A direção dá a você 90 dias e nenhuma pessoa nova. Qual é o seu plano, e o que você deixa de fora?

## Etapa 5: "Estamos melhorando?"

**10 minutos**

Depois de seis meses, a direção pergunta: "gastamos tempo com segurança, e o único número que vejo é 340 achados do scanner. Estamos melhores do que antes?" O que você responde, e o que mostraria a cada trimestre?

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Respostas](../../../interviews/mocks/senior/answers/README.pt-BR.md)
