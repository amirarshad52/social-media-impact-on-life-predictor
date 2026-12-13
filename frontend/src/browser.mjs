export function predict(m, profile) {
  const x = m.numeric.map((key, i) =>
    Math.fround(((profile[key] ?? m.median[i]) - m.mean[i]) / m.scale[i]));
  m.categorical.forEach((key, i) => {
    for (const value of m.categories[i]) x.push(Number(profile[key] === value));
  });
  const scores = m.priors.map(Math.log);
  for (const stage of m.trees) {
    stage.forEach((tree, i) => {
      let node = tree[0];
      while (node[0] !== -1) {
        node = tree[x[node[2]] <= node[3] ? node[0] : node[1]];
      }
      scores[i] += m.rate * node[4];
    });
  }
  const max = Math.max(...scores);
  const weights = scores.map(s => Math.exp(s - max));
  const total = weights.reduce((a, b) => a + b);
  return {
    impact: m.labels[scores.indexOf(max)],
    probabilities: Object.fromEntries(m.labels.map((label, i) => [label, weights[i] / total])),
  };
}

let model;
export async function request(path, config) {
  model ??= await (await fetch('./model.json')).json();
  return path === '/api/options' ? model.options : predict(model, JSON.parse(config.body));
}
