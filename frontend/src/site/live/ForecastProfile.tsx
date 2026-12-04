import { useId } from 'react';
import { BIN_LABELS, binShare } from '../../live/forecastForm';

const PALETTE = ['#7e9de0', '#86d3cd', '#dcff79', '#f5c880', '#de9fbb'];

/** Layered contour glyphs. Their height follows the draft share; labels retain exact input values. */
export function ForecastProfile({ bins, valid }: { bins: readonly string[]; valid: boolean }) {
  const id = useId();
  return (
    <figure className="forecast-profile">
      <figcaption>
        <span>Forecast profile</span>
        <span>{valid ? 'Local draft' : 'Editing'}</span>
      </figcaption>
      <svg viewBox="0 0 500 208" role="img" aria-labelledby={id}>
        <title id={id}>{bins.map((bin, i) => BIN_LABELS[i] + ' ' + bin).join(', ')}</title>
        <g transform="translate(20 168)">
          {bins.map((bin, i) => {
            const share = Math.min(1, Math.max(0, binShare(bin)));
            const height = Math.sqrt(share) * 134;
            return (
              <g
                key={i}
                transform={`translate(${50 + i * 90} ${8 - i * 3})`}
                fill="none"
                stroke={PALETTE[i]}
              >
                {Array.from({ length: 23 }, (_, level) => {
                  const t = level / 22;
                  const radius = 47 * Math.cos(t * 1.45);
                  return (
                    <ellipse
                      key={level}
                      cx={t * 11}
                      cy={-t * height}
                      rx={radius}
                      ry={radius * 0.3}
                      opacity={0.32 + t * 0.68}
                    />
                  );
                })}
              </g>
            );
          })}
        </g>
        {BIN_LABELS.map((label, i) => (
          <text key={label} x={70 + i * 90} y="201" textAnchor="middle" className="profile-label">
            {label}
          </text>
        ))}
      </svg>
    </figure>
  );
}
