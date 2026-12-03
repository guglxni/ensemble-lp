import type { ResearchData, StatusData } from '../src/data/types';

export const FRONTEND_ROOT: string;
export const REPO_ROOT: string;
export const RESEARCH_OUTPUT: string;
export const STATUS_OUTPUT: string;
export function buildResearch(readme: string, linkCheckText: string): ResearchData;
export function buildStatus(readme: string): StatusData;
export function renderResearchModule(data: ResearchData): string;
export function renderStatusModule(data: StatusData): string;
export function readDocuments(root?: string): { readme: string; linkCheck: string };
