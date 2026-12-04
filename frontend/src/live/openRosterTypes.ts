/** Fields copied from the open-roster worktree. Null means the file did not contain that value. */
export interface OpenDeploymentFields {
  chainId: number;
  hook: string | null;
  publicRouter: string | null;
  poolManager: string | null;
  poolId: string | null;
  token0: string | null;
  token1: string | null;
  epoch: number | null;
  commitDeadline: number | null;
  revealDeadline: number | null;
  observationEndsAt: number | null;
  deploymentSource: string | null;
  routerSource: string | null;
}

export interface OpenRosterMeta {
  present: boolean;
  specFound: boolean;
  hookAbiFound: boolean;
  routerAbiFound: boolean;
  note: string;
}
