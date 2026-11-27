import React, { useEffect, useRef } from "react";
import { cn } from "@/lib/utils";

interface SphereScannerProps {
  active: boolean;
  size?: number;
  className?: string;
}

const easeInOutCubic = (t: number) =>
  t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

/**
 * 3D Fibonacci Sphere Scan ported from 21st.dev (@filipz) Set of Animations 4.
 * Runs rAF strictly when active === true.
 */
export const SphereScanner: React.FC<SphereScannerProps> = ({
  active,
  size = 72,
  className,
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const W = canvas.width;
    const H = canvas.height;
    const cx = W / 2;
    const cy = H / 2;
    const radius = W * 0.39;
    const numDots = 220;

    const dots = Array.from({ length: numDots }, (_, i) => {
      const theta = Math.acos(1 - 2 * (i / numDots));
      const phi = Math.sqrt(numDots * Math.PI) * theta;
      return {
        x: radius * Math.sin(theta) * Math.cos(phi),
        y: radius * Math.sin(theta) * Math.sin(phi),
        z: radius * Math.cos(theta),
      };
    });

    let rafId = 0;
    let lastTs = 0;
    let time = 0.6;

    const drawFrame = () => {
      ctx.clearRect(0, 0, W, H);
      const rotX = Math.sin(time * 0.3) * 0.5;
      const rotY = time * 0.5;
      const easedTime = easeInOutCubic((Math.sin(time * 2.5) + 1) / 2);
      const scanLine = (easedTime * 2 - 1) * radius;
      const scanWidth = 24;

      for (let i = 0; i < dots.length; i++) {
        let { x, y, z } = dots[i];
        const nX = x * Math.cos(rotY) - z * Math.sin(rotY);
        let nZ = x * Math.sin(rotY) + z * Math.cos(rotY);
        x = nX;
        z = nZ;
        const nY = y * Math.cos(rotX) - z * Math.sin(rotX);
        nZ = y * Math.sin(rotX) + z * Math.cos(rotX);
        y = nY;
        z = nZ;

        const scale = (z + radius * 1.5) / (radius * 2.5);
        const pX = cx + x;
        const pY = cy + y;
        const distToScan = Math.abs(y - scanLine);
        const scanInfluence =
          distToScan < scanWidth
            ? Math.cos((distToScan / scanWidth) * (Math.PI / 2))
            : 0;
        const dotSize = Math.max(0.6, scale * 2.0 + scanInfluence * 2.2);
        const opacity = Math.max(0.14, Math.min(1, scale * 0.65 + scanInfluence * 0.35));

        ctx.beginPath();
        ctx.arc(pX, pY, dotSize, 0, Math.PI * 2);
        ctx.fillStyle =
          scanInfluence > 0.35
            ? `rgba(217, 130, 0, ${opacity.toFixed(3)})`
            : `rgba(11, 99, 206, ${opacity.toFixed(3)})`;
        ctx.fill();
      }
    };

    drawFrame();
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!active || reduced) return;

    const loop = (ts: number) => {
      if (!lastTs) lastTs = ts;
      const dt = Math.min(50, ts - lastTs);
      lastTs = ts;
      time += dt * 0.0005 * 0.65;
      drawFrame();
      rafId = requestAnimationFrame(loop);
    };

    rafId = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(rafId);
  }, [active]);

  return (
    <canvas
      ref={canvasRef}
      width={180}
      height={180}
      aria-hidden="true"
      style={{ width: size, height: size }}
      className={cn(
        "shrink-0 rounded-full border border-black/15 bg-white shadow-md",
        className
      )}
    />
  );
};
