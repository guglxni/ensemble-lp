import { BaseError, ContractFunctionRevertedError } from 'viem';

/** Judge-facing text for reverts a commit, reveal, or swap can hit. Unknown names are split into words. */
const ERROR_TEXT: Record<string, string> = {
  WrongPhase: 'The epoch is in a different phase. Refresh the page and use the action for the phase that is open.',
  CommitWindowClosed: 'The commit window has closed.',
  CommitWindowOpen: 'The commit window is still open.',
  RevealWindowClosed: 'The reveal window has closed.',
  RevealWindowOpen: 'The reveal window is still open.',
  CommitmentExists: 'This wallet already committed for the epoch.',
  MissingCommitment: 'This wallet has no commitment to reveal.',
  RevealExists: 'This wallet already revealed.',
  InvalidCommitment: 'The commitment is empty. Commit again from this page.',
  ForecastDomainMismatch: 'The bins and salt do not match the commitment. Use the same five numbers and the same salt.',
  WrongCurator: 'This hook only accepts its fixed roster. The live epoch does not send commits to a v1 hook.',
  CohortFull: 'The cohort is full. This epoch is not accepting another forecast.',
  ApplicationWindowClosed: 'The window for that call has closed.',
  UserRejectedRequestError: 'The wallet rejected the request.',
};

export function humanizeErrorName(name: string): string {
  const known = ERROR_TEXT[name];
  if (known) return known;
  const words = name.replace(/([a-z0-9])([A-Z])/g, '$1 $2');
  return `${words.charAt(0).toUpperCase()}${words.slice(1)}.`;
}

export function explainError(error: unknown): string {
  if (error instanceof BaseError) {
    const revert = error.walk((item) => item instanceof ContractFunctionRevertedError);
    if (revert instanceof ContractFunctionRevertedError) {
      const name = revert.data?.errorName;
      if (name) return humanizeErrorName(name);
      if (revert.reason) return revert.reason;
    }
    const rejected = error.walk((item) => (item as { name?: string }).name === 'UserRejectedRequestError');
    if (rejected) return ERROR_TEXT.UserRejectedRequestError ?? 'The wallet rejected the request.';
    if (/user rejected|user denied/i.test(error.shortMessage)) return 'The wallet rejected the request.';
    return error.shortMessage || 'The transaction failed.';
  }
  if (error instanceof Error && error.message) return error.message;
  return 'The transaction failed.';
}
