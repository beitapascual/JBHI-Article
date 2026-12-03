"""Generate shared LaTeX captions and web links for the supplement."""

import argparse
import json
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / "src/data"
LATEX_TEXT = str.maketrans({"%": r"\%", "&": r"\&", "#": r"\#", "–": "--", "—": "---", "\u00a0": "~"})


def latex_part(part):
    if isinstance(part, str):
        return part.translate(LATEX_TEXT)
    if "math" in part:
        return rf"\({part['math']}\)"
    return rf"\href{{{part['href']}}}{{\texttt{{{part['text'].translate(LATEX_TEXT)}}}}}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    materials = json.loads((DATA / "material-sources.json").read_text(encoding="utf-8"))
    analyses = json.loads((DATA / "analyses.json").read_text(encoding="utf-8"))
    pages = {
        key: f"analyses/{analysis['slug']}/"
        for analysis in analyses
        for key in analysis["figures"] + analysis["tables"]
    }
    pages.update(dict.fromkeys(materials["methods"], "methods/"))
    captions = json.loads((DATA / "response-captions.json").read_text(encoding="utf-8"))
    assert captions.keys() == pages.keys(), captions.keys() ^ pages.keys()
    rows = [
        r"\DeclareRobustCommand{\materialcaption}[1]{\csname materialcaption@#1\endcsname}",
        r"\DeclareRobustCommand{\materialweb}[1]{\csname materialweb@#1\endcsname}",
    ]
    for key, parts in captions.items():
        caption = "".join(latex_part(part) for part in parts)
        rows.append(rf"\expandafter\def\csname materialcaption@{key}\endcsname{{{caption}}}")
        rows.append(rf"\expandafter\def\csname materialweb@{key}\endcsname{{\site{{{pages[key]}\#{key}}}{{View on the website}}}}")
    (output / "material-captions.tex").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
