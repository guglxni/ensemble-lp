import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadPlex } from "@remotion/google-fonts/IBMPlexMono";
import { loadFont as loadSpace } from "@remotion/google-fonts/SpaceGrotesk";
import { cancelRender, continueRender, delayRender } from "remotion";

export const display = loadSpace("normal", {
  weights: ["500", "600", "700"],
  subsets: ["latin"],
});

export const body = loadInter("normal", {
  weights: ["400", "500", "600"],
  subsets: ["latin"],
});

export const mono = loadPlex("normal", {
  weights: ["400", "500"],
  subsets: ["latin"],
});

const fontHandle = delayRender("Loading Space Grotesk, Inter, and IBM Plex Mono");
Promise.all([display.waitUntilDone(), body.waitUntilDone(), mono.waitUntilDone()])
  .then(() => continueRender(fontHandle))
  .catch((error: unknown) => {
    cancelRender(error instanceof Error ? error : new Error(String(error)));
  });
