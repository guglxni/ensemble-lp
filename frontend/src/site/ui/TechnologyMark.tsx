const files = {
  uniswap: 'uniswap.svg',
  ethereum: 'ethereum.svg',
  base: 'base.svg',
  unichain: 'unichain.svg',
  reactive: 'reactive.svg',
  ink: 'ink.svg',
  arbitrum: 'arbitrum.svg',
  chainlink: 'chainlink.svg',
  circle: 'circle.svg',
  usdc: 'usdc.svg',
  across: 'across.svg',
  flaunch: 'flaunch.png',
  brevis: 'brevis.svg',
  eigenlayer: 'eigenlayer.png',
  fhenix: 'fhenix.svg',
} as const;

export type Technology = keyof typeof files;

const networks: Partial<Record<number, Technology>> = {
  11155111: 'ethereum',
  84532: 'base',
  1301: 'unichain',
  421614: 'arbitrum',
  763373: 'ink',
};

export function networkMark(chainId: number): Technology | undefined {
  return networks[chainId];
}

/** Display next to the technology's name. The image is decorative for assistive technology. */
export function TechnologyMark({ technology }: { technology: Technology }) {
  return (
    <img
      src={`/brands/${files[technology]}`}
      className="technology-mark"
      alt=""
      width={32}
      height={32}
      loading="lazy"
      decoding="async"
    />
  );
}
