# <img src="docs/logo.svg" alt="" width="36" height="43" align="absmiddle"> English Tech Interview

[English](README.md) | **Português (Brasil)**

**Versão 1.0.0**

Uma skill para agentes de código com IA: uma simulação de entrevista de emprego falada, em inglês, sobre os assuntos técnicos que você escolher.
No final, você recebe um relatório em inglês ou português com o nível CEFR estimado, seus erros com as correções, uma nota técnica e, se quiser, a clareza da sua fala.

**[Veja uma demo clicando aqui](https://andreluizsecco.github.io/english-tech-interview/demo/?lang=pt)**: um painel e vinte relatórios de entrevista de uma pessoa fictícia que evolui ao longo de um mês, para explorar antes de instalar qualquer coisa.

| Dashboard | Relatório de cada entrevista | Compartilhe seu progresso |
|---|---|---|
| ![Dashboard](docs/dashboard.png) | ![Relatório de cada entrevista](docs/report.png) | ![Compartilhe seu progresso](docs/share.png) |

### Por dentro do relatório

Cada entrevista gera o próprio relatório. Estas são as seções dele, com dados de exemplo de uma pessoa fictícia. A página também pode ser vista em português.

**O que foi bem**: os pontos fortes do seu inglês e das suas respostas técnicas.

![O que foi bem](docs/report-good.png)

**Correções**: o que você disse, com o erro riscado, ao lado da forma correta e do motivo.

![Correções](docs/report-corrections.png)

**Pronúncia**: a clareza da sua fala e as palavras que foram mal entendidas, com a forma de dizer cada uma.

![Pronúncia](docs/report-pronunciation.png)

**Prática**: os próximos exercícios e as palavras para acrescentar ao seu vocabulário.

![Prática](docs/report-practice.png)

**Técnico**: sua nota por habilidade e o que estudar.

![Técnico](docs/report-technical.png)

**Perguntas**: a nota de cada resposta, o que foi bom ou faltou e uma resposta mais forte para treinar em voz alta.

![Perguntas](docs/report-questions.png)

**Conversa**: a transcrição, com cada erro ligado à sua correção.

![Conversa](docs/report-conversation.png)

## Do que você precisa

**O jeito mais simples:** mande o link deste repositório para o seu agente de código e peça para ele instalar a skill. Provavelmente isso já é o suficiente:

```text
Instale esta skill e siga as instruções dela: https://github.com/andreluizsecco/english-tech-interview
```

O agente precisa de permissão para rodar comandos e usar a internet, e pode pedir que você aprove alguns passos. Se a skill não aparecer depois, abra uma nova sessão.

Os requisitos técnicos são:

- Python 3.9 ou mais recente.
- Um agente de código com IA que leia skills e rode comandos no seu computador (Claude Code, Codex, Gemini CLI, GitHub Copilot ou similar).

## Formas de conversar

A **conversa por voz** é o que mais se parece com uma entrevista real: você fala e o entrevistador responde em voz alta. Com **ditado**, você fala e lê as respostas. Digitar também funciona, mas não treina a sua fala.

| Agente | Conversa por voz | Ditado |
|---|---|---|
| Claude Code | [App desktop do Claude](https://code.claude.com/docs/en/desktop#talk-to-claude-in-a-voice-call): abra uma sessão e clique em **Talk to Claude** (beta, planos pagos) | [`/voice`](https://code.claude.com/docs/en/voice-dictation) no terminal, ou a extensão do VS Code |
| Codex | [App desktop do ChatGPT](https://learn.chatgpt.com/docs/features/voice): **Start voice chat** em uma tarefa do Codex (planos pagos). No terminal: [`/voice` ou F8](https://learn.chatgpt.com/docs/developer-commands), se a sua versão tiver | [App desktop do ChatGPT](https://learn.chatgpt.com/docs/prompting#use-voice-dictation) |
| GitHub Copilot | [VS Code](https://code.visualstudio.com/docs/configure/accessibility/voice): botão **Voice Mode** no chat (experimental, planos individuais) | [`/voice`](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/voice-input) no Copilot CLI, ou o ditado que já vem no VS Code |
| Gemini CLI | Não consta na documentação | [`/voice`](https://github.com/google-gemini/gemini-cli/blob/main/docs/reference/configuration.md), experimental: antes, ative `experimental.voiceMode` nas configurações |

Esses recursos mudam com frequência e podem depender do seu plano, então confira os links. Só a chamada de voz no app desktop do Claude foi testada com esta skill.

**A transcrição** também depende do agente. Os scripts leem a conversa que o Claude Code, o Codex e o Gemini CLI guardam no seu computador. Nos outros, como o GitHub Copilot, o próprio agente a reconstrói, com menos exatidão.

Um chat web, como o chatgpt.com, não funciona: ele não roda comandos no seu computador.

## Instalação manual

Se preferir fazer você mesmo, copie esta pasta, ou clone o repositório, para a pasta de skills do seu agente. O nome da pasta precisa ser `english-tech-interview`.

| Agente | Pasta | Como chamar |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/english-tech-interview` | `/english-tech-interview` ou é só pedir |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/english-tech-interview` | `$english-tech-interview` ou é só pedir |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md) | `~/.gemini/skills/english-tech-interview` (ou `~/.agents/skills/`) | É só pedir |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) | `~/.copilot/skills/english-tech-interview` (ou `~/.agents/skills/`) | `/english-tech-interview` ou é só pedir |

```bash
git clone https://github.com/andreluizsecco/english-tech-interview.git ~/.claude/skills/english-tech-interview
```

Este exemplo é para o Claude Code. Em outro agente, troque a pasta do final pela que está na tabela.

No Windows, `~` é a sua pasta de usuário (`%USERPROFILE%`). Em qualquer outro agente, peça: "Leia o SKILL.md desta pasta e siga as instruções."

**Para atualizar:** rode `git pull` na pasta da skill. A versão aparece no fim do menu esquerdo do painel, e suas páginas passam para a versão nova na próxima vez que você iniciar uma entrevista ou abrir o painel pelo agente.

## Primeira execução: três perguntas

Diga "let's do a mock interview" (ou "quero fazer uma entrevista em inglês"). Na primeira vez, o agente pergunta:

1. **Quais assuntos e tecnologias?** Por exemplo: System Design, DevOps, .NET, Java, AWS. Vale a pena escolher, porque a entrevista fica mais próxima da vaga que você quer. O padrão é tudo.
2. **Em qual pasta** guardar os relatórios, o progresso e as transcrições?
3. **Quer avaliar a pronúncia?** Se sim, o microfone é gravado durante a entrevista, e um modelo de fala aberto, o Whisper, é baixado para essa mesma pasta. Com GPU NVIDIA: `large-v3`, cerca de 4,5 GB no total, incluindo as bibliotecas da própria NVIDIA, sob a licença dela (`speech install --cpu` evita isso). Sem ela: um modelo mais leve, de 0,6 a 1,6 GB. Evite uma pasta sincronizada com a nuvem (OneDrive, Dropbox, iCloud), porque o áudio temporário iria junto.

Tudo isso pode ser mudado depois: veja [Mudar a configuração depois](#mudar-a-configuração-depois).

## Treinar para uma vaga real

Na abertura, o agente pergunta o que você quer treinar: um tema, **uma vaga real** ou uma surpresa. Para usar uma vaga, escolha uma destas formas:

| Como | O que fazer |
|---|---|
| Link | Cole no chat |
| PDF ou outro documento | Anexe, ou cole o caminho do arquivo |
| Texto | Cole a descrição no chat |

O agente lê os requisitos e monta o caso e as perguntas de tecnologia com base neles. O relatório diz quais requisitos você demonstrou bem e quais ainda são um risco. O entrevistador faz o papel de alguém daquela empresa, com um caso inventado. Se a vaga não disser qual é a empresa, ele usa uma inventada do mesmo setor. É só uma simulação, sem ligação com a empresa real, e o nome dela fica fora do título do relatório e da imagem compartilhada.

Numa chamada de voz, cole no chat da mesma sessão enquanto a chamada continua. Alguns sites, como o LinkedIn, podem pedir login e impedir a leitura: nesse caso, cole o texto.

## Mudar a configuração depois

Nada do que você respondeu na primeira configuração é definitivo. Peça com suas palavras, quando quiser, ou rode o comando:

| Para mudar | Fale | Comando |
|---|---|---|
| Assuntos | "Mude os assuntos para DevOps e nuvem" | `setup --topics "DevOps; Cloud computing"` |
| Voltar para tudo | "Quero todos os assuntos" | `setup --topics default` |
| Tecnologias | "Foque em Java e AWS" | `setup --technologies "Java; AWS"` |
| Vaga desejada | "Meu alvo é uma vaga de engenheiro de plataforma sênior" | `setup --job "Senior platform engineer"` |
| Pasta | "Mude a pasta dos relatórios" | `setup --folder "CAMINHO"` |
| Pronúncia | "Ligue a pronúncia" / "desligue" | `setup --pronunciation on` / `off` |
| Seu nome | "Me chame de Ana" | `setup --name "Ana"` |
| Microfone | "Use outro microfone" | `config --microphone "NOME"` |

Só muda o que você pedir. Se trocar a pasta, mova você mesmo os relatórios antigos para manter o histórico. O modelo de fala também é procurado na pasta nova: mova a pasta `.speech` ou baixe de novo.

## Como é uma entrevista

1. O entrevistador (um personagem) cumprimenta você. Se a gravação estiver ligada, você é avisado antes.
2. Você se apresenta e fala da sua experiência.
3. Você recebe um case de uma empresa fictícia e desenha a solução em voz alta, além de algumas perguntas sobre tecnologia.
4. Não há correções durante a conversa. Tudo vai para o relatório.
5. Você encerra quando quiser, confirma, e o relatório abre.

## O que falar

As frases são em inglês, como na entrevista. Pode usar suas próprias palavras.

| Fale | O que acontece |
|---|---|
| "Let's do a mock interview" | Começa uma entrevista |
| "Let's talk about event-driven architecture" / "Surprise me" | Escolhe o tema, ou sorteia um |
| "I have a real job posting" | Usa o link, o PDF ou o texto da vaga que você puser no chat |
| "Yes, switch to his voice" | Aceita a voz que o entrevistador oferece |
| "Switch to a British female voice" | Troca a voz do entrevistador (aqui, britânica e feminina) |
| "Which voices do you have, with accent and gender?" | Lista as vozes, com sotaque e gênero |
| "Use a Canadian accent for the whole interview" | Muda o sotaque até o fim |
| "Can you repeat that?" / "Slower, please" | Repete ou fala mais devagar |
| "Give me a minute" / "Let's pause" | Pausa (veja o limite de 10 minutos abaixo) |
| **"Let's finish the interview"** e depois **"Yes, generate the report"** | Encerra e gera o relatório |
| **"Stop, no report"** | Encerra sem relatório e apaga a gravação |

Os pedidos sobre voz e sotaque valem para a chamada de voz do Claude. Nos outros apps, escolha a voz nas configurações deles. O resto vale em qualquer um.

Numa chamada de voz do Claude, a voz só muda quando você pede ou aceita a oferta. Os sotaques encontrados lá até agora são americano, britânico, canadense e francês; isso pode mudar.

## Seu áudio

Só com a avaliação de pronúncia ligada:

- O microfone é gravado somente durante a entrevista, e o arquivo fica no seu computador.
- Ele é apagado assim que a medição termina.
- Se você sair sem encerrar, ele se apaga sozinho: 10 minutos de silêncio param a gravação, e o arquivo é apagado no máximo 30 minutos depois.
- Para apagar na hora, diga "Stop, no report" ou rode `python scripts/interview.py cleanup`.

Fones de ouvido ajudam, para o microfone não captar o entrevistador.

## As páginas

Na sua pasta: `index.html` (painel com o seu progresso) e, em `interviews/`, um `english-tech-interview-AAAA-MM-DD-HH-MM.html` por entrevista. Funcionam sem internet. Em espanhol, a interface é traduzida e as explicações escritas para cada entrevista ficam em inglês. Dá para trocar o idioma (inglês, português ou espanhol) e o tema (claro / escuro) e criar uma imagem para compartilhar o seu progresso ou uma entrevista. No LinkedIn, X e WhatsApp, um clique copia a imagem e abre o site com o seu texto, e você cola a imagem. No Instagram, que pede um arquivo, um clique baixa a imagem, copia o texto e abre o site: clique em Criar (+), escolha a imagem e cole o texto. Nada é publicado sem você.

## Privacidade

- Os scripts não enviam nada. Eles só baixam o modelo de fala e suas bibliotecas, se você pedir.
- **A conversa em si passa pelo provedor de IA que você usa**, nos termos dele. Não diga nada confidencial sobre a sua empresa ou seus clientes.
- Suas configurações ficam em `~/.english-tech-interview/config.json`, fora da pasta da skill.

## Comandos

O agente roda esses comandos por você. A partir da pasta da skill (use `python3` se precisar): `python scripts/interview.py <comando>`

| Comando | O que faz |
|---|---|
| `status` | Mostra se o setup foi feito, suas preferências e a situação do modelo de fala |
| `setup [--name X] [--topics "A; B" \| default] [--technologies "X; Y"] [--job "..."] [--folder PATH] [--pronunciation on\|off]` | Primeiro setup e mudanças; só muda o que você informar |
| `speech check \| install [--model M] \| status [--wait SEGUNDOS] \| remove` | Gerencia o modelo de fala; o download roda em segundo plano |
| `start` | Começa uma entrevista |
| `transcript --id ID` | Reúne a conversa |
| `pronunciation --id ID` | Mostra o resultado da pronúncia |
| `discard --id ID` | Encerra sem relatório e apaga a gravação |
| `cleanup` | Apaga gravações que sobraram |
| `build --id ID [--open]` | Gera um relatório |
| `index [--open]` | Gera o painel de novo |
| `mic [--test]` | Lista os microfones ou testa o volume |
| `config [--microphone "NOME"]` | Mostra as configurações ou escolhe o microfone |

## Limites

- Níveis e notas são estimativas feitas por uma IA. **Não valem como certificado.**
- O resultado de pronúncia é um indício: ruído ou um nome incomum podem parecer um erro.
- A gravação foi testada no Windows. **macOS e Linux ainda não foram testados.** No Linux pode ser preciso rodar `sudo apt install libportaudio2 python3-venv`.

## Estrutura de pastas

```
english-tech-interview/      a skill
  SKILL.md                   instruções para o agente
  VERSION                    versão da skill
  scripts/                   scripts Python
  assets/                    cenários e estilos das páginas
  references/                guia de avaliação
  licenses/                  avisos de terceiros

sua pasta de relatórios/
  index.html                 painel
  interviews/                uma página por entrevista
  .work/                     avaliações, transcrições, áudio temporário
  .speech/                   ambiente Python e modelo de fala
```

## Desinstalação

1. Apague a pasta da skill.
2. Apague `~/.english-tech-interview`.
3. Na pasta de relatórios, apague `.speech` (modelo e bibliotecas) e o restante, se não quiser guardar o histórico.

## Licença

[MIT](LICENSE). Trabalhos de terceiros e downloads: [licenses/README.md](licenses/README.md).
