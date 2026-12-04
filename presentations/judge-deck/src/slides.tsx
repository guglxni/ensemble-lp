import type { CSSProperties, ReactNode } from "react";
import { display, mono } from "./fonts";
import { barStyle, planWhips, popStyle, whipStyle, type Word } from "./motion";
import type { SlideId } from "./timing";
import {
  ALICE,
  BOB,
  FAINT,
  HOOKS,
  INK_0,
  INK_1,
  JUDGE_GUIDE,
  KEEPER,
  LABEL,
  LINE,
  LINE_STRONG,
  MUTED,
  NOTICE,
  REPO,
  SIGNAL,
  SIGNAL_INK,
  SITE,
  TEXT,
} from "./theme";
import { Chip, headingStyle, IdPill, Kicker } from "./chrome";

const Heading = ({ frame, words, size = 72 }: { frame: number; words: Word[]; size?: number }) => {
  const cues = planWhips(5, words);
  return (
    <h2 style={headingStyle(size)}>
      {cues.map((cue, index) => (
        <span key={`${cue.text}-${index}`}>
          {cue.breakBefore ? <br /> : null}
          <span style={whipStyle(frame, cue, TEXT, MUTED)}>{cue.text}</span>
        </span>
      ))}
    </h2>
  );
};

const Claim = ({ children, frame, start }: { children: ReactNode; frame: number; start: number }) => {
  return (
    <p
      style={{
        margin: "22px 0 0",
        maxWidth: 920,
        color: TEXT,
        fontSize: 28,
        lineHeight: 1.4,
        ...popStyle(frame, start, 14),
      }}
    >
      {children}
    </p>
  );
};

const cardStyle: CSSProperties = {
  background: `linear-gradient(180deg, ${INK_1}, ${INK_0})`,
  border: `1px solid ${LINE}`,
  borderRadius: 16,
  padding: "22px 24px",
};

export const TitleSlide = ({ local }: { local: number }) => {
  return (
    <div style={{ width: 860, alignSelf: "center" }}>
      <div style={{ display: "flex", gap: 10, alignItems: "center", marginBottom: 22 }}>
        <IdPill frame={local} start={2}>
          HK-UHI11-1317
        </IdPill>
        <Chip frame={local} start={5}>
          UHI11
        </Chip>
      </div>
      <Heading
        frame={local}
        size={88}
        words={[
          { text: "Forecast", from: 72, dur: 6, lead: 0 },
          { text: "the", from: 44, dur: 5, lead: -1 },
          { text: "time.", from: 40, dur: 4, lead: 1 },
          { text: "Inspect", from: 64, dur: 6, lead: 1, breakBefore: true, muted: true },
          { text: "the", from: 40, dur: 4, lead: 1, muted: true },
          { text: "liquidity.", from: 56, dur: 5, lead: 1, muted: true },
        ]}
      />
      <Claim frame={local} start={32}>
        A Uniswap v4 hook for Active Management and Curated Liquidity.
      </Claim>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginTop: 26 }}>
        <Chip frame={local} start={40} tone="signal">
          AFTER_SWAP
        </Chip>
        <Chip frame={local} start={43} tone="signal">
          Epoch 2 · COMMIT
        </Chip>
        <Chip frame={local} start={46}>
          Three Sepolia lanes
        </Chip>
      </div>
    </div>
  );
};

export const HookSlide = ({ local }: { local: number }) => {
  const cards = [
    { k: "Permission", t: "AFTER_SWAP only. The hook runs after the swap." },
    { k: "Who", t: "Any wallet can commit a five-bin forecast and later reveal it." },
    { k: "Positions", t: "The aggregated forecast becomes at most five liquidity positions." },
  ];
  return (
    <div style={{ width: "100%" }}>
      <Kicker>The hook</Kicker>
      <Heading
        frame={local}
        words={[
          { text: "Any", from: 64, dur: 6, lead: 0 },
          { text: "wallet.", from: 48, dur: 5, lead: 1 },
          { text: "Five", from: 70, dur: 6, lead: 1, breakBefore: true },
          { text: "bins.", from: 44, dur: 4, lead: 1 },
        ]}
      />
      <Claim frame={local} start={28}>
        EnsembleLP is a Uniswap v4 AFTER_SWAP hook. Commit and reveal stay open to any wallet. The hook turns the aggregated forecast into at most five liquidity positions.
      </Claim>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16, marginTop: 32 }}>
        {cards.map((card, index) => (
          <article key={card.k} style={{ ...cardStyle, ...popStyle(local, 40 + index * 4, 12) }}>
            <p style={{ margin: "0 0 8px", fontFamily: mono.fontFamily, fontSize: 14, letterSpacing: "0.08em", textTransform: "uppercase", color: LABEL }}>
              {card.k}
            </p>
            <p style={{ margin: 0, fontFamily: display.fontFamily, fontWeight: 600, fontSize: 28, letterSpacing: "-0.03em", lineHeight: 1.2 }}>
              {card.t}
            </p>
          </article>
        ))}
      </div>
    </div>
  );
};

export const LifecycleSlide = ({ local }: { local: number }) => {
  const steps = [
    { n: "01", name: "Commit", copy: "Seal a five-bin forecast. Epoch 2 is in COMMIT now." },
    { n: "02", name: "Reveal", copy: "Open that forecast during the reveal window." },
    { n: "03", name: "Activate", copy: "Swaps count only after activate." },
  ];
  return (
    <div style={{ width: "100%" }}>
      <Kicker>Order of play</Kicker>
      <Heading
        frame={local}
        words={[
          { text: "Commit,", from: 68, dur: 6, lead: 0 },
          { text: "then", from: 42, dur: 4, lead: 1 },
          { text: "reveal.", from: 56, dur: 5, lead: 1 },
        ]}
      />
      <div style={{ display: "grid", gap: 14, marginTop: 36 }}>
        {steps.map((step, index) => (
          <article
            key={step.n}
            style={{
              display: "grid",
              gridTemplateColumns: "88px 280px 1fr",
              gap: 18,
              alignItems: "center",
              ...cardStyle,
              ...popStyle(local, 28 + index * 4, 12),
            }}
          >
            <span
              style={{
                display: "grid",
                placeItems: "center",
                width: 56,
                height: 56,
                borderRadius: "50%",
                background: index === 0 ? SIGNAL : "transparent",
                color: index === 0 ? SIGNAL_INK : TEXT,
                border: `1px solid ${index === 0 ? SIGNAL : LINE_STRONG}`,
                fontFamily: mono.fontFamily,
                fontSize: 16,
              }}
            >
              {step.n}
            </span>
            <h3 style={{ margin: 0, fontFamily: display.fontFamily, fontWeight: 600, fontSize: 36, letterSpacing: "-0.04em" }}>{step.name}</h3>
            <p style={{ margin: 0, color: MUTED, fontSize: 24, lineHeight: 1.35 }}>{step.copy}</p>
          </article>
        ))}
      </div>
    </div>
  );
};

const BINS = [
  { label: "far-below", height: 157, color: ALICE },
  { label: "below", height: 219, color: BOB },
  { label: "center", height: 320, color: SIGNAL },
  { label: "above", height: 219, color: BOB },
  { label: "far-above", height: 157, color: ALICE },
] as const;

export const BinsSlide = ({ local }: { local: number }) => {
  return (
    <div style={{ width: "100%", display: "grid", gridTemplateColumns: "1fr 1.05fr", gap: 48, alignItems: "center" }}>
      <div>
        <Kicker>The grid</Kicker>
        <Heading
          frame={local}
          size={68}
          words={[
            { text: "Five", from: 70, dur: 6, lead: 0 },
            { text: "bins.", from: 48, dur: 5, lead: 1 },
            { text: "At", from: 40, dur: 4, lead: 1, breakBefore: true },
            { text: "most", from: 44, dur: 4, lead: 1 },
            { text: "five", from: 64, dur: 5, lead: 1 },
            { text: "ranges.", from: 52, dur: 5, lead: 1 },
          ]}
        />
        <Claim frame={local} start={30}>
          A forecast is five occupancy bins. The hook turns the aggregated forecast into at most five liquidity positions.
        </Claim>
      </div>
      <figure style={{ margin: 0, ...cardStyle, ...popStyle(local, 18, 14) }}>
        <figcaption style={{ display: "flex", justifyContent: "space-between", marginBottom: 18, fontFamily: mono.fontFamily, fontSize: 14, color: LABEL, letterSpacing: "0.06em" }}>
          <span>FIVE OCCUPANCY BINS</span>
          <span>MARK, NOT A LIVE FORECAST</span>
        </figcaption>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 16, height: 360 }}>
          {BINS.map((bin, index) => (
            <div key={bin.label} style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "flex-end", height: "100%" }}>
              <div
                style={{
                  height: bin.height,
                  borderRadius: 16,
                  background: bin.color,
                  ...barStyle(local, 28 + index * 2, 21),
                }}
              />
            </div>
          ))}
        </div>
        <div style={{ height: 2, marginTop: 10, background: FAINT }} />
        <div style={{ display: "flex", gap: 16, marginTop: 10 }}>
          {BINS.map((bin) => (
            <span key={bin.label} style={{ flex: 1, textAlign: "center", fontFamily: mono.fontFamily, fontSize: 13, color: bin.label === "center" ? SIGNAL : MUTED }}>
              {bin.label}
            </span>
          ))}
        </div>
      </figure>
    </div>
  );
};

export const EpochSlide = ({ local }: { local: number }) => {
  const clocks = [
    { k: "Commit", v: "Until about 16:00 UTC", d: "11 December 2026" },
    { k: "Reveal", v: "Until about 20:00 UTC", d: "Same day" },
    { k: "Activate", v: "Due by 22:00 UTC", d: "Swaps count only after activate" },
  ];
  return (
    <div style={{ width: "100%" }}>
      <Kicker>Epoch 2</Kicker>
      <Heading
        frame={local}
        words={[
          { text: "Live", from: 64, dur: 6, lead: 0 },
          { text: "in", from: 36, dur: 4, lead: 1 },
          { text: "COMMIT.", from: 72, dur: 6, lead: 1 },
        ]}
      />
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16, marginTop: 28 }}>
        {HOOKS.map((hook, index) => (
          <article key={hook.chain} style={{ ...cardStyle, ...popStyle(local, 26 + index * 4, 12) }}>
            <p style={{ margin: "0 0 8px", fontFamily: display.fontFamily, fontWeight: 600, fontSize: 28, letterSpacing: "-0.03em" }}>{hook.chain}</p>
            <p style={{ margin: 0, fontFamily: mono.fontFamily, fontSize: 16, color: LABEL }}>Chain {hook.chainId}</p>
            <p style={{ margin: "14px 0 0", display: "inline-flex" }}>
              <Chip frame={local} start={40 + index * 3} tone="signal">
                COMMIT
              </Chip>
            </p>
          </article>
        ))}
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16, marginTop: 16 }}>
        {clocks.map((clock, index) => (
          <article key={clock.k} style={{ ...cardStyle, borderLeft: `3px solid ${index === 2 ? NOTICE : SIGNAL}`, ...popStyle(local, 48 + index * 4, 12) }}>
            <p style={{ margin: "0 0 8px", fontFamily: mono.fontFamily, fontSize: 14, letterSpacing: "0.08em", color: LABEL }}>{clock.k.toUpperCase()}</p>
            <p style={{ margin: 0, fontFamily: display.fontFamily, fontWeight: 600, fontSize: 28, letterSpacing: "-0.03em" }}>{clock.v}</p>
            <p style={{ margin: "8px 0 0", color: MUTED, fontSize: 18 }}>{clock.d}</p>
          </article>
        ))}
      </div>
    </div>
  );
};

export const AddressSlide = ({ local }: { local: number }) => {
  return (
    <div style={{ width: "100%" }}>
      <Kicker>Live hooks</Kicker>
      <Heading
        frame={local}
        size={64}
        words={[
          { text: "Three", from: 64, dur: 6, lead: 0 },
          { text: "Sepolia", from: 52, dur: 5, lead: 1 },
          { text: "deployments.", from: 48, dur: 5, lead: 1 },
        ]}
      />
      <p style={{ margin: "18px 0 0", color: MUTED, fontSize: 22, ...popStyle(local, 24, 12) }}>
        Epoch 2 hooks. Not the finalized v1 hooks.
      </p>
      <div style={{ display: "grid", gap: 14, marginTop: 28 }}>
        {HOOKS.map((hook, index) => (
          <article
            key={hook.address}
            style={{
              ...cardStyle,
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 24,
              ...popStyle(local, 32 + index * 4, 12),
            }}
          >
            <div>
              <p style={{ margin: 0, fontFamily: display.fontFamily, fontWeight: 600, fontSize: 28, letterSpacing: "-0.03em" }}>{hook.chain}</p>
              <p style={{ margin: "6px 0 0", fontFamily: mono.fontFamily, fontSize: 15, color: LABEL }}>Chain {hook.chainId}</p>
            </div>
            <p style={{ margin: 0, fontFamily: mono.fontFamily, fontSize: 26, letterSpacing: "-0.01em", color: TEXT }}>{hook.address}</p>
          </article>
        ))}
      </div>
    </div>
  );
};

export const GuideSlide = ({ local }: { local: number }) => {
  const steps = [
    { n: "01", t: "Open the live site and connect an injected wallet." },
    { n: "02", t: "Pick Ethereum Sepolia, Base Sepolia, or Unichain Sepolia." },
    { n: "03", t: "Commit one five-bin forecast, then reveal it." },
    { n: "04", t: "Swap only after activate moves the epoch to ACTIVE." },
  ];
  return (
    <div style={{ width: "100%", display: "grid", gridTemplateColumns: "1.15fr 0.85fr", gap: 28, alignItems: "center" }}>
      <div>
        <Kicker>For judges</Kicker>
        <Heading
          frame={local}
          size={64}
          words={[
            { text: "Open", from: 60, dur: 6, lead: 0 },
            { text: "the", from: 36, dur: 4, lead: 1 },
            { text: "live", from: 48, dur: 5, lead: 1 },
            { text: "epoch.", from: 52, dur: 5, lead: 1 },
          ]}
        />
        <div style={{ display: "grid", gap: 10, marginTop: 28 }}>
          {steps.map((step, index) => (
            <div key={step.n} style={{ display: "grid", gridTemplateColumns: "52px 1fr", gap: 12, alignItems: "center", ...popStyle(local, 28 + index * 3, 10) }}>
              <span style={{ fontFamily: mono.fontFamily, color: SIGNAL, fontSize: 16 }}>{step.n}</span>
              <span style={{ fontSize: 24, lineHeight: 1.3 }}>{step.t}</span>
            </div>
          ))}
        </div>
      </div>
      <div style={{ display: "grid", gap: 14 }}>
        <LinkCard frame={local} start={44} label="Live site" href={SITE} />
        <LinkCard frame={local} start={48} label="Judge guide" href={JUDGE_GUIDE} />
      </div>
    </div>
  );
};

const SoftUrl = ({ href }: { href: string }) => {
  const parts = href.split(/(\/|\.)/);
  return (
    <>
      {parts.map((part, index) =>
        part === "/" || part === "." ? (
          <span key={index}>
            {part}
            <wbr />
          </span>
        ) : (
          <span key={index}>{part}</span>
        ),
      )}
    </>
  );
};

const LinkCard = ({ frame, start, label, href, note }: { frame: number; start: number; label: string; href: string; note?: string }) => {
  return (
    <article style={{ ...cardStyle, ...popStyle(frame, start, 12) }}>
      <p style={{ margin: "0 0 8px", fontFamily: mono.fontFamily, fontSize: 13, letterSpacing: "0.08em", color: LABEL }}>{label.toUpperCase()}</p>
      <p style={{ margin: 0, fontFamily: mono.fontFamily, fontSize: 18, lineHeight: 1.45, color: BOB }}>
        <SoftUrl href={href} />
      </p>
      {note ? <p style={{ margin: "8px 0 0", color: MUTED, fontSize: 16 }}>{note}</p> : null}
    </article>
  );
};

export const ReactiveSlide = ({ local }: { local: number }) => {
  return (
    <div style={{ width: "100%" }}>
      <Kicker>Reactive Network</Kicker>
      <Heading
        frame={local}
        size={64}
        words={[
          { text: "One", from: 56, dur: 5, lead: 0 },
          { text: "Lasna", from: 64, dur: 6, lead: 1 },
          { text: "keeper.", from: 48, dur: 5, lead: 1 },
          { text: "Paused", from: 68, dur: 6, lead: 1, breakBefore: true },
          { text: "on", from: 32, dur: 4, lead: 1 },
          { text: "purpose.", from: 48, dur: 5, lead: 1 },
        ]}
      />
      <Claim frame={local} start={32}>
        One Lasna keeper can callback to all three testnets. This judge keeper is deployed and paused so its reserve lasts until the close window.
      </Claim>
      <article style={{ ...cardStyle, marginTop: 22, display: "flex", justifyContent: "space-between", alignItems: "center", ...popStyle(local, 46, 12) }}>
        <div>
          <p style={{ margin: "0 0 6px", fontFamily: mono.fontFamily, fontSize: 14, letterSpacing: "0.08em", color: LABEL }}>JUDGE KEEPER · LASNA</p>
          <p style={{ margin: 0, fontFamily: mono.fontFamily, fontSize: 26 }}>{KEEPER}</p>
        </div>
        <Chip frame={local} start={52} tone="notice">
          Paused
        </Chip>
      </article>
      <div style={{ display: "grid", gridTemplateColumns: "1.2fr 0.8fr", gap: 14, marginTop: 14 }}>
        <article style={{ ...cardStyle, borderLeft: `3px solid ${NOTICE}`, ...popStyle(local, 58, 12) }}>
          <p style={{ margin: 0, fontSize: 22, lineHeight: 1.4 }}>
            A separate Unichain callback did close and finalize a proof epoch. Lasna has not posted that result yet. Issue #6.
          </p>
        </article>
        <article style={{ ...cardStyle, borderLeft: `3px solid ${NOTICE}`, ...popStyle(local, 62, 12) }}>
          <p style={{ margin: 0, fontSize: 22, lineHeight: 1.4, fontFamily: display.fontFamily, fontWeight: 600, letterSpacing: "-0.02em" }}>
            This keeper has not finalized the judge epochs.
          </p>
        </article>
      </div>
    </div>
  );
};

export const LimitsSlide = ({ local }: { local: number }) => {
  const rows = [
    "Testnet only. Not audited. No mainnet.",
    "A forecast score is not a return. No yield.",
    "Cohort cap 32. No commit bond. Mock tokens are not valuable.",
    "The paused keeper has not closed or finalized epoch 2.",
    "Lasna has not posted the proof-epoch result. Issue #6.",
  ];
  return (
    <div style={{ width: "100%" }}>
      <Kicker>Limits</Kicker>
      <Heading
        frame={local}
        words={[
          { text: "What", from: 56, dur: 5, lead: 0 },
          { text: "this", from: 40, dur: 4, lead: 1 },
          { text: "is", from: 32, dur: 4, lead: 1 },
          { text: "not.", from: 48, dur: 5, lead: 1 },
        ]}
      />
      <div style={{ display: "grid", gap: 12, marginTop: 32 }}>
        {rows.map((row, index) => (
          <div
            key={row}
            style={{
              display: "grid",
              gridTemplateColumns: "14px 1fr",
              gap: 16,
              alignItems: "center",
              ...cardStyle,
              padding: "16px 22px",
              ...popStyle(local, 26 + index * 3, 10),
            }}
          >
            <span style={{ width: 10, height: 10, borderRadius: 2, background: index >= 3 ? NOTICE : SIGNAL }} />
            <span style={{ fontSize: 26, lineHeight: 1.3 }}>{row}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export const CloseSlide = ({ local }: { local: number }) => {
  return (
    <div style={{ width: 980 }}>
      <Kicker>HK-UHI11-1317</Kicker>
      <Heading
        frame={local}
        size={80}
        words={[
          { text: "Forecast", from: 72, dur: 6, lead: 0 },
          { text: "the", from: 40, dur: 4, lead: 1 },
          { text: "time.", from: 48, dur: 5, lead: 1 },
          { text: "Inspect", from: 60, dur: 6, lead: 1, breakBefore: true, muted: true },
          { text: "the", from: 36, dur: 4, lead: 1, muted: true },
          { text: "liquidity.", from: 52, dur: 5, lead: 1, muted: true },
        ]}
      />
      <div style={{ display: "grid", gap: 12, marginTop: 28, maxWidth: 920 }}>
        <LinkCard frame={local} start={34} label="Live site" href={SITE} />
        <LinkCard frame={local} start={38} label="Judge guide" href={JUDGE_GUIDE} />
        <LinkCard frame={local} start={42} label="Repository" href={REPO} note="Private." />
      </div>
    </div>
  );
};

export const SLIDE_VIEW: Record<SlideId, (props: { local: number }) => ReactNode> = {
  title: TitleSlide,
  hook: HookSlide,
  lifecycle: LifecycleSlide,
  bins: BinsSlide,
  epoch: EpochSlide,
  addresses: AddressSlide,
  guide: GuideSlide,
  reactive: ReactiveSlide,
  limits: LimitsSlide,
  close: CloseSlide,
};
