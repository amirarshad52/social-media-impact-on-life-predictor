"""Generate a standalone ChatGPT Sites build from the saved pipeline."""
import json
from pathlib import Path
from shutil import copyfile

from .features import BASE, CATEGORICAL, NUMERIC, OPTIONS
from .predict import load_model


def tree_nodes(estimator):
    tree = estimator.tree_
    return [
        [int(left), int(right), int(feature), threshold, value.item()]
        for left, right, feature, threshold, value in zip(
            tree.children_left, tree.children_right, tree.feature, tree.threshold, tree.value
        )
    ]


def export():
    prep, classifier = load_model().steps
    numeric = prep[1].named_transformers_["numeric"]
    encoder = prep[1].named_transformers_["categorical"][-1]
    model = classifier[1]
    data = dict(
        options=OPTIONS, numeric=NUMERIC, categorical=CATEGORICAL,
        median=numeric[0].statistics_.tolist(), mean=numeric[1].mean_.tolist(),
        scale=numeric[1].scale_.tolist(), categories=[c.tolist() for c in encoder.categories_],
        labels=model.classes_.tolist(), priors=model.init_.class_prior_.tolist(),
        rate=model.learning_rate,
        trees=[[tree_nodes(t) for t in stage] for stage in model.estimators_],
    )
    root = BASE.parent / "frontend"
    out = root / ".site" / "dist"
    out.mkdir(parents=True, exist_ok=True)
    (out / "model.json").write_text(json.dumps(data, separators=(",", ":")))
    copyfile(root / "src/style.css", out / "style.css")
    copyfile(root / "src/browser.mjs", out / "browser.mjs")
    html = (root / "index.html").read_text(encoding="utf8")
    html = html.replace("</head>", '<link rel="stylesheet" href="./style.css"></head>')
    (out / "index.html").write_text(html.replace("/src/main.js", "./main.js"), encoding="utf8")
    js = (root / "src/main.js").read_text(encoding="utf8")
    start = js.index("async function request(")
    end = js.index("async function start()", start)
    js = js[:start] + js[end:]
    js = js.replace("import './style.css';", "import { request } from './browser.mjs';")
    js = js.replace("Could not connect to the backend. Start the API, then reload this page.",
                    "Could not load the model. Reload this page to retry.")
    (out / "main.js").write_text(js, encoding="utf8")


if __name__ == "__main__":
    export()
