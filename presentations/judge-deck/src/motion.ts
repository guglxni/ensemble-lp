import { Easing, interpolate } from "remotion";
import type { CSSProperties } from "react";
import { FPS } from "./timing";

/**
 * Motion contract, translated from HyperFrames into frame interpolation.
 * Four rules, composed per slide:
 * - waterfall-entry: text arrives on Y with binary opacity and power4.out. No fade.
 * - spring-pop-entrance: cards scale 0 to 1 with power3.out. No overshoot.
 * - stat-bars-and-fills: bars grow with scaleY from the baseline. Stagger stays under 0.5s.
 * - ambient-glow-bloom: a radial glow blooms onto the headline settle, then breathes. Peak opacity stays at or below 0.45.
 * Spatial motion is transform and opacity only.
 */

export const power4Out = Easing.out(Easing.poly(4));
export const power3Out = Easing.out(Easing.poly(3));
export const power2Out = Easing.out(Easing.poly(2));

export type Word = {
  text: string;
  from: number;
  dur: number;
  /** Frames this word starts before the previous word ends. Negative opens a gap. */
  lead: number;
  breakBefore?: boolean;
  muted?: boolean;
};

export type Cue = Word & { start: number };

export const planWhips = (origin: number, words: Word[]): Cue[] => {
  const cues: Cue[] = [];
  words.forEach((word, index) => {
    const previous = cues[index - 1];
    const start = previous ? previous.start + previous.dur - word.lead : origin;
    cues.push({ ...word, start });
  });
  return cues;
};

export const whipStyle = (frame: number, cue: Cue, color: string, muted: string): CSSProperties => {
  const y = interpolate(frame, [cue.start, cue.start + cue.dur], [cue.from, 0], {
    easing: power4Out,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return {
    opacity: frame >= cue.start ? 1 : 0,
    transform: `translateY(${Math.round(y)}px)`,
    display: "inline-block",
    marginRight: "0.26em",
    color: cue.muted ? muted : color,
    willChange: "transform",
  };
};

/** Group arrival. Stagger must stay inside one beat: count * staggerFrames / fps <= ~0.5s. */
export const popStyle = (frame: number, start: number, dur = 12): CSSProperties => {
  const progress = interpolate(frame, [start, start + dur], [0, 1], {
    easing: power3Out,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return {
    opacity: progress,
    transform: `scale(${progress})`,
    transformOrigin: "50% 50%",
    willChange: "transform",
  };
};

export const barStyle = (frame: number, start: number, dur = 21): CSSProperties => {
  const scaleY = interpolate(frame, [start, start + dur], [0, 1], {
    easing: power3Out,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return {
    transform: `scaleY(${scaleY})`,
    transformOrigin: "bottom center",
    willChange: "transform",
  };
};

export const bloomStyle = (frame: number, start = 4, dur = 18, peak = 0.34): CSSProperties => {
  const bloom = interpolate(frame, [start, start + dur], [0, 1], {
    easing: power2Out,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const phase = Math.max(0, frame - (start + dur)) / FPS;
  const breathe = Math.sin(phase * Math.PI * 2 * 0.35);
  const opacity = Math.min(0.45, peak * bloom + breathe * 0.025 * bloom);
  const scale = 0.9 + 0.1 * bloom + breathe * 0.012 * bloom;
  return {
    opacity,
    transform: `scale(${scale})`,
    transformOrigin: "30% 40%",
    willChange: "transform",
  };
};

export const plateStyle = (frame: number): CSSProperties => {
  const reveal = interpolate(frame, [0, 16], [0, 1], {
    easing: power2Out,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const scale = interpolate(frame, [0, 16], [1.035, 1], {
    easing: power2Out,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return {
    opacity: reveal,
    transform: `scale(${scale})`,
    transformOrigin: "72% 58%",
    willChange: "transform",
  };
};
