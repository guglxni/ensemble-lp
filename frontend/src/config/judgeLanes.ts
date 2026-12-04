/**
 * Live open-roster judge epochs. Same records as deployments/judge-demo.json.
 * Env overrides are intentionally absent: these are the deployed addresses.
 */

export interface JudgeLane {
  chainId: number;
  name: string;
  rpc: string;
  explorer: string;
  hook: string;
  router: string;
  publicSwapRouter: string;
  scoring: string;
  token0: string;
  token1: string;
  poolId: string;
  poolManager: string;
  callbackProxy: string;
  fee: number;
  tickSpacing: number;
  epoch: number;
  commitDeadlineUtc: string;
  revealDeadlineUtc: string;
  activationDeadlineUtc: string;
  fixedCloseCapUtc: string;
}

export const JUDGE_LANES: readonly JudgeLane[] = [
  {
    chainId: 11155111,
    name: "Ethereum Sepolia",
    rpc: "https://ethereum-sepolia-rpc.publicnode.com",
    explorer: "https://sepolia.etherscan.io",
    hook: "0x4619f77908B6377a993F5E90B5dEf07F9Af48040",
    router: "0x11ae3A96c3a43Ba5754cD43DE16735450596eF21",
    publicSwapRouter: "0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233",
    scoring: "0x04a13C27CFB0B848A04630E2361d9588ea0d22D2",
    token0: "0x04080CEd4ab2870EC4D08BF7cCd0aA33BAeCfd12",
    token1: "0xfA6de96B94c4232f1c22dc99B753B1DC2f9415A4",
    poolId: "0xd9316b3b7001261752f85765d8e26b57978b4fb475740cee0ad4e3437f5b0919",
    poolManager: "0xE03A1074c86CFeDd5C142C4F04F1a1536e203543",
    callbackProxy: "0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4",
    fee: 3000,
    tickSpacing: 60,
    epoch: 2,
    commitDeadlineUtc: "2026-12-11 16:00:24 UTC",
    revealDeadlineUtc: "2026-12-11 20:00:24 UTC",
    activationDeadlineUtc: "2026-12-11 22:00:00 UTC",
    fixedCloseCapUtc: "2026-12-12 06:00:00 UTC",
  },
  {
    chainId: 84532,
    name: "Base Sepolia",
    rpc: "https://sepolia.base.org",
    explorer: "https://sepolia.basescan.org",
    hook: "0xb4904CF42970487C3fD53f7faA7546E6f2ecc040",
    router: "0x00C95D4164b9Df4e16eB6CA83247b8dDA5490c0f",
    publicSwapRouter: "0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7",
    scoring: "0xF050738E360751820BBdbd3653738793BFEe02ed",
    token0: "0x93b20A2ede62562e37197B7BAf492dA2AA5CAc0d",
    token1: "0xFB08F7f8Fb3105f15349bab2E3b67035424E4e49",
    poolId: "0x25bd53b5116d92124328908bf47c898c76aa9187581f2696faa1ef2821f40843",
    poolManager: "0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408",
    callbackProxy: "0x476F44b11F5C942c58f4c8E3d0300E5710743585",
    fee: 3000,
    tickSpacing: 60,
    epoch: 2,
    commitDeadlineUtc: "2026-12-11 16:00:14 UTC",
    revealDeadlineUtc: "2026-12-11 20:00:14 UTC",
    activationDeadlineUtc: "2026-12-11 22:00:00 UTC",
    fixedCloseCapUtc: "2026-12-12 06:00:00 UTC",
  },
  {
    chainId: 1301,
    name: "Unichain Sepolia",
    rpc: "https://sepolia.unichain.org",
    explorer: "https://sepolia.uniscan.xyz",
    hook: "0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040",
    router: "0x00C95D4164b9Df4e16eB6CA83247b8dDA5490c0f",
    publicSwapRouter: "0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7",
    scoring: "0xF050738E360751820BBdbd3653738793BFEe02ed",
    token0: "0x93b20A2ede62562e37197B7BAf492dA2AA5CAc0d",
    token1: "0xFB08F7f8Fb3105f15349bab2E3b67035424E4e49",
    poolId: "0x1b0c71027e46625f012c9f8b75f3454728d6ce88cfacab64d034af225ad778fb",
    poolManager: "0x00B036B58a818B1BC34d502D3fE730Db729e62AC",
    callbackProxy: "0x775c9B990ADe401060B78D0e98684eEf8d2466C1",
    fee: 3000,
    tickSpacing: 60,
    epoch: 2,
    commitDeadlineUtc: "2026-12-11 16:00:17 UTC",
    revealDeadlineUtc: "2026-12-11 20:00:17 UTC",
    activationDeadlineUtc: "2026-12-11 22:00:00 UTC",
    fixedCloseCapUtc: "2026-12-12 06:00:00 UTC",
  },
];

export function explorerAddress(explorer: string, address: string): string {
  return `${explorer}/address/${address}`;
}

export function explorerTx(explorer: string, hash: string): string {
  return `${explorer}/tx/${hash}`;
}
