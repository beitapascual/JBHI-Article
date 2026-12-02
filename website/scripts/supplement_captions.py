"""Generate LaTeX captions from the figure captions used by the website."""

import argparse
import json
from pathlib import Path


CAPTIONS = Path(__file__).resolve().parents[1] / "src/data/response-captions.json"
LATEX_TEXT = str.maketrans({"%": r"\%", "&": r"\&", "#": r"\#", "–": "--", "—": "---", "\u00a0": "~"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    rows = [r"\DeclareRobustCommand{\figurecaption}[1]{\csname figurecaption@#1\endcsname}"]
    for key, parts in json.loads(CAPTIONS.read_text(encoding="utf-8")).items():
        caption = "".join(part.translate(LATEX_TEXT) if isinstance(part, str) else rf"\({part['math']}\)" for part in parts)
        rows.append(rf"\expandafter\def\csname figurecaption@{key}\endcsname{{{caption}}}")
    (output / "figure-captions.tex").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
