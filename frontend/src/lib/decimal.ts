import { decimalToWad } from '../api/parsers';

const WAD = 10n ** 18n;

export { decimalToWad };

export function formatPercent(value: string): string {
  const scaled = decimalToWad(value) * 100n;
  const whole = scaled / WAD;
  const fraction = (scaled % WAD).toString().padStart(18, '0').replace(/0+$/, '');
  return fraction ? `${whole}.${fraction}%` : `${whole}%`;
}
