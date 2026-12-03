/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** "true" only in the hosted synthetic-demo build; switches wording from local-only to hosted. */
  readonly VITE_HOSTED_DEMO?: string;
  /** Public origin of the hosted synthetic demo, shown on the Live demo card when known. */
  readonly VITE_HOSTED_URL?: string;
}
