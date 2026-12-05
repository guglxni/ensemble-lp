import { useEffect, useId, useRef, useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import { DEPLOYMENTS, laneVerified, occupancy } from '../../data/deployments';
import { BIN_LABELS } from '../../live/forecastForm';
import { href } from '../router';
const WIDTH = 760;
const HEIGHT = 436;
const lanes = DEPLOYMENTS.lanes.filter(laneVerified);
const percent = new Intl.NumberFormat('en', { style: 'percent', maximumFractionDigits: 1 });

function drawTerrain(ctx: CanvasRenderingContext2D, values: number[]) {
  ctx.clearRect(0, 0, WIDTH, HEIGHT);

  // Project the five bins in perspective. Depth is illustrative; the table gives exact bin shares.
  const project = (x: number, y: number, z = 0): [number, number] => [
    362 + x * (443 + y * 169) + (y - 0.5) * 140,
    162 + y * 193 - x * 115 - z * (165 + y * 66),
  ];
  const stroke = (points: [number, number][], color: string, width = 1) => {
    ctx.beginPath();
    for (const [index, [x, y]] of points.entries()) {
      if (index === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.stroke();
  };
  for (let i = 0; i <= 10; i++) {
    const x = i / 10 - 0.5;
    const y = i / 10;
    stroke([project(x, 0), project(x, 1)], i % 2 === 0 ? '#718e7155' : '#56705435');
    stroke([project(-0.5, y), project(0.5, y)], '#56705445');
  }
  const samples = Array.from({ length: 101 }, (_, i) => {
    const x = i / 100 - 0.5;
    const height = values.reduce(
      (sum, value, bin) => sum + value * Math.exp(-(((x - (bin - 2) / 5) / 0.092) ** 2)),
      0,
    );
    return { x, height };
  });
  for (let line = 0; line <= 37; line++) {
    const depth = line / 37;
    const taper = Math.sin(depth * Math.PI) ** 0.65;
    const points = samples.map(({ x, height }) => project(x, depth, height * taper * 2.06));
    const first = points[0]!;
    const last = points[points.length - 1]!;
    const light = ctx.createLinearGradient(first[0], 0, last[0], 0);
    light.addColorStop(0, '#567f72');
    light.addColorStop(0.31, '#9dd796');
    light.addColorStop(0.55, '#efffa8');
    light.addColorStop(0.78, '#8bc9a1');
    light.addColorStop(1, '#52766d');
    ctx.beginPath();
    ctx.moveTo(...first);
    for (const point of points.slice(1)) ctx.lineTo(...point);
    ctx.lineTo(...project(0.5, depth));
    ctx.lineTo(...project(-0.5, depth));
    ctx.closePath();
    ctx.globalAlpha = 0.11;
    ctx.fillStyle = '#36564a';
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(...first);
    for (const point of points.slice(1)) ctx.lineTo(...point);
    ctx.globalAlpha = 0.26 + 0.64 * taper;
    ctx.strokeStyle = light;
    ctx.lineWidth = line % 5 === 0 ? 1.55 : 0.85;
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
}

function Terrain({ values }: { values: number[] }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const displayed = useRef<number[] | null>(null);
  useEffect(() => {
    const element = canvas.current;
    if (!element || typeof CanvasRenderingContext2D === 'undefined') return;
    const ctx = element.getContext('2d');
    if (!ctx) return;

    const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
    const from = displayed.current ?? values.map((value) => value * 0.32);
    let frame = 0;
    let started: number | undefined;
    const paint = (shares: number[]) => {
      displayed.current = shares;
      drawTerrain(ctx, shares);
    };
    const step = (now: number) => {
      started ??= now;
      const elapsed = preference.matches ? 1 : Math.min(1, (now - started) / 480);
      const progress = 1 - (1 - elapsed) ** 3;
      paint(values.map((value, i) => from[i]! + (value - from[i]!) * progress));
      if (elapsed < 1) frame = requestAnimationFrame(step);
    };
    const resize = () => {
      const scale = Math.min(2, window.devicePixelRatio || 1);
      element.width = Math.round(WIDTH * scale);
      element.height = Math.round(HEIGHT * scale);
      ctx.setTransform(scale, 0, 0, scale, 0, 0);
      paint(preference.matches ? values : (displayed.current ?? from));
    };
    const settle = () => {
      if (!preference.matches) return;
      cancelAnimationFrame(frame);
      paint(values);
    };
    resize();
    frame = requestAnimationFrame(step);
    preference.addEventListener('change', settle);
    window.addEventListener('resize', resize);
    return () => {
      cancelAnimationFrame(frame);
      preference.removeEventListener('change', settle);
      window.removeEventListener('resize', resize);
    };
  }, [values]);
  return <canvas ref={canvas} width={WIDTH} height={HEIGHT} aria-hidden="true" />;
}

export function ForecastSurface() {
  const [selected, setSelected] = useState(
    lanes.find((lane) => lane.lane === 'base-sepolia')?.lane ?? lanes[0]?.lane,
  );
  const [aliceWeight, setAliceWeight] = useState(50);
  const id = useId();
  const lane = lanes.find((entry) => entry.lane === selected);
  const alice = lane?.reveals.find((entry) => entry.curator === 'alice');
  const bob = lane?.reveals.find((entry) => entry.curator === 'bob');
  if (!lane || !alice || !bob) return <p className="empty-state">No finalized forecast is bundled.</p>;
  const forecast = alice.q.map(
    (value, index) => (Number(value) * aliceWeight + Number(bob.q[index]) * (100 - aliceWeight)) / 100,
  );
  const observed = occupancy(lane);

  return (
    <figure className="forecast-surface" aria-labelledby={id + '-title'}>
      <figcaption className="surface-heading">
        <div>
          <span className="surface-title" id={id + '-title'}>
            Forecast surface
          </span>
          <p>Epoch {lane.epoch.epoch} · recorded reveals</p>
        </div>
        <a href={href.deployments(lane.lane)} className="surface-source">
          Inspect epoch <ArrowUpRight size={14} aria-hidden="true" />
        </a>
      </figcaption>
      <div className="surface-plot">
        <Terrain values={forecast} />
        <div className="surface-key" aria-hidden="true">
          <span /> Pooled forecast
        </div>
      </div>
      <div className="surface-data">
        <table>
          <caption className="sr-only">Pooled forecast and observed tick time for {lane.name}</caption>
          <thead>
            <tr>
              <th scope="col" className="surface-row-head">
                Bin
              </th>
              {BIN_LABELS.map((bin) => (
                <th key={bin} scope="col">
                  {bin}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row" className="surface-row-head">
                Forecast
              </th>
              {forecast.map((value, index) => (
                <td key={BIN_LABELS[index]}>{percent.format(value)}</td>
              ))}
            </tr>
            <tr>
              <th scope="row" className="surface-row-head">
                Observed
              </th>
              {observed.map((value, index) => (
                <td key={BIN_LABELS[index]}>{percent.format(value.share)}</td>
              ))}
            </tr>
          </tbody>
        </table>
        <div className="surface-controls">
          <label htmlFor={id + '-lane'}>
            <span>Testnet</span>
            <select id={id + '-lane'} value={selected} onChange={(event) => setSelected(event.target.value)}>
              {lanes.map((entry) => (
                <option key={entry.lane} value={entry.lane}>
                  {entry.name}
                </option>
              ))}
            </select>
          </label>
          <div>
            <label htmlFor={id + '-weight'} className="surface-weight">
              <span>Alice {aliceWeight}%</span>
              <span>Bob {100 - aliceWeight}%</span>
            </label>
            <input
              id={id + '-weight'}
              type="range"
              aria-label="Curator weights"
              min="0"
              max="100"
              value={aliceWeight}
              aria-valuetext={`Alice ${aliceWeight}%, Bob ${100 - aliceWeight}%`}
              onChange={(event) => setAliceWeight(Number(event.target.value))}
            />
          </div>
        </div>
      </div>
    </figure>
  );
}
