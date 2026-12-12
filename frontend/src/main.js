import './style.css';

const groups = [
  ['Student profile', [
    ['Age', 'Age', 13, 100, 1, 19],
    ['Gender', 'Gender'],
    ['Academic_Level', 'Academic level'],
    ['Academic_Performance_GPA', 'GPA (optional)', 0, 4, 'any', 3.2],
  ]],
  ['Social media habits', [
    ['Primary_Platform', 'Primary platform'],
    ['Device_Type', 'Device'],
    ['Daily_Usage_Hours', 'Daily usage (hours)', 0, 24, 'any', 4.5],
    ['Weekend_Extra_Hours', 'Extra weekend usage (hours)', 0, 24, 'any', 1],
    ['Late_Night_Usage', 'Late-night usage'],
    ['Social_Comparison_Frequency', 'Social comparison frequency'],
  ]],
  ['Sleep and wellbeing', [
    ['Sleep_Duration_Hours', 'Sleep duration (hours)', 0, 24, 'any', 7],
    ['Sleep_Quality_Score', 'Sleep quality (1–5)', 1, 5, 1, 3],
    ['Perceived_Stress_Score', 'Perceived stress (0–40, optional)', 0, 40, 'any', 16],
    ['Mental_Health_Index', 'Mental health index (0–100)', 0, 100, 1, 75],
  ]],
];

const form = document.querySelector('#profile');
const button = form.querySelector('button');
const status = document.querySelector('#status');
const result = document.querySelector('#result');

function addGroup(title, definitions, options) {
  const fieldset = document.createElement('fieldset');
  const legend = document.createElement('legend');
  legend.textContent = title;
  fieldset.append(legend);

  for (const [name, caption, min, max, step, value] of definitions) {
    const label = document.createElement('label');
    label.textContent = caption;
    const choices = options[name];
    const control = document.createElement(choices ? 'select' : 'input');
    control.name = name;

    if (choices) {
      for (const [value, text] of choices) control.add(new Option(text, value));
    } else {
      Object.assign(control, { type: 'number', min, max, step, value });
      control.required = !caption.includes('optional');
    }
    label.append(control);
    fieldset.append(label);
  }
  document.querySelector('#fields').append(fieldset);
}

function showPrediction(data) {
  const category = document.createElement('strong');
  category.className = 'category';
  category.textContent = data.impact;
  result.replaceChildren(category);
  for (const [name, score] of Object.entries(data.probabilities).sort((a, b) => b[1] - a[1])) {
    const label = document.createElement('label');
    label.textContent = `${name} · ${(score * 100).toFixed(1)}%`;
    const meter = document.createElement('progress');
    meter.max = 1;
    meter.value = score;
    label.append(meter);
    result.append(label);
  }
}

async function request(path, config) {
  const response = await fetch(path, config);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(typeof error.detail === 'string' ? error.detail : 'Check your inputs and confirm the backend is running.');
  }
  return response.json();
}

async function start() {
  try {
    const options = await request('/api/options');
    const choices = Object.fromEntries(Object.entries(options).map(([key, list]) =>
      [key, list.map(value => [value, value])]));
    choices.Late_Night_Usage = [['false', 'No'], ['true', 'Yes']];
    for (const [title, definitions] of groups) addGroup(title, definitions, choices);
    button.disabled = false;
  } catch {
    status.textContent = 'Could not connect to the backend. Start the API, then reload this page.';
  }
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  button.disabled = true;
  status.textContent = 'Calculating…';
  result.textContent = '';
  try {
    const profile = {};
    for (const [key, value] of new FormData(form)) {
      const control = form.elements.namedItem(key);
      if (key === 'Late_Night_Usage') profile[key] = value === 'true';
      else if (control.type === 'number') profile[key] = value === '' ? null : Number(value);
      else profile[key] = value;
    }
    showPrediction(await request('/api/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(profile),
    }));
    status.textContent = '';
  } catch (error) {
    status.textContent = error.message;
    result.textContent = 'Prediction unavailable.';
  } finally {
    button.disabled = false;
  }
});

start();
