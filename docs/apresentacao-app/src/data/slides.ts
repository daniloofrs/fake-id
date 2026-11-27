import type { DimensionItem } from "@/components/ui/coverflow-carousel";

export interface SlideMeta {
  tag: string;
  note: string;
}

export const SLIDES_META: SlideMeta[] = [
  {
    tag: "01 · Gabriel · Capa",
    note: "[GABRIEL · ~15s] Boa tarde gente, meu nome é Gabriel, e o meu grupo é composto por João Marcelo e Danilo Marques e hoje vamos apresentar nosso jogo Fake ID! — Contar que vamos mostrar a jornada de criação, depois Danilo entra na prática (antes vs hoje, IAs e códigos) e João mostra o jogo ao vivo no telão.",
  },
  {
    tag: "02 · Gabriel · A Jornada",
    note: "[GABRIEL · ~35s] No dia que o Prof. Ravel apresentou o projeto extensionista, fomos para a biblioteca debater: escolhemos Python (linguagem que dominamos mais) e 2D top-down de fases (3D daria muito trabalho pelo tempo). Parecia uma ideia comum até surgir a ideia das fases com referências de jogos e filmes + McLovin como protagonista!",
  },
  {
    tag: "03 · Gabriel · 11 Dimensões",
    note: "[GABRIEL · ~20s] Pesquisamos bibliotecas, bons filmes e jogos para prender o jogador na história até a UNIESP. Fechar com: 'Diante tudo isso, Danilo vai falar agora sobre a criação em prática com códigos e IAs.'",
  },
  {
    tag: "04 · Danilo · Antes vs Hoje",
    note: "[DANILO · ~25s] Mostrar primeiro a '1ª Versão (feia)' (commit af891f3: retângulos cinzas, HUD bruto, quadrado azul) e alternar para 'Hoje (Fase 01)' com sombras 2.5D, esporos, Codec e partículas. Clique nas abas ou espere 7,5s; [P] trava.",
  },
  {
    tag: "05 · Danilo · IAs no Antigravity",
    note: "[DANILO · ~20s] Explicar que usamos exclusivamente o Antigravity, combinando Gemini 4 Carbon, Gemini 4 Argon, Gemini 4 Neon, Gemini 4 Hydrogen e Claude Opus 5.5 de forma geral no projeto, sempre sob regras fixas em AGENTS.md e revisão humana.",
  },
  {
    tag: "06 · Danilo · Código & Arquitetura",
    note: "[DANILO · ~25s] Mostrar o print real de levels/level_03.py no monitor: cada fase é um dicionário puro (LEVEL_DATA) sem lógica. Explicar os 3 pontos: levels/ só dados, main.py com 19 estados a 60 FPS e áudio em RAM + Save JSON.",
  },
  {
    tag: "07 · Danilo · Commits & Testes",
    note: "[DANILO · ~20s] Mostrar a evolução real do repositório: 204 commits no Git e 414 testes unittest rodando verdes no CI do GitHub Actions, empacotado em FakeID.exe via build.py para rodar em 1 clique.",
  },
  {
    tag: "08 · João · O Jogo no Telão",
    note: "[JOÃO · ~25s] João apresenta o combate que vai jogar ao vivo: troca de armas com [Tab], Teia do Homem-Aranha [E], Supremo [Q] que reflete projéteis em área e dispara a salva dos 4 mascotes passivos (Freddy, Tails, Woody = Cura, Mini Dino).",
  },
  {
    tag: "09 · João · Demo & QR Code",
    note: "[JOÃO / TODOS · ~15s + 35s demo] Convidar a turma a escanear o QR Code grande (aponta direto para Releases / FakeID.exe). Dar Alt+Tab para python main.py com o João jogando no telão (Ctrl+Shift+P libera F8 Imortal, F9 Pular Fase e M Mute; F11 Tela Cheia) e voltar ao Slide 9 no final.",
  },
];

export const DIMENSIONS: DimensionItem[] = [
  { code: "F01", short: "TLoU", name: "Zona de Quarentena (TLoU)", img: "/img/fase_01_ingame.png", gimmick: "Esporos + Barris", reward: "+20 HP & +10% Resist.", accent: "rgba(34, 197, 94, 0.22)" },
  { code: "F02", short: "GoW", name: "Reino Nórdico (GoW)", img: "/img/fase_02_ingame.png", gimmick: "Totem Criogênico", reward: "+10 ATK & Lâmina do Caos", accent: "rgba(56, 189, 248, 0.24)" },
  { code: "F03", short: "Minecraft", name: "Mina Cúbica (Minecraft)", img: "/img/fase_03_ingame.png", gimmick: "Blocos + TNT", reward: "+15% Def & Picareta", accent: "rgba(16, 185, 129, 0.22)" },
  { code: "F04", short: "FNAF", name: "Pizzaria (FNAF)", img: "/img/fase_04_ingame.png", gimmick: "Fliperama Fazbear", reward: "Mascote Freddy", accent: "rgba(168, 85, 247, 0.22)" },
  { code: "F05", short: "Sonic", name: "Colina Verde (Sonic)", img: "/img/fase_05_ingame.png", gimmick: "Molas Supersônicas", reward: "+0.5 Vel & Mascote Tails", accent: "rgba(37, 99, 235, 0.24)" },
  { code: "F06", short: "Vingadores", name: "Wakanda (Vingadores)", img: "/img/fase_06_ingame.png", gimmick: "Reator Arc Stark", reward: "Teia do Homem-Aranha [E] & +10 ATK", accent: "rgba(6, 182, 212, 0.24)" },
  { code: "F07", short: "Slasher", name: "Acampamento (Slasher)", img: "/img/fase_07_ingame.png", gimmick: "Armadilha de Urso", reward: "+0.3 Vel & Faca Myers", accent: "rgba(220, 38, 38, 0.20)" },
  { code: "F08", short: "Clube", name: "Porão (Clube da Luta)", img: "/img/fase_08_ingame.png", gimmick: "Lixívia Cáustica", reward: "+15 Dano Físico", accent: "rgba(236, 72, 153, 0.20)" },
  { code: "F09", short: "Toy Story", name: "Quarto (Toy Story)", img: "/img/fase_09_ingame.png", gimmick: "Barricada Lego", reward: "+30 HP & Mascote Woody", accent: "rgba(245, 158, 11, 0.24)" },
  { code: "F10", short: "Jurassic", name: "Parque (Jurassic Park)", img: "/img/fase_10_ingame.png", gimmick: "Cerca Elétrica", reward: "+15% Resist. & Mini Dino", accent: "rgba(132, 204, 22, 0.22)" },
  { code: "F11", short: "Street", name: "Torneio (Street Fighter)", img: "/img/fase_11_ingame.png", gimmick: "Shadow McLovin", reward: "Cena Final UNIESP", accent: "rgba(217, 130, 0, 0.25)" },
];

export const EVO_VIEWS = [
  { label: "1ª Versão (feia)", img: "/img/v1_proto.png", alt: "Primeira versão do Fake ID no commit af891f3" },
  { label: "Hoje (Fase 01)", img: "/img/fase_01_ingame.png", alt: "Versão atual da Fase 01 com sombras 2.5D e Codec" },
];

export const GAMEPLAY_VIEWS = [
  {
    label: "Deflexão [Q]",
    img: "/img/smoke_deflect_reflect.png",
    alt: "Supremo refletindo projéteis",
    badges: ["[Q] Autoridade", "Reflete em área", "Salva Mascotes", "Invulnerável"],
  },
  {
    label: "Combate F06",
    img: "/img/cap_fase_06_combate.png",
    alt: "Combate Fase 06 com Rádio Tático ativo",
    badges: ["[Tab] Arsenal", "[E] Teia do Homem-Aranha", "Rádio Tático", "Fase 06"],
  },
];

export const AI_MODELS = [
  {
    title: "Gemini 4 Carbon & Argon",
    sub: "Antigravity · Código, fases, UI e testes",
    icon: "/img/gemini_icon.png",
    alt: "Gemini",
    index: "01",
  },
  {
    title: "Gemini 4 Neon & Hydrogen",
    sub: "Antigravity · Código, fases, áudio e testes",
    icon: "/img/gemini_icon.png",
    alt: "Gemini",
    index: "02",
  },
  {
    title: "Claude Opus 5.5",
    sub: "Antigravity · Código, arquitetura e revisão",
    icon: "/img/claude_icon.png",
    alt: "Claude",
    index: "03",
  },
];
