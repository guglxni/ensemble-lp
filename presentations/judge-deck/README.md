# EnsembleLP judge deck

Silent 16:9 film for Uniswap Hookathon UHI11 judges. Project `HK-UHI11-1317`. Ten slides, 1920×1080, 30 fps, 1794 frames (59.8 seconds).

The palette, type, and five-bin mark follow the live site: Space Grotesk, Inter, IBM Plex Mono, and the tokens in `frontend/src/styles/tokens.css`. Motion is frame-driven: waterfall headlines (binary opacity, power4 out), card pops (power3 out, no bounce), baseline `scaleY` bars, and a glow that blooms then breathes. The generated plate on the open and close is a palette study, not a forecast.

Claims match the judge guide. Epoch 2 is in COMMIT on the three Sepolia lanes. The Lasna keeper is deployed and paused. It has not finalized the judge epochs. A separate Unichain proof epoch was closed and finalized; Lasna has not posted that result (issue #6). There is no audit and no yield.

## Render

From this directory, after `npm install`:

```bash
npx remotion browser ensure
npm run render
npm run stills
```

`npm run render` writes `out/ensemblelp-judge-deck.mp4`.

`npm run stills` writes settled frames of the first and last slides:

- `out/slide-01.png` at frame 72
- `out/slide-10.png` at frame 1694

Those frames are `STILL_FIRST` and `STILL_LAST` in `src/timing.ts`.
