import React, { useEffect, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";

export interface DimensionItem {
  code: string;
  short: string;
  name: string;
  img: string;
  gimmick: string;
  reward: string;
  accent: string;
}

interface CoverFlowCarouselProps {
  items: DimensionItem[];
  active: boolean;
  paused: boolean;
  onActiveChange?: (item: DimensionItem, index: number) => void;
}

export const CoverFlowCarousel: React.FC<CoverFlowCarouselProps> = ({
  items,
  active,
  paused,
  onActiveChange,
}) => {
  const [index, setIndex] = useState(0);
  const [hovered, setHovered] = useState(false);

  useEffect(() => {
    onActiveChange?.(items[index], index);
  }, [index, items, onActiveChange]);

  useEffect(() => {
    if (!active || paused || hovered) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const id = window.setInterval(() => {
      setIndex((prev) => (prev + 1) % items.length);
    }, 2800);
    return () => window.clearInterval(id);
  }, [active, paused, hovered, items.length]);

  const current = items[index];

  return (
    <div
      className="relative flex w-full flex-1 flex-col items-center justify-between gap-4"
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
    >
      <div
        className="relative flex w-full flex-1 items-center justify-center overflow-visible"
        style={{ perspective: "1600px", minHeight: "270px" }}
      >
        {items.map((item, i) => {
          const d = i - index;
          const abs = Math.abs(d);
          const isCenter = abs === 0;
          const x = d * 270;
          const z = isCenter ? 100 : -abs * 140;
          const rotY = isCenter ? 0 : d < 0 ? 26 : -26;
          const scale = isCenter ? 1 : Math.max(0.74, 0.9 - abs * 0.08);
          const visible = abs <= 2;

          return (
            <button
              key={item.code}
              type="button"
              onClick={() => setIndex(i)}
              aria-label={`${item.code} ${item.name}`}
              aria-hidden={!visible}
              className={cn(
                "absolute overflow-hidden rounded-2xl bg-[#111116] transition-all duration-500 ease-out cursor-pointer",
                isCenter
                  ? "ring-2 ring-[#0b63ce] shadow-[0_30px_60px_-16px_rgba(17,17,22,0.38)]"
                  : "ring-1 ring-black/15 shadow-lg"
              )}
              style={{
                width: "min(520px, 43vw)",
                aspectRatio: "16 / 9",
                transform: `translate3d(${x}px, 0, ${z}px) rotateY(${rotY}deg) scale(${scale})`,
                opacity: visible ? Math.max(0.55, 1 - abs * 0.22) : 0,
                visibility: visible ? "visible" : "hidden",
                zIndex: 20 - abs,
                filter: isCenter ? "none" : `brightness(${Math.max(0.75, 1 - abs * 0.12)})`,
              }}
            >
              <img
                src={item.img}
                alt={item.name}
                className="h-full w-full object-cover"
              />
            </button>
          );
        })}

        <button
          type="button"
          onClick={() => setIndex((prev) => (prev - 1 + items.length) % items.length)}
          aria-label="Dimensão anterior"
          className="absolute left-2 z-30 flex h-11 w-11 items-center justify-center rounded-full bg-white/95 text-[#111116] shadow-md ring-1 ring-black/10 transition hover:scale-105 cursor-pointer"
        >
          <ChevronLeft className="h-5 w-5" />
        </button>
        <button
          type="button"
          onClick={() => setIndex((prev) => (prev + 1) % items.length)}
          aria-label="Próxima dimensão"
          className="absolute right-2 z-30 flex h-11 w-11 items-center justify-center rounded-full bg-white/95 text-[#111116] shadow-md ring-1 ring-black/10 transition hover:scale-105 cursor-pointer"
        >
          <ChevronRight className="h-5 w-5" />
        </button>
      </div>

      {/* High-contrast HUD caption bar for 10-15m projector */}
      <div className="flex flex-wrap items-center justify-center gap-3">
        <span className="rounded-full bg-[#fef3c7] px-4 py-1.5 text-sm font-bold text-[#8f5300] ring-1 ring-[#d98200]/30">
          {current.code} · {current.name}
        </span>
        <span
          key={current.code}
          className="rounded-xl bg-[#111116] px-5 py-2 text-base font-bold text-white shadow-lg"
        >
          {current.gimmick} · {current.reward}
        </span>
      </div>

      {/* Rail */}
      <div className="inline-flex items-center gap-1 rounded-full bg-white/95 p-1.5 shadow-sm ring-1 ring-black/10">
        {items.map((item, i) => {
          const isCur = i === index;
          return (
            <button
              key={item.code}
              type="button"
              onClick={() => setIndex(i)}
              className={cn(
                "rounded-full px-3 py-1 text-sm font-bold transition cursor-pointer",
                isCur
                  ? "bg-[#111116] text-white"
                  : "text-[#454554] hover:text-[#111116]"
              )}
            >
              {isCur ? `${item.code.slice(1)} · ${item.short}` : item.code.slice(1)}
            </button>
          );
        })}
      </div>
    </div>
  );
};
