import React from "react";
import { cn } from "@/lib/utils";

interface MonitorFrameProps {
  src: string;
  alt: string;
  className?: string;
  showDesk?: boolean;
}

/**
 * Monitor with game-themed stand (graphite + cyan) and Apple Magic Keyboard & Mouse.
 */
export const MonitorFrame: React.FC<MonitorFrameProps> = ({
  src,
  alt,
  className,
  showDesk = true,
}) => {
  return (
    <div className={cn("relative flex flex-col items-center", className)}>
      {/* Screen bezel */}
      <div className="relative w-full overflow-hidden rounded-[20px] border-[8px] border-[#14161e] bg-[#0b0d14] shadow-[0_28px_60px_-18px_rgba(17,17,22,0.42)] ring-1 ring-white/20">
        <div className="aspect-video w-full overflow-hidden bg-[#0b0d14]">
          <img src={src} alt={alt} className="h-full w-full object-cover" />
        </div>
        <div className="mx-auto my-1 h-1 w-8 rounded-full bg-white/20" />
      </div>

      {showDesk && (
        <div className="flex flex-col items-center">
          {/* Neck */}
          <div className="h-5 w-14 bg-gradient-to-b from-[#171c2b] to-[#242b40] shadow-inner" />
          {/* Base in game colors (graphite + cyan accent) */}
          <div className="relative h-2.5 w-44 rounded-sm bg-[#171c2b] shadow-[0_8px_16px_rgba(17,17,22,0.28)]">
            <div className="absolute inset-x-1 bottom-0 h-0.5 rounded-full bg-[#0b63ce]" />
          </div>

          {/* Apple Magic Keyboard + Magic Mouse */}
          <div className="mt-2.5 flex items-center gap-4" aria-hidden="true">
            <div
              className="flex flex-col gap-0.5 rounded-md border border-black/10 bg-[#e3e7ef] px-2.5 py-1.5 shadow-[0_6px_14px_rgba(17,17,22,0.14)]"
              style={{ transform: "perspective(500px) rotateX(22deg)" }}
            >
              {[0, 1, 2].map((row) => (
                <div key={row} className="h-1 w-40 rounded-[2px] bg-white shadow-xs" />
              ))}
            </div>
            <div
              className="h-6 w-4 rounded-full border border-black/10 bg-white shadow-[0_6px_14px_rgba(17,17,22,0.16)]"
              style={{ transform: "perspective(500px) rotateX(18deg)" }}
            />
          </div>
        </div>
      )}
    </div>
  );
};
