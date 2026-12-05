import { WagmiProvider } from 'wagmi';
import { wagmiConfig } from '../../live/wagmi';
import { LiveView } from './LiveView';

export default function WalletStudio({ initialSlug }: { initialSlug: string | null }) {
  return (
    <WagmiProvider config={wagmiConfig}>
      <LiveView initialSlug={initialSlug} />
    </WagmiProvider>
  );
}
