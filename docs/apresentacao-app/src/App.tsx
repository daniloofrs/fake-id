import { useCallback, useEffect, useState } from "react";
import { ArrowLeft, ArrowRight, FileText, Maximize2, Pause, Play } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  AI_MODELS,
  DIMENSIONS,
  EVO_VIEWS,
  GAMEPLAY_VIEWS,
  SLIDES_META,
} from "@/data/slides";
import { CoverFlowCarousel } from "@/components/ui/coverflow-carousel";
import { HyperdimensionalVoxelCube } from "@/components/ui/hyperdimensional-voxel-cube";
import { LiquidGlassLogoReveal } from "@/components/ui/liquid-glass-logo-reveal";
import { LoadingScreenGlass } from "@/components/ui/loading-screen-glass";
import { MonitorFrame } from "@/components/ui/monitor-frame";
import { SphereScanner } from "@/components/ui/set-of-animations-4";

function getInitialSlide(): number {
  const param = parseInt(new URLSearchParams(window.location.search).get("slide") || "1", 10);
  if (!Number.isFinite(param)) return 0;
  return Math.max(0, Math.min(SLIDES_META.length - 1, param - 1));
}

export default function App() {
  const [idx, setIdx] = useState<number>(getInitialSlide);
  const [notesOpen, setNotesOpen] = useState(false);
  const [autoPaused, setAutoPaused] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [timerPaused, setTimerPaused] = useState(false);
  const [evoIdx, setEvoIdx] = useState(0);
  const [viewIdx, setViewIdx] = useState(0);
  const [aiHighlight, setAiHighlight] = useState(1);
  const [glowAccent, setGlowAccent] = useState<string>("rgba(11, 99, 206, 0.16)");
  const [introVisible, setIntroVisible] = useState<boolean>(
    () => !new URLSearchParams(window.location.search).has("slide")
  );

  const total = SLIDES_META.length;
  const currentMeta = SLIDES_META[idx];

  const go = useCallback(
    (delta: number) => {
      setIdx((prev) => Math.max(0, Math.min(total - 1, prev + delta)));
    },
    [total]
  );

  // Sync URL ?slide=N
  useEffect(() => {
    try {
      const u = new URL(window.location.href);
      u.searchParams.set("slide", String(idx + 1));
      window.history.replaceState(null, "", u);
    } catch {
      // ignore
    }
    if (idx !== 2) {
      setGlowAccent("rgba(11, 99, 206, 0.15)");
    }
  }, [idx]);

  // Timer
  useEffect(() => {
    if (timerPaused) return;
    const id = window.setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => window.clearInterval(id);
  }, [timerPaused]);

  // Slide 4 auto-switch (7.5s)
  useEffect(() => {
    if (idx !== 3 || autoPaused) return;
    const id = window.setInterval(() => {
      setEvoIdx((prev) => (prev + 1) % EVO_VIEWS.length);
    }, 7500);
    return () => window.clearInterval(id);
  }, [idx, autoPaused]);

  // Slide 5 AI card highlight (3s)
  useEffect(() => {
    if (idx !== 4 || autoPaused) return;
    const id = window.setInterval(() => {
      setAiHighlight((prev) => (prev + 1) % AI_MODELS.length);
    }, 3000);
    return () => window.clearInterval(id);
  }, [idx, autoPaused]);

  // Slide 8 gameplay auto-switch (3.2s)
  useEffect(() => {
    if (idx !== 7 || autoPaused) return;
    const id = window.setInterval(() => {
      setViewIdx((prev) => (prev + 1) % GAMEPLAY_VIEWS.length);
    }, 3200);
    return () => window.clearInterval(id);
  }, [idx, autoPaused]);

  const toggleFullscreen = useCallback(() => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen?.().catch(() => {});
    } else {
      document.exitFullscreen?.().catch(() => {});
    }
  }, []);

  // Keyboard shortcuts
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const tag = (document.activeElement as HTMLElement | null)?.tagName;
      if (e.key === "ArrowRight" || e.key === "PageDown") {
        e.preventDefault();
        go(1);
      } else if (e.key === "ArrowLeft" || e.key === "PageUp") {
        e.preventDefault();
        go(-1);
      } else if (e.key === "Home") {
        e.preventDefault();
        setIdx(0);
      } else if (e.key === "End") {
        e.preventDefault();
        setIdx(total - 1);
      } else if (e.key === " " && tag !== "BUTTON" && tag !== "A") {
        e.preventDefault();
        go(1);
      } else if (e.key === "n" || e.key === "N") {
        setNotesOpen((o) => !o);
      } else if (e.key === "p" || e.key === "P") {
        setAutoPaused((p) => !p);
      } else if (e.key === "f" || e.key === "F") {
        toggleFullscreen();
      } else if (e.key === "Escape" && notesOpen) {
        setNotesOpen(false);
      } else if (/^[1-9]$/.test(e.key)) {
        setIdx(Number(e.key) - 1);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [go, total, toggleFullscreen, notesOpen]);

  const timerStr = `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(
    seconds % 60
  ).padStart(2, "0")}`;

  return (
    <div className="relative h-screen w-screen overflow-hidden bg-[#f5f5f7] text-[#111116] select-none">
      <LoadingScreenGlass visible={introVisible} onDone={() => setIntroVisible(false)} />

      {/* Ambient studio glow */}
      <div
        aria-hidden="true"
        className="pointer-events-none fixed inset-0 transition-all duration-700"
        style={{
          background: `radial-gradient(640px circle at 50% 45%, ${glowAccent}, transparent 70%)`,
        }}
      />

      {/* Top Bar */}
      <header className="fixed inset-x-9 top-5 z-30 flex items-center justify-between">
        <button
          type="button"
          onClick={() => setIntroVisible(true)}
          title="Clique para repetir abertura Liquid Glass"
          className="inline-flex cursor-pointer items-center rounded-full bg-[#111116] px-3.5 py-1.5 shadow-md transition hover:scale-105"
        >
          <img
            src="/img/fake_id_logo_lockup.png"
            alt="Logotipo Fake ID"
            className="h-6 w-auto object-contain"
            style={{ imageRendering: "pixelated" }}
          />
        </button>

        <div className="flex items-center gap-3">
          <span className="rounded-full bg-[#e8f1fd] px-4 py-1 text-sm font-bold text-[#0b63ce] ring-1 ring-[#0b63ce]/25">
            {currentMeta.tag}
          </span>
          <span className="font-pixel text-sm font-bold text-[#111116]">
            {String(idx + 1).padStart(2, "0")} / 0{total}
          </span>
        </div>
      </header>

      {/* Main Stage */}
      <main className="relative z-10 mx-auto flex h-full max-w-[1340px] flex-col justify-center px-10 pt-24 pb-20">
        {/* SLIDE 1: CAPA (GABRIEL) */}
        {idx === 0 && (
          <section key="s1" className="animate-slide-enter grid grid-cols-1 items-center gap-12 lg:grid-cols-12">
            <div className="space-y-5 lg:col-span-6">
              <div className="flex items-center gap-4">
                <LiquidGlassLogoReveal size={86} />
                <span className="rounded-full bg-white px-4 py-1.5 text-sm font-bold text-[#0b63ce] shadow-sm ring-1 ring-black/10">
                  Python + Pygame-CE · Zero Engine
                </span>
              </div>
              <h1 className="text-5xl font-extrabold tracking-tight text-[#111116] lg:text-7xl lg:leading-[1.02]">
                Fake ID
                <br />
                <span className="text-[#0b63ce]">Onze Dimensões.</span>
              </h1>
              <p className="text-xl font-medium text-[#2e2e3a] lg:text-2xl">
                Projeto Extensionista UNIESP · Prof. Ravel
              </p>
              <div className="flex flex-wrap items-center gap-3 text-base font-semibold text-[#454554]">
                <span>Gabriel · João Marcelo · Danilo Marques</span>
                <span aria-hidden="true">/</span>
                <span>UNIESP · CC 2026</span>
              </div>
            </div>

            <div className="flex justify-center lg:col-span-6">
              <div className="relative w-full max-w-[330px] rounded-[24px] bg-gradient-to-br from-[#171d36] via-[#101424] to-[#1a1f38] p-5 text-white shadow-[0_32px_68px_-16px_rgba(17,17,22,0.48)] ring-2 ring-[#d98200]/50">
                <div className="-mx-5 -mt-5 mb-4 flex items-center justify-between rounded-t-[22px] bg-gradient-to-r from-[#0b63ce] to-[#2b82f6] px-5 py-2.5">
                  <strong className="font-pixel text-sm tracking-wider">HAWAII</strong>
                  <span className="text-xs font-bold tracking-widest opacity-90">DRIVER LICENSE</span>
                </div>
                <div className="flex items-center gap-4">
                  <div className="h-24 w-24 shrink-0 overflow-hidden rounded-xl border border-white/25 bg-[#0b0e18] p-1">
                    <img
                      src="/img/mclovin_portrait.png"
                      alt="McLovin 8-bit"
                      className="h-full w-full object-contain"
                      style={{ imageRendering: "pixelated" }}
                    />
                  </div>
                  <div className="space-y-1">
                    <div className="h-4 w-7 rounded bg-gradient-to-br from-amber-300 to-amber-500" />
                    <div className="text-xs text-white/75">4a LIC: 01-47-87441</div>
                    <div className="font-pixel text-base text-amber-300">MCLOVIN</div>
                    <div className="text-xs text-white/80">HONOLULU, HI</div>
                  </div>
                </div>
                <div className="mt-4 grid grid-cols-2 gap-2 text-xs text-white/80">
                  <div>DOB: 06/03/1981</div>
                  <div>EXP: 06/03/2008</div>
                  <div>SEX: M</div>
                  <div>HGT: 5-10</div>
                </div>
                <div className="mt-3 rounded-lg border border-rose-400/35 bg-rose-500/15 py-1.5 text-center text-xs font-bold tracking-wider text-rose-200">
                  ♥ ORGAN DONOR: YES
                </div>
                <div className="mt-3 text-center text-[11px] text-white/65">
                  "It was either that or Muhammad"
                </div>
              </div>
            </div>
          </section>
        )}

        {/* SLIDE 2: A JORNADA NA BIBLIOTECA (GABRIEL) */}
        {idx === 1 && (
          <section key="s2" className="animate-slide-enter flex flex-col gap-8">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-4xl font-extrabold tracking-tight lg:text-5xl">
                Da biblioteca para 11 dimensões.
              </h2>
              <div className="flex items-center gap-3 text-sm font-bold">
                <span className="rounded-full bg-[#fef3c7] px-4 py-1 text-[#8f5300]">
                  Jornada na Biblioteca
                </span>
                <span className="text-[#454554]">Prof. Ravel · Projeto Extensionista</span>
              </div>
            </div>

            <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12">
              <div className="lg:col-span-7">
                <MonitorFrame
                  src="/img/cap_fase_11_boss.png"
                  alt="Chefe final Shadow McLovin na Dimensão 11"
                />
              </div>
              <div className="space-y-6 lg:col-span-5">
                {[
                  {
                    t: "Python + 2D pelo prazo",
                    d: "Linguagem que dominamos; 3D daria muito trabalho no tempo.",
                  },
                  {
                    t: "Ação top-down em fases",
                    d: "Ideia do João; faltava algo além de um jogo comum.",
                  },
                  {
                    t: "Filmes, jogos e McLovin",
                    d: "Fases com referências de cultura pop e McLovin no centro.",
                  },
                ].map((item) => (
                  <div key={item.t} className="border-t border-black/10 pt-4">
                    <h3 className="text-xl font-bold text-[#111116]">{item.t}</h3>
                    <p className="mt-1 text-base text-[#2e2e3a]">{item.d}</p>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        {/* SLIDE 3: 11 DIMENSÕES IN-GAME (GABRIEL) */}
        {idx === 2 && (
          <section key="s3" className="animate-slide-enter flex h-full flex-col gap-5 py-2">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-4xl font-extrabold tracking-tight lg:text-5xl">
                Referências de filmes e jogos em 11 fases.
              </h2>
              <div className="flex items-center gap-3 text-sm font-bold">
                <span className="rounded-full bg-[#e8f1fd] px-4 py-1 text-[#0b63ce]">
                  11 Fases Fixas
                </span>
                <span className="text-[#454554]">Capturas reais in-game</span>
              </div>
            </div>

            <CoverFlowCarousel
              items={DIMENSIONS}
              active={idx === 2}
              paused={autoPaused}
              onActiveChange={(item) => setGlowAccent(item.accent)}
            />
          </section>
        )}

        {/* SLIDE 4: ANTES VS HOJE (DANILO) */}
        {idx === 3 && (
          <section key="s4" className="animate-slide-enter flex flex-col gap-8">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-4xl font-extrabold tracking-tight lg:text-5xl">
                Da 1ª versão feia até o jogo de hoje.
              </h2>
              <div className="flex items-center gap-2">
                {EVO_VIEWS.map((v, i) => (
                  <button
                    key={v.label}
                    type="button"
                    onClick={() => {
                      setEvoIdx(i);
                      setAutoPaused(true);
                    }}
                    className={cn(
                      "cursor-pointer rounded-full px-4 py-1.5 text-sm font-bold transition",
                      evoIdx === i
                        ? "bg-[#111116] text-white shadow-md"
                        : "bg-white text-[#111116] ring-1 ring-black/15"
                    )}
                  >
                    {v.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12">
              <div className="lg:col-span-7">
                <MonitorFrame src={EVO_VIEWS[evoIdx].img} alt={EVO_VIEWS[evoIdx].alt} />
              </div>
              <div className="space-y-8 lg:col-span-5">
                <div className="border-t-2 border-black/15 pt-5">
                  <h3 className="text-2xl font-bold text-[#111116]">
                    1ª versão na mão (commit af891f3)
                  </h3>
                  <p className="mt-2 text-lg text-[#2e2e3a]">
                    Retângulos cinzas, HUD bruto e zero iluminação.
                  </p>
                </div>
                <div className="border-t-2 border-black/15 pt-5">
                  <h3 className="text-2xl font-bold text-[#111116]">
                    Salto visual e de combate
                  </h3>
                  <p className="mt-2 text-lg text-[#2e2e3a]">
                    Sombras 2.5D, esporos, rádio Codec e efeitos em 60 FPS.
                  </p>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* SLIDE 5: IAS NO ANTIGRAVITY (DANILO) */}
        {idx === 4 && (
          <section key="s5" className="animate-slide-enter flex flex-col gap-8">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-4xl font-extrabold tracking-tight lg:text-5xl">
                Só Antigravity: os modelos que usamos.
              </h2>
              <div className="flex items-center gap-3 text-sm font-bold">
                <span className="rounded-full bg-[#fef3c7] px-4 py-1 text-[#8f5300]">
                  Fluxo Multi-Modelo
                </span>
                <span className="text-[#454554]">Direção humana + testes reais</span>
              </div>
            </div>

            <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12">
              <div className="relative flex flex-col items-center justify-center lg:col-span-6">
                <HyperdimensionalVoxelCube className="absolute opacity-45" />
                <div className="relative z-10 flex w-full max-w-[490px] flex-col gap-4">
                  {AI_MODELS.map((m, i) => (
                    <button
                      key={m.title}
                      type="button"
                      onClick={() => {
                        setAiHighlight(i);
                        setAutoPaused(true);
                      }}
                      className={cn(
                        "cursor-pointer rounded-2xl bg-white/95 p-4 text-left transition-all",
                        aiHighlight === i
                          ? "scale-[1.02] ring-2 ring-[#0b63ce] shadow-[0_20px_36px_-12px_rgba(11,99,206,0.25)]"
                          : "ring-1 ring-black/10 shadow-md"
                      )}
                    >
                      <div className="flex items-center justify-between gap-3">
                        <span className="inline-flex items-center gap-3">
                          <img
                            src={m.icon}
                            alt={m.alt}
                            className="h-7 w-7 rounded-md object-contain"
                          />
                          <strong className="text-lg font-bold text-[#111116]">{m.title}</strong>
                        </span>
                        <span
                          className={cn(
                            "font-pixel text-sm",
                            aiHighlight === i ? "text-[#0b63ce]" : "text-[#454554]"
                          )}
                        >
                          {m.index}
                        </span>
                      </div>
                      <p className="mt-1 pl-10 text-sm font-medium text-[#2e2e3a]">{m.sub}</p>
                    </button>
                  ))}
                </div>
              </div>

              <div className="space-y-6 lg:col-span-6">
                {[
                  {
                    t: "100% feito no Antigravity",
                    d: "Modelos alternados conforme o ritmo e a complexidade.",
                  },
                  {
                    t: "Regras fixas em AGENTS.md",
                    d: "Nenhum modelo altera a arquitetura sem passar pelos testes.",
                  },
                  {
                    t: "Revisão humana contínua",
                    d: "A equipe define o que entra, valida no jogo e aprova o código.",
                  },
                ].map((item) => (
                  <div key={item.t} className="border-t border-black/10 pt-4">
                    <h3 className="text-xl font-bold text-[#111116]">{item.t}</h3>
                    <p className="mt-1 text-base text-[#2e2e3a]">{item.d}</p>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        {/* SLIDE 6: CÓDIGO & ARQUITETURA (DANILO) */}
        {idx === 5 && (
          <section key="s6" className="animate-slide-enter flex flex-col gap-8">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-4xl font-extrabold tracking-tight lg:text-5xl">
                Código limpo em 3 camadas.
              </h2>
              <div className="flex items-center gap-3 text-sm font-bold">
                <span className="rounded-full bg-[#e8f1fd] px-4 py-1 text-[#0b63ce]">
                  Python + Pygame-CE Puro
                </span>
                <span className="text-[#454554]">levels/level_03.py ao vivo</span>
              </div>
            </div>

            <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12">
              <div className="lg:col-span-7">
                <MonitorFrame
                  src="/img/cap_codigo_level.png"
                  alt="Código real de levels/level_03.py"
                />
              </div>
              <div className="space-y-6 lg:col-span-5">
                {[
                  {
                    t: "levels/ guarda só dados",
                    d: "Editar uma arena não toca no motor principal.",
                  },
                  {
                    t: "Motor de 19 estados (main.py)",
                    d: "Loop a 60 FPS com IA dedicada por chefe e fase.",
                  },
                  {
                    t: "Áudio em RAM + Save JSON",
                    d: "14 BGM + 38 SFX sem MP3 no gameplay e progresso local.",
                  },
                ].map((item) => (
                  <div key={item.t} className="border-t border-black/10 pt-4">
                    <h3 className="text-xl font-bold text-[#111116]">{item.t}</h3>
                    <p className="mt-1 text-base text-[#2e2e3a]">{item.d}</p>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        {/* SLIDE 7: 204 COMMITS & 414 TESTES (DANILO) */}
        {idx === 6 && (
          <section key="s7" className="animate-slide-enter flex flex-col gap-8">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-4xl font-extrabold tracking-tight lg:text-5xl">
                204 commits. 414 testes verdes.
              </h2>
              <div className="flex items-center gap-3 text-sm font-bold">
                <SphereScanner active={idx === 6} size={66} />
                <span className="rounded-full bg-[#fef3c7] px-4 py-1 text-[#8f5300]">
                  GitHub Actions CI
                </span>
                <span className="text-[#454554]">FakeID.exe (build.py)</span>
              </div>
            </div>

            <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12">
              <div className="lg:col-span-7">
                <MonitorFrame
                  src="/img/cap_commits_github.png"
                  alt="Histórico real do repositório GitHub"
                />
              </div>
              <div className="grid grid-cols-2 gap-8 lg:col-span-5">
                {[
                  { val: "204", label: "Commits no Repositório Git", color: "text-[#8f5300]" },
                  { val: "414", label: "Testes Automatizados (CI)", color: "text-[#0b63ce]" },
                  { val: "60 FPS", label: "640×360 → 1080p Pixel-Perfect", color: "text-[#8f5300]" },
                  { val: "1 Clique", label: "FakeID.exe via build.py", color: "text-[#0b63ce]" },
                ].map((m) => (
                  <div key={m.label} className="border-t-2 border-black/15 pt-4">
                    <div className={cn("font-pixel text-3xl lg:text-4xl", m.color)}>{m.val}</div>
                    <div className="mt-2 text-base font-semibold text-[#2e2e3a]">{m.label}</div>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        {/* SLIDE 8: O JOGO NO TELÃO (JOÃO) */}
        {idx === 7 && (
          <section key="s8" className="animate-slide-enter flex flex-col gap-8">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-4xl font-extrabold tracking-tight lg:text-5xl">
                Reflita balas com [Q]. Lute em grupo.
              </h2>
              <div className="flex items-center gap-2">
                {GAMEPLAY_VIEWS.map((v, i) => (
                  <button
                    key={v.label}
                    type="button"
                    onClick={() => {
                      setViewIdx(i);
                      setAutoPaused(true);
                    }}
                    className={cn(
                      "cursor-pointer rounded-full px-4 py-1.5 text-sm font-bold transition",
                      viewIdx === i
                        ? "bg-[#111116] text-white shadow-md"
                        : "bg-white text-[#111116] ring-1 ring-black/15"
                    )}
                  >
                    {v.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12">
              <div className="lg:col-span-7">
                <MonitorFrame
                  src={GAMEPLAY_VIEWS[viewIdx].img}
                  alt={GAMEPLAY_VIEWS[viewIdx].alt}
                />
              </div>
              <div className="space-y-5 lg:col-span-5">
                <div className="flex flex-wrap items-center gap-2 rounded-2xl bg-white p-3 shadow-sm ring-1 ring-black/10">
                  {GAMEPLAY_VIEWS[viewIdx].badges.map((b, i) => (
                    <span
                      key={b}
                      className={cn(
                        "rounded-full px-3 py-1 text-sm font-bold",
                        i === 0 ? "bg-[#e8f1fd] text-[#0b63ce]" : "text-[#2e2e3a]"
                      )}
                    >
                      {b}
                    </span>
                  ))}
                </div>

                <div className="grid grid-cols-2 overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-black/10">
                  {[
                    { name: "Freddy", role: "FASE 4 · LASER", img: "/img/pet_freddy.png", tone: "text-[#8f5300]" },
                    { name: "Tails", role: "FASE 5 · CINÉTICO", img: "/img/pet_tails.png", tone: "text-[#0b63ce]" },
                    { name: "Woody", role: "FASE 9 · CURA", img: "/img/pet_woody.png", tone: "text-[#8f5300]" },
                    { name: "Mini Dino", role: "FASE 10 · MORDIDA", img: "/img/pet_dino.png", tone: "text-[#0b63ce]" },
                  ].map((pet) => (
                    <div
                      key={pet.name}
                      className="flex flex-col items-center gap-1.5 border border-black/5 p-4 text-center"
                    >
                      <img
                        src={pet.img}
                        alt={pet.name}
                        className="h-16 w-16 rounded-full bg-[#ececf2] p-1.5 object-contain"
                        style={{ imageRendering: "pixelated" }}
                      />
                      <strong className="text-lg font-bold text-[#111116]">{pet.name}</strong>
                      <span className={cn("font-pixel text-xs", pet.tone)}>{pet.role}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </section>
        )}

        {/* SLIDE 9: DEMO AO VIVO & QR CODE (JOÃO / TODOS) */}
        {idx === 8 && (
          <section key="s9" className="animate-slide-enter flex flex-col gap-8">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-4xl font-extrabold tracking-tight lg:text-5xl">
                Baixe FakeID.exe. Tire Rank S.
              </h2>
              <div className="flex items-center gap-3 text-sm font-bold">
                <span className="rounded-full bg-[#fef3c7] px-4 py-1 text-[#8f5300]">
                  Demo ao Vivo no Telão
                </span>
                <span className="text-[#454554]">Teaser: Sala da UNIESP</span>
              </div>
            </div>

            <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12">
              <div className="lg:col-span-7">
                <MonitorFrame
                  src="/img/smoke_cena_final_01_danilo_60fps.png"
                  alt="Cena Final UNIESP a 60 FPS"
                />
              </div>
              <div className="flex flex-col items-center lg:col-span-5">
                <div className="flex w-full max-w-[410px] flex-col items-center gap-3 rounded-3xl border-[3px] border-[#111116] bg-white p-6 text-center shadow-[0_24px_48px_-12px_rgba(17,17,22,0.22)]">
                  <img
                    src="/img/qrcode_repo.png"
                    alt="QR Code para Releases no GitHub"
                    className="h-[260px] w-[260px] rounded-xl bg-white p-1"
                    style={{ imageRendering: "pixelated" }}
                  />
                  <strong className="text-xl font-bold text-[#111116]">
                    Escaneie para baixar e jogar
                  </strong>
                  <p className="text-sm font-medium text-[#2e2e3a]">
                    Acesso direto às Releases no GitHub.
                  </p>
                  <a
                    href="https://github.com/daniloofrs/Fake-id/releases"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-2 rounded-full bg-[#f5f5f7] px-4 py-1.5 text-sm font-bold text-[#111116] ring-1 ring-black/15 hover:text-[#0b63ce]"
                  >
                    <img
                      src="/img/fake_id_symbol.png"
                      alt="F-ID"
                      className="h-4 w-4"
                      style={{ imageRendering: "pixelated" }}
                    />
                    <span>github.com/daniloofrs/Fake-id/releases</span>
                  </a>
                </div>
              </div>
            </div>
          </section>
        )}
      </main>

      {/* Speaker Notes Drawer */}
      {notesOpen && (
        <aside className="fixed right-9 top-16 z-40 w-[min(440px,90vw)] rounded-2xl bg-white/95 p-5 shadow-2xl ring-1 ring-black/10 backdrop-blur-xl">
          <strong className="text-xs font-bold uppercase tracking-wider text-[#8f5300]">
            Notas do Orador (N ou Esc para fechar)
          </strong>
          <p className="mt-2 text-sm leading-relaxed text-[#111116]">{currentMeta.note}</p>
        </aside>
      )}

      {/* Bottom Dock */}
      <nav
        aria-label="Navegação da apresentação"
        className="fixed bottom-4 left-1/2 z-30 flex -translate-x-1/2 items-center gap-2 rounded-full bg-white/95 px-3 py-1.5 shadow-[0_16px_36px_-10px_rgba(17,17,22,0.2)] ring-1 ring-black/10 backdrop-blur-xl"
      >
        <button
          type="button"
          onClick={() => go(-1)}
          disabled={idx === 0}
          aria-label="Slide anterior"
          className="inline-flex cursor-pointer items-center rounded-full px-3 py-1.5 text-sm font-semibold text-[#111116] hover:bg-black/5 disabled:cursor-not-allowed disabled:opacity-35"
        >
          <ArrowLeft className="h-4 w-4" />
        </button>
        <button
          type="button"
          onClick={() => go(1)}
          disabled={idx === total - 1}
          className="inline-flex cursor-pointer items-center gap-1.5 rounded-full px-3 py-1.5 text-sm font-semibold text-[#111116] hover:bg-black/5 disabled:cursor-not-allowed disabled:opacity-35"
        >
          <span>Próximo</span>
          <ArrowRight className="h-4 w-4" />
        </button>
        <button
          type="button"
          onClick={() => setNotesOpen((o) => !o)}
          className={cn(
            "inline-flex cursor-pointer items-center gap-1.5 rounded-full px-3 py-1.5 text-sm font-semibold transition",
            notesOpen ? "bg-[#111116] text-white" : "text-[#111116] hover:bg-black/5"
          )}
        >
          <FileText className="h-3.5 w-3.5" />
          <span>Notas [N]</span>
        </button>
        <button
          type="button"
          onClick={() => setAutoPaused((p) => !p)}
          title="Pausar/Retomar rotação automática [P]"
          className={cn(
            "inline-flex cursor-pointer items-center gap-1 rounded-full px-3 py-1.5 text-sm font-semibold transition",
            autoPaused ? "bg-[#fef3c7] text-[#8f5300]" : "text-[#111116] hover:bg-black/5"
          )}
        >
          {autoPaused ? <Play className="h-3.5 w-3.5" /> : <Pause className="h-3.5 w-3.5" />}
          <span>[P]</span>
        </button>
        <button
          type="button"
          onClick={toggleFullscreen}
          className="inline-flex cursor-pointer items-center gap-1.5 rounded-full px-3 py-1.5 text-sm font-semibold text-[#111116] hover:bg-black/5"
        >
          <Maximize2 className="h-3.5 w-3.5" />
          <span>Tela Cheia [F]</span>
        </button>
        <button
          type="button"
          onClick={() => setTimerPaused((p) => !p)}
          onDoubleClick={() => {
            setSeconds(0);
            setTimerPaused(false);
          }}
          title="Clique para pausar · Duplo clique para zerar"
          className="cursor-pointer rounded-full px-2.5 py-1 text-sm font-bold text-[#0b63ce] tabular-nums"
        >
          {timerStr}
        </button>
      </nav>
    </div>
  );
}
