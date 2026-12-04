/** 30fps so a waterfall overlap of one frame is about 33ms. */
export const FPS = 30;

export const WIDTH = 1920;
export const HEIGHT = 1080;

export const SLIDES = [
  { id: "title", frames: 150 },
  { id: "hook", frames: 156 },
  { id: "lifecycle", frames: 168 },
  { id: "bins", frames: 168 },
  { id: "epoch", frames: 186 },
  { id: "addresses", frames: 210 },
  { id: "guide", frames: 186 },
  { id: "reactive", frames: 210 },
  { id: "limits", frames: 180 },
  { id: "close", frames: 180 },
] as const;

export type SlideId = (typeof SLIDES)[number]["id"];

export const DURATION = SLIDES.reduce((sum, slide) => sum + slide.frames, 0);

export const SLIDE_COUNT = SLIDES.length;

/** Settled frames used by `npm run stills`. Keep package.json in step with these. */
export const STILL_FIRST = 72;
export const STILL_LAST = SLIDES.slice(0, -1).reduce((sum, slide) => sum + slide.frames, 0) + 80;

export const locate = (frame: number): { index: number; id: SlideId; local: number } => {
  let cursor = 0;
  for (let index = 0; index < SLIDES.length; index++) {
    const slide = SLIDES[index];
    const next = cursor + slide.frames;
    if (frame < next) {
      return { index, id: slide.id, local: frame - cursor };
    }
    cursor = next;
  }
  const last = SLIDES.length - 1;
  return { index: last, id: SLIDES[last].id, local: SLIDES[last].frames - 1 };
};
