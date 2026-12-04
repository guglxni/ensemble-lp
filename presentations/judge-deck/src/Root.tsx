import { Composition } from "remotion";
import { JudgeDeck } from "./deck";
import { DURATION, FPS, HEIGHT, WIDTH } from "./timing";

export const RemotionRoot = () => {
  return (
    <Composition
      id="JudgeDeck"
      component={JudgeDeck}
      durationInFrames={DURATION}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
    />
  );
};
