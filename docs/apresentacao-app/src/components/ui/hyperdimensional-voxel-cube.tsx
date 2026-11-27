import React from "react";
import { cn } from "@/lib/utils";

interface HyperdimensionalVoxelCubeProps {
  gridSize?: number;
  className?: string;
}

/**
 * Isometric 3D Voxel Lattice inspired by 21st.dev (@daiwiikharihar).
 */
export const HyperdimensionalVoxelCube: React.FC<HyperdimensionalVoxelCubeProps> = ({
  gridSize = 4,
  className,
}) => {
  const center = (gridSize - 1) / 2;

  return (
    <div
      aria-hidden="true"
      className={cn("pointer-events-none flex items-center justify-center", className)}
      style={{ perspective: "1000px" }}
    >
      <div
        className="grid gap-3"
        style={{
          width: "220px",
          height: "220px",
          gridTemplateColumns: `repeat(${gridSize}, minmax(0, 1fr))`,
          transformStyle: "preserve-3d",
          transform: "rotateX(55deg) rotateZ(-45deg)",
        }}
      >
        {Array.from({ length: gridSize * gridSize }).map((_, i) => {
          const row = Math.floor(i / gridSize);
          const col = i % gridSize;
          const distance = Math.hypot(row - center, col - center);
          const delay = (distance * 0.12).toFixed(2);

          return (
            <div
              key={i}
              className="voxel-cell-anim rounded-lg border border-[#0b63ce]/40 bg-gradient-to-br from-[#0b63ce]/20 to-[#d98200]/15 shadow-sm"
              style={{
                animation: "voxel-elevate 2.3s cubic-bezier(0.4, 0, 0.2, 1) infinite",
                animationDelay: `${delay}s`,
                willChange: "transform, opacity",
              }}
            />
          );
        })}
      </div>
    </div>
  );
};
