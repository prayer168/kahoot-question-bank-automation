"""Export a complete Kahoot JSON bank for Wayground and check editor readback."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import kahoot as k

HEADERS = ["Question Text", "Question Type", "Option 1", "Option 2", "Option 3",
           "Option 4", "Option 5", "Correct Answer", "Time in seconds",
           "Image Link", "Answer explanation"]
FIELDS = ("question", "answers", "correct", "seconds", "why")


def questions(bank):
    k.inspect(bank)
    for i, item in enumerate(bank, 1):
        k.need(item["type"] in (k.QUIZ, k.TF), f"Q{i} 未支援 {item['type']}")
        k.need(not item.get("image"), f"Q{i} 圖片須另行處理")
        k.need(not item.get("multi") or len(item["correct"]) > 1,
               f"Q{i} 複選須有多個正解")
        yield [item[key] for key in FIELDS]


def export(bank, output):
    rows = []
    for stem, options, keys, seconds, why in questions(bank):
        multiple = len(keys) > 1
        kind = "Checkbox" if multiple else "Multiple Choice"
        answer = ",".join(map(str, keys)) if multiple else keys[0]
        rows.append([stem, kind, *options, *([None] * (5-len(options))),
                     answer, seconds, None, why])
    k.need(output.suffix.lower() == ".xlsx", "請指定 .xlsx 檔")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        path = Path(tmp) / "import.xlsx"
        k.sheets(path, [("Sheet1", "|".join(HEADERS), rows,
                         [52, 21, 26, 26, 26, 26, 15, 18, 20, 15, 48])])
        with path.open("rb") as stream:
            book = k.load_workbook(stream)
            actual = [list(row) for row in book.active.values]
            k.need(actual == [HEADERS, *rows], "Excel 回讀不同")
            book.close()
        data = path.read_bytes()
        k.need(len(data) <= 15000000, "超過 15 MB，請分批")
        with output.open("xb") as target:
            target.write(data)


def compare(bank, observed):
    expected = list(questions(bank))
    k.need(isinstance(observed, list), "教師端讀回須為陣列")
    differences = []
    if len(observed) != len(expected):
        differences.append(f"題數 {len(observed)} / {len(expected)}")
    for i, (row, actual) in enumerate(zip(expected, observed), 1):
        k.need(isinstance(actual, dict), f"Q{i} 讀回格式錯誤")
        for key, value in zip(FIELDS, row):
            if json.dumps(actual.get(key)) != json.dumps(value):
                differences.append(f"Q{i} {key}")
    return differences


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    build = commands.add_parser("export")
    build.add_argument("bank")
    build.add_argument("xlsx", type=Path)
    check = commands.add_parser("compare")
    check.add_argument("bank")
    check.add_argument("observed")
    check.add_argument("report", type=Path)
    args = parser.parse_args()
    bank = k.read(args.bank)
    if args.action == "export":
        export(bank, args.xlsx)
        print(len(bank), "題 Excel 回讀通過，待教師端試匯入", k.sha(bank))
        return 0
    observed = k.read(args.observed)
    errors = compare(bank, observed)
    k.write(args.report, dict(time=k.now(), source=k.sha(bank), readback=k.sha(observed),
                              expected=len(bank), observed=len(observed), errors=errors,
                              scope="輸入的教師端讀回資料比對，未驗證學生端判分"))
    print(len(observed), errors)
    return int(bool(errors))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        raise SystemExit(f"停止：{error}")
