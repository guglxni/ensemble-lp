import { useCurrentFrame } from "remotion";
import { Frame } from "./chrome";
import { SLIDE_VIEW } from "./slides";
import { locate } from "./timing";

export const JudgeDeck = () => {
  const frame = useCurrentFrame();
  const place = locate(frame);
  const View = SLIDE_VIEW[place.id];
  const plate = place.id === "title" || place.id === "close";
  return (
    <Frame frame={frame} index={place.index} local={place.local} plate={plate}>
      <View local={place.local} />
    </Frame>
  );
};
