import type { DeploymentsData } from '../src/data/types';

export const FRONTEND_ROOT: string;
export const REPO_ROOT: string;
export const OUTPUT: string;
export const LANES: ReadonlyArray<{ lane: string; name: string; short: string }>;
export const STAGE_LABELS: Readonly<Record<string, string>>;
export const PHASES: ReadonlyArray<{ id: string; label: string; stages: string[] }>;
export function phaseOf(stage: string): string;
export function stageLabel(stage: string): string;
export function wadToDecimal(value: string): string;
export function castInt(value: unknown, field: string): number;
export function castIntArray(value: unknown, field: string): number[];
export function solidityEnum(name: string, file?: string): string[];
export function readPublicDemo(root: string, lane: string, chainId: number, sources: Array<{ path: string; sha256: string }>): unknown;
export function buildDeployments(root?: string): DeploymentsData;
export function serialise(data: unknown): string;
