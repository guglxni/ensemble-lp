/** Proper categorical losses averaged over observed tick time in five ordered bins. */
export function probabilityScores(q: number[], seconds: number[], duration: number) {
  if (
    q.length !== 5 ||
    seconds.length !== 5 ||
    !Number.isSafeInteger(duration) ||
    duration <= 0 ||
    seconds.some((n) => !Number.isSafeInteger(n) || n < 0) ||
    seconds.reduce((a, b) => a + b, 0) !== duration ||
    q.some((p) => !Number.isFinite(p) || p <= 0 || p > 1) ||
    Math.abs(q.reduce((a, b) => a + b, 0) - 1) > 1e-12
  )
    return null;
  let logSkill = 0,
    brier = 0,
    ranked = 0,
    forecastCdf = 0,
    observedCdf = 0;
  for (let i = 0; i < q.length; i++) {
    const probability = q[i]!;
    const observed = seconds[i]! / duration;
    logSkill += observed * Math.log(probability / 0.2);
    brier += probability * probability + observed * (1 - 2 * probability);
    forecastCdf += probability;
    observedCdf += observed;
    if (i < q.length - 1)
      ranked += (forecastCdf * forecastCdf + observedCdf * (1 - 2 * forecastCdf)) / 4;
  }
  return { logSkill, brier, ranked };
}
