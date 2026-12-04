/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** "true" only in the hosted wallet-demo build; the empty URL opens the live epoch. */
  readonly VITE_HOSTED_DEMO?: string;
  /** Public origin of the hosted demo, shown on the status card when known. */
  readonly VITE_HOSTED_URL?: string;
}
