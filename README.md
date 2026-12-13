# Social Media Impact Predictor

**[Try the live demo](https://social-media-impact-amirarshad52.mauvejam4096.chatgpt.site)** · [LinkedIn](https://www.linkedin.com/in/aamir-arshad-40531725a/) · [GitHub repository](https://github.com/amirarshad52/social-media-impact-on-life-predictor)

The public demo runs the saved model in your browser. Form entries stay on your device.

**Windows quick start** — Install Python 3.12 or 3.13 with the Python launcher and Node.js 22 or newer. Double-click **start.bat** in the extracted project folder. The first run needs internet access to install missing dependencies. The launcher builds the frontend and opens the local FastAPI app in your browser. Keep the terminal open during the demo and press Ctrl+C to stop.

A machine learning web app that predicts whether the overall social media impact label for a student profile is **Beneficial**, **Neutral**, or **Negative**. The app combines a scikit-learn model, a FastAPI backend, and a Vite frontend.

| Dataset | App classifier | Held-out accuracy | Held-out macro F1 |
| --- | --- | ---: | ---: |
| 4,500 student records | Gradient Boosting | 97.33% | 93.53% |

## App Preview

![Social Media Impact Predictor showing a sample prediction](web_page_image.png)

## What the app does

- Collects student profile, social media usage, and sleep and wellbeing inputs.
- Returns a predicted label and scores for all three classes.
- Includes a Jupyter notebook for exploring the data and comparing models, plus a Python script for retraining the model used by the app.

## Dataset

The project uses the [Impact of Social Media on Life dataset on Kaggle](https://www.kaggle.com/datasets/harishyadav0506/impact-of-social-media-on-life). The CSV contains **4,500 rows and 16 columns**. The model uses **14 input features** after excluding `Student_ID` and setting aside `Overall_Impact` as the target.

Inputs include age, academic level, GPA, primary platform, daily usage, late-night usage, sleep duration and quality, stress score, and mental health index.

| Target label | Records | Share |
| --- | ---: | ---: |
| Beneficial | 3,681 | 81.8% |
| Neutral | 654 | 14.5% |
| Negative | 165 | 3.7% |

## Machine learning workflow

1. **Split the data.** Use a stratified 80/20 split with random seed 42. This gives 3,600 training records and 900 test records while preserving the class proportions approximately.
2. **Preprocess inputs inside each model pipeline.** Fill missing numeric values with training medians and scale numeric inputs. Fill missing categorical values with the most frequent category and one-hot encode them.
3. **Compare three classifiers.** The notebook evaluates Logistic Regression, Random Forest, and Gradient Boosting. Logistic Regression and Random Forest use balanced class weights.
4. **Select and evaluate the model.** Compare mean macro F1 using stratified five-fold cross-validation on the training split. Refit the selected pipeline on that full training split and evaluate it on the 900 held-out records.

The selected Gradient Boosting model uses the original class distribution. Macro F1 gives the rare Negative class the same weight as each other class when calculating the evaluation score.

| Model | Notebook test accuracy | Notebook test macro F1 |
| --- | ---: | ---: |
| Logistic Regression | 97.00% | 93.37% |
| Random Forest | 96.67% | 91.87% |
| **Gradient Boosting** | **97.33%** | **93.53%** |

The app model correctly classified **876 of 900** held-out records and identified **30 of 33** actual Negative cases.

## Project structure

```text
backend/
  api.py                         FastAPI routes
  features.py                    Input schema and feature columns
  preprocessing.py               Numeric and categorical transforms
  predict.py                     Load the model and predict a label
  train.py                       Cross-validation and training
  requirements.txt               Python dependencies
  data/
    Social_media_impact_on_life.csv
    Group 2_5B_Social_media_impact_on_life.ipynb
    Original_Notebook_README.md
  models/
    social_media_impact.joblib    Model used by the web app
    original-notebook-model.pkl   Original notebook model for reference
frontend/
  src/
    main.js                      Prediction form and API requests
    style.css                    Frontend styles
  index.html
  package.json
  package-lock.json
  vite.config.js                 Routes /api requests to FastAPI
.gitignore
README.md
```

## Run locally

Open the folder that contains both `backend/` and `frontend/` in VS Code. The commands below use **Python 3.12** and **Node.js 22 or newer**.

### 1. Start the backend

In a **Windows Command Prompt** terminal, run these commands from the project root.

```cmd
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.venv\Scripts\python.exe -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

The commands call the virtual environment's Python directly. On **macOS or Linux**, use the following commands.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
.venv/bin/python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000
```

Open the [backend health check](http://127.0.0.1:8000/api/health). When the API can load the model, it returns `{"status":"ok"}`.

### 2. Start the frontend

Keep the backend running. Open a **second terminal** at the project root.

```bash
cd frontend
npm ci
npm run dev
```

On Windows PowerShell, use `npm.cmd` if PowerShell blocks the npm script. Open the [prediction form](http://localhost:5173) and click **Predict impact** after completing the fields.

### Try a verified test profile

| Form field | Value |
| --- | --- |
| Age, gender, academic level | 17, Male, High School |
| GPA | 2.38 |
| Platform and device | Instagram, Smartphone |
| Daily usage and extra weekend usage | 14 hours, 1.1 hours |
| Late-night usage and social comparison | No, Frequently |
| Sleep duration and quality | 4.3 hours, 1 out of 5 |
| Perceived stress and mental health index | 32 out of 40, 38 out of 100 |

The saved model predicts **Negative** for this profile, matching its dataset label, when all values are entered as shown.

## API endpoints

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Check whether the API can load the saved model |
| GET | `/api/options` | Retrieve supported categorical input values |
| POST | `/api/predict` | Submit a student profile and receive a label and class scores |

Open the [interactive API documentation](http://127.0.0.1:8000/docs) to view the input schema and try requests.

## Notebook and retraining

Open the [project notebook](backend/data/Group%202_5B_Social_media_impact_on_life.ipynb) in Jupyter or VS Code to review the analysis, preprocessing, model comparison, classification report, and confusion matrix.

To train the app model again, run this from the project root in Windows Command Prompt.

```cmd
.venv\Scripts\python.exe -m backend.train
```

On macOS or Linux, run `.venv/bin/python -m backend.train`. Restart FastAPI after retraining so it loads the updated pipeline from `backend/models/social_media_impact.joblib`.

## Limitations

The model estimates a label from the supplied dataset for educational use. Its test scores describe one held-out split. The Negative class had only 33 test examples, and performance across age groups has not been established by the reported evaluation.

## Contributors

- [Aamir Arshad on LinkedIn](https://www.linkedin.com/in/aamir-arshad-40531725a/)

