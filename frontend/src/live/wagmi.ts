import { createConfig, injected } from 'wagmi';
import { baseSepolia, sepolia, unichainSepolia } from 'viem/chains';
import { transportFor } from './chains';

// Injected wallets only (MetaMask, Rabby, Brave, ...). No WalletConnect project id or any other secret is needed.
export const wagmiConfig = createConfig({
  chains: [baseSepolia, unichainSepolia, sepolia],
  connectors: [injected({ shimDisconnect: true })],
  multiInjectedProviderDiscovery: true,
  transports: {
    [baseSepolia.id]: transportFor(baseSepolia.id),
    [unichainSepolia.id]: transportFor(unichainSepolia.id),
    [sepolia.id]: transportFor(sepolia.id),
  },
  pollingInterval: 3_000,
});

declare module 'wagmi' {
  interface Register {
    config: typeof wagmiConfig;
  }
}
