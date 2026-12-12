from pathlib import Path
import markdown

folder = Path(r"C:\NowPiano 3.2\docs")
source = folder / "CURRICULUM_MATRIX_10_YEARS.md"
target = folder / "CURRICULUM_MATRIX_10_YEARS_preview.html"

text = source.read_text(encoding="utf-8-sig")

body = markdown.markdown(
    text,
    extensions=["tables", "fenced_code", "toc", "sane_lists"]
)

css = """
body {
    font-family: Segoe UI, Arial, sans-serif;
    background: #f3f5f8;
    color: #263247;
    line-height: 1.75;
    margin: 0;
    padding: 30px 15px;
}
main {
    max-width: 1050px;
    margin: auto;
    background: white;
    padding: 45px;
    border-radius: 14px;
}
h1 { color: #183b63; border-bottom: 3px solid #3978b8; }
h2 { color: #245b8f; margin-top: 38px; border-bottom: 1px solid #ddd; }
h3 { color: #356c91; }
li { margin: 6px 0; }
@media(max-width:700px) {
    main { padding: 20px; }
}
"""

html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Учебная матрица NowPiano — 10 лет</title>
<style>{css}</style>
</head>
<body>
<main>
<h1>Учебная матрица NowPiano — 10 лет</h1>
{body}
</main>
</body>
</html>
"""

target.write_text(html, encoding="utf-8")

print("HTML СОЗДАН:", target)
print("РАЗМЕР:", target.stat().st_size)