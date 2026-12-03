"""Generate LaTeX tables from the released supplementary data."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook
from supplement_captions import LATEX_TEXT


MATERIALS = Path(__file__).resolve().parents[2] / "materials"
CLASS_COLORS = ("one", "two", "three", "four")


def read_table(number):
    with (MATERIALS / f"Table.S{number}.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source, delimiter=";"))[1:]


def participant_table(number):
    cells = defaultdict(dict)
    for participant, length, *counts in read_table(number):
        cells[participant][int(length)] = [int(value) for value in counts]
    lengths = sorted({length for row in cells.values() for length in row})
    columns = r"@{}l" + "|" + ("rrrr|" * len(lengths)).removesuffix("|") + r"@{}"
    header = "Participant & " + " & ".join(
        rf"\multicolumn{{4}}{{c{'|' if length != lengths[-1] else ''}}}{{$L={length}$}}"
        for length in lengths
    ) + r" \\"
    class_header = " & " + " & ".join(
        rf"\cellcolor{{class{color}}}\shortstack{{\scriptsize Class\\{index}}}"
        for _ in lengths
        for index, color in enumerate(CLASS_COLORS, 1)
    ) + r" \\"
    chunks = [
        r"\begin{landscape}",
        rf"\pdfdest name {{table-s{number}}} fit\relax",
        r"\begingroup",
        r"\footnotesize",
        r"\setlength{\tabcolsep}{0.28mm}",
        r"\renewcommand{\arraystretch}{1.1}",
        rf"\begin{{longtable}}{{{columns}}}",
        rf"\caption{{\materialcaption{{table-s{number}}}}}"
        rf"\label{{tab:participant-epochs-{number}}} \\",
        rf"\multicolumn{{{1 + 4 * len(lengths)}}}{{c}}{{\footnotesize\materialweb{{table-s{number}}}}} \\",
        r"\toprule",
        header, class_header, r"\midrule", r"\endfirsthead",
        rf"\multicolumn{{{1 + 4 * len(lengths)}}}{{l}}{{Table \thetable\ (continued)}} \\",
        r"\toprule", header, class_header, r"\midrule", r"\endhead",
        r"\midrule", r"\endfoot",
        r"\bottomrule", r"\endlastfoot",
    ]
    for participant, observations in cells.items():
        values = [
            rf"\cellcolor{{class{color}}}{count}"
            for length in lengths
            for color, count in zip(CLASS_COLORS, observations[length], strict=True)
        ]
        chunks.append(" & ".join([participant, *values]) + r" \\")
    chunks.extend([r"\end{longtable}", r"\endgroup", r"\end{landscape}"])
    return "\n".join(chunks)


def summary_table(number):
    class_columns = "".join(rf">{{\columncolor{{class{color}}}}}r" for color in CLASS_COLORS)
    rows = []
    for length, *counts in read_table(number):
        if length == "Total":
            rows.append(r"\midrule")
        values = [f"{int(count):,}" for count in counts]
        rows.append(" & ".join([length, *values]) + r" \\")
    return "\n".join([
        r"\begin{table}[H]",
        r"\centering",
        rf"\hypertarget{{table-s{number}}}{{}}\par",
        rf"\caption{{\materialcaption{{table-s{number}}}}}",
        rf"\label{{tab:aggregate-epochs-{number}}}",
        rf"\begin{{tabular}}{{r{class_columns}r}}",
        r"\toprule",
        r"$L$ & Class 1 & Class 2 & Class 3 & Class 4 & Total \\",
        r"\midrule",
        *rows,
        r"\bottomrule",
        r"\end{tabular}",
        rf"\par\smallskip{{\footnotesize\materialweb{{table-s{number}}}}}",
        r"\end{table}",
    ])



def trial_outcome_table():
    rows = []
    previous_cohort = None
    for cohort, label, total, successful, unsuccessful, percentage in read_table(7):
        if previous_cohort is not None and cohort != previous_cohort:
            rows.append(r"\midrule")
        color = CLASS_COLORS[int(label.split()[-1]) - 1]
        cells = [cohort if cohort != previous_cohort else "", rf"\cellcolor{{class{color}}}{label}"]
        cells.extend(f"{int(value):,}" for value in (total, successful, unsuccessful))
        cells.append(rf"{percentage}\%")
        rows.append(" & ".join(cells) + r" \\")
        previous_cohort = cohort
    return "\n".join([
        r"\begin{table}[H]",
        r"\centering",
        r"\hypertarget{table-s7}{}\par",
        r"\caption{\materialcaption{table-s7}}",
        r"\label{tab:trial-outcome}",
        r"\small",
        r"\begin{tabular}{@{}llrrrr@{}}",
        r"\toprule",
        r"Cohort & Relative class & Total & Successful & Unsuccessful & Successful (\%) \\",
        r"\midrule",
        *rows,
        r"\bottomrule",
        r"\end{tabular}",
        r"\par\smallskip{\footnotesize\materialweb{table-s7}}",
        r"\end{table}",
    ])


def ica_rows(number, first, last):
    book = load_workbook(MATERIALS / f"Table.S{number}.xlsx", read_only=True, data_only=True)
    try:
        return list(book["Summary"].iter_rows(min_row=first, max_row=last, values_only=True))
    finally:
        book.close()


def ica_rejection():
    rows = [r"\begin{tabular}{lcc}", r"\toprule",
            r"Class & Original pipeline & ICA-corrected pipeline \\", r"\midrule"]
    for label, _, original, corrected in ica_rows(5, 4, 7):
        values = [rf"${value.replace('±', r'\pm')}$" for value in (original, corrected)]
        rows.append(" & ".join([label, *values]) + r" \\")
    rows.extend([r"\bottomrule", r"\end{tabular}"])
    return "\n".join(rows)


def ica_components():
    rows = [r"\begin{tabular}{lrrr}", r"\toprule",
            r"Measure & Total & Recordings & Share \\", r"\midrule"]
    for label, count, recordings, share in ica_rows(6, 2, 8):
        values = [label, f"{count:,}", "--" if recordings is None else str(recordings),
                  "--" if share is None else f"{100 * share:.1f}\\%"]
        rows.append(" & ".join(values) + r" \\")
    rows.extend([r"\bottomrule", r"\end{tabular}"])
    return "\n".join(rows)


def addendum_table(number, columns, notes=()):
    filename = f"Table.{number}.csv"
    key = f"table-{number.lower()}"
    with (MATERIALS / filename).open(encoding="utf-8", newline="") as source:
        header, *data = csv.reader(source, delimiter=";")

    def row(values):
        cells = (value.translate(LATEX_TEXT).replace("±", r"\(\pm\)").replace("→", r"\(\to\)") for value in values)
        return " & ".join(cells) + r" \\"

    return "\n".join([
        r"\begin{table}[H]",
        r"\centering",
        rf"\hypertarget{{{key}}}{{}}\par",
        rf"\caption{{\materialcaption{{{key}}}}}",
        r"\small",
        rf"\begin{{tabular}}{{@{{}}{columns}@{{}}}}",
        r"\toprule",
        row(header),
        r"\midrule",
        *(row(values) for values in data),
        r"\bottomrule",
        r"\end{tabular}",
        *(rf"\par\footnotesize {note}" for note in notes),
        rf"\par\smallskip{{\footnotesize\materialweb{{{key}}}}}",
        r"\end{table}",
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, content in (("ica-rejection", ica_rejection()), ("ica-components", ica_components())):
        (args.output / f"{name}.tex").write_text(content + "\n", encoding="utf-8")
    for number in range(1, 5):
        table = participant_table(number) if number <= 2 else summary_table(number)
        (args.output / f"epoch-table-s{number}.tex").write_text(table + "\n", encoding="utf-8")
    (args.output / "trial-outcome.tex").write_text(trial_outcome_table() + "\n", encoding="utf-8")
    (args.output / "education.tex").write_text(addendum_table("S8", "lrr") + "\n", encoding="utf-8")
    cohort_notes = (
        "N = number of participants included in the analysis.",
        "Number of successful trials relative to the total number of trials, with the corresponding percentage in parentheses.",
        "Mean number of items correctly recalled per trial in the Corsi Block-Tapping Test, reflecting average visuospatial memory span.",
    )
    manuscript = (addendum_table("1", "lcc", cohort_notes),
                  addendum_table("2", "lcl", ("Class order: Class 1, Class 2, Class 3, Class 4.",)))
    (args.output / "manuscript-tables.tex").write_text("\n\n".join(manuscript) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
