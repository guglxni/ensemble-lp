import type { CSSProperties, ReactNode } from "react";
import { AbsoluteFill, Img, interpolate, staticFile } from "remotion";
import { body, display, mono } from "./fonts";
import { bloomStyle, plateStyle, popStyle } from "./motion";
import { DURATION } from "./timing";
import {
  FAINT,
  INK_0,
  LABEL,
  LINE,
  SIGNAL,
  SIGNAL_INK,
  TEXT,
} from "./theme";

export const BinMark = ({ size = 28 }: { size?: number }) => {
  return (
    <svg width={size} height={size} viewBox="0 0 512 512" aria-hidden="true">
      <rect x="8" y="8" width="496" height="496" rx="112" fill={INK_0} stroke={LINE} strokeWidth="16" />
      <rect x="94" y="218" width="48" height="112" rx="18" fill="#c2b2ff" />
      <rect x="162" y="174" width="48" height="156" rx="18" fill="#79d9e7" />
      <rect x="230" y="102" width="52" height="228" rx="19" fill={SIGNAL} />
      <rect x="302" y="174" width="48" height="156" rx="18" fill="#79d9e7" />
      <rect x="370" y="218" width="48" height="112" rx="18" fill="#c2b2ff" />
      <path d="M86 366H426" stroke={FAINT} strokeWidth="12" strokeLinecap="round" />
      <circle cx="256" cy="366" r="14" fill={TEXT} />
    </svg>
  );
};

const pad = (value: number) => String(value).padStart(2, "0");

export const Frame = ({
  frame,
  index,
  local,
  plate,
  children,
}: {
  frame: number;
  index: number;
  local: number;
  plate: boolean;
  children: ReactNode;
}) => {
  const progress = interpolate(frame, [0, DURATION - 1], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ background: INK_0, color: TEXT, fontFamily: body.fontFamily, overflow: "hidden" }}>
      {plate ? (
        <AbsoluteFill style={{ overflow: "hidden" }}>
          <Img
            src={staticFile("five-bin-plate.jpg")}
            style={{ width: "100%", height: "100%", objectFit: "cover", ...plateStyle(local) }}
          />
          <AbsoluteFill
            style={{
              background:
                "linear-gradient(90deg, #0d1110 0%, rgba(13,17,16,0.96) 34%, rgba(13,17,16,0.62) 56%, rgba(13,17,16,0.28) 100%)",
            }}
          />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill style={{ pointerEvents: "none" }}>
          <div
            style={{
              position: "absolute",
              width: 680,
              height: 680,
              left: 20,
              top: 70,
              borderRadius: "50%",
              background: "radial-gradient(circle, rgba(78, 104, 32, 0.95) 0%, rgba(200, 243, 106, 0) 68%)",
              ...bloomStyle(local),
            }}
          />
        </AbsoluteFill>
      )}
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(#2c3934 1px, transparent 1px), linear-gradient(90deg, #2c3934 1px, transparent 1px)",
          backgroundSize: "32px 32px",
          opacity: plate ? 0.14 : 0.22,
          maskImage: "radial-gradient(ellipse 78% 70% at 68% 42%, #000 20%, transparent 76%)",
          WebkitMaskImage: "radial-gradient(ellipse 78% 70% at 68% 42%, #000 20%, transparent 76%)",
        }}
      />
      <div style={{ display: "flex", flexDirection: "column", height: "100%", padding: "32px 80px 36px", position: "relative" }}>
        <header style={{ display: "flex", alignItems: "center", justifyContent: "space-between", minHeight: 52 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <BinMark size={34} />
            <span style={{ fontFamily: display.fontFamily, fontWeight: 700, fontSize: 26, letterSpacing: "-0.05em" }}>
              ensemble<span style={{ color: SIGNAL }}>LP</span>
            </span>
          </div>
          <span style={{ fontFamily: mono.fontFamily, fontSize: 16, color: LABEL, letterSpacing: "0.08em" }}>
            UHI11 · {pad(index + 1)} / {pad(10)}
          </span>
        </header>
        <div style={{ flex: 1, display: "flex", alignItems: "center", minHeight: 0 }}>
          <div style={{ width: "100%" }}>{children}</div>
        </div>
        <footer style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 24, minHeight: 36 }}>
          <span style={{ fontFamily: mono.fontFamily, fontSize: 15, color: LABEL, letterSpacing: "0.04em" }}>
            HK-UHI11-1317 · TESTNET ONLY · NOT AUDITED · NO YIELD
          </span>
          {plate ? (
            <span style={{ fontFamily: mono.fontFamily, fontSize: 14, color: LABEL }}>PALETTE PLATE · NOT A FORECAST</span>
          ) : (
            <span style={{ fontFamily: mono.fontFamily, fontSize: 14, color: LABEL }}>ACTIVE MANAGEMENT AND CURATED LIQUIDITY</span>
          )}
        </footer>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 3, background: "#212b27" }}>
        <div
          style={{
            width: "100%",
            height: "100%",
            background: SIGNAL,
            transform: `scaleX(${progress})`,
            transformOrigin: "left center",
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

export const Kicker = ({ children }: { children: ReactNode }) => {
  return (
    <p
      style={{
        margin: "0 0 16px",
        fontFamily: mono.fontFamily,
        fontWeight: 500,
        fontSize: 16,
        letterSpacing: "0.08em",
        textTransform: "uppercase",
        color: LABEL,
      }}
    >
      {children}
    </p>
  );
};

export const headingStyle = (size: number): CSSProperties => ({
  margin: 0,
  fontFamily: display.fontFamily,
  fontWeight: 600,
  fontSize: size,
  lineHeight: 0.98,
  letterSpacing: "-0.05em",
});

export const Chip = ({
  children,
  tone = "neutral",
  frame,
  start,
}: {
  children: ReactNode;
  tone?: "neutral" | "signal" | "notice";
  frame: number;
  start: number;
}) => {
  const toneStyle: CSSProperties =
    tone === "signal"
      ? { color: SIGNAL, borderColor: "#5f7a37" }
      : tone === "notice"
        ? { color: "#f2bd6b", borderColor: "#7a5f32" }
        : { color: TEXT, borderColor: "#56665e" };
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        minHeight: 36,
        padding: "0 14px",
        borderRadius: 999,
        border: "1px solid",
        background: "rgba(13, 17, 16, 0.55)",
        fontFamily: mono.fontFamily,
        fontSize: 15,
        fontWeight: 500,
        letterSpacing: "0.02em",
        ...toneStyle,
        ...popStyle(frame, start, 10),
      }}
    >
      {children}
    </span>
  );
};

export const IdPill = ({ children, frame, start }: { children: ReactNode; frame: number; start: number }) => {
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        minHeight: 36,
        padding: "0 12px",
        borderRadius: 6,
        background: SIGNAL,
        color: SIGNAL_INK,
        fontFamily: mono.fontFamily,
        fontSize: 16,
        fontWeight: 500,
        letterSpacing: "0.02em",
        ...popStyle(frame, start, 10),
      }}
    >
      {children}
    </span>
  );
};
