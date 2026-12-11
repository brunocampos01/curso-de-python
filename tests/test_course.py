import json
import subprocess
import sys
from pathlib import Path

import nbformat
import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/course.py"
FIRST = "01-basico/01-introducao/01-example"
SECOND = "01-basico/01-introducao/02-example"
THIRD = "02-avancado/02-criacionais/example/01-third"
RAW = "https://raw.githubusercontent.com/brunocampos01/curso-de-python/main"


def notebook(tree, language, slug, title, contents="", code="print(1)", tags=()):
    path = tree / language / (slug + ".ipynb")
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_markdown_cell(f"# {title}\n\n{contents}"),
        nbformat.v4.new_code_cell(
            code, metadata={"tags": list(tags)},
            outputs=[nbformat.v4.new_output("stream", name="stdout", text="saved-output\n")],
        ),
    ])
    nbformat.write(doc, path)
    subprocess.run([sys.executable, "-m", "nbstripout", "--keep-output", str(path)], check=True)
    return path


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), *map(str, args)],
                          cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


def build(tree, site, *languages):
    args = ["build", "--content", tree, "--output", site]
    if languages:
        args.extend(["--languages", *languages])
    result = run(*args)
    return result, json.loads((site / "course-report.json").read_text(encoding="utf-8"))


def page(site, slug):
    return (site / slug / "index.html").read_text(encoding="utf-8")


def test_multilingual_course(tmp_path):
    tree, site = tmp_path / "content", tmp_path / "site"
    first = notebook(tree, "pt-BR", FIRST, "Primeira aula", "[Próxima](02-example.ipynb)",
                     "raise RuntimeError('never executed by the build')")
    second = notebook(tree, "pt-BR", SECOND, "Segunda aula")
    notebook(tree, "pt-BR", THIRD, "Terceira aula")
    current = notebook(tree, "en", FIRST, "First lesson")
    outdated = notebook(tree, "en", SECOND, "Second lesson")
    assert run("stamp", first, current).returncode == 0
    assert run("stamp", second, outdated).returncode == 0
    contents = nbformat.read(first, as_version=4)
    contents.cells[-1].outputs[0].text = "different saved-output\n"
    nbformat.write(contents, first)
    contents = nbformat.read(second, as_version=4)
    contents.cells[-1].source = "print(2)"
    nbformat.write(contents, second)

    result, problems = build(tree, site, "pt-BR", "en", "es-419")
    assert result.returncode == 0, result.stdout + result.stderr
    assert [(p["code"], p["path"], p["severity"]) for p in problems] == [
        ("outdated-translation", SECOND + ".ipynb", "info"),
    ]
    original = page(site, FIRST)
    translated = page(site, f"en/{FIRST}")
    fallback = page(site, f"en/{THIRD}")
    spanish = page(site, f"es/{FIRST}")
    assert 'lang="pt-BR"' in original
    assert 'lang="en"' in translated
    assert 'lang="es-419"' in spanish
    assert "saved-output" in original
    assert original.index("Primeira aula</span>") < original.index("Segunda aula</span>")
    assert f"/curso-de-python/{SECOND}/" in original
    assert "First lesson" in translated
    assert "translation may be outdated" not in translated
    assert "translation may be outdated" in page(site, f"en/{SECOND}")
    assert "reading the original in Portuguese" in fallback
    assert "todavía no se ha traducido" in spanish
    assert f"/curso-de-python/en/{FIRST}/" in original
    assert f"/curso-de-python/es/{THIRD}/" in fallback
    assert f"/blob/main/course/pt-BR/{THIRD}.ipynb" in fallback
    assert f"/blob/main/course/en/{FIRST}.ipynb" in translated
    assert f"/blob/main/course/pt-BR/{FIRST}.ipynb" in original
    assert not any("fonts.googleapis.com" in css.read_text(encoding="utf-8")
                   for css in site.rglob("*.css"))


def test_problem_report(tmp_path):
    tree, site = tmp_path / "content", tmp_path / "site"
    bad_path = "01-basico/01-introducao/Bad_Slug"
    assets = "\n\n".join([
        "[Missing lesson](no-lesson.ipynb)",
        "[Missing companion](example.csv)",
        "![External](https://example.org/image.png)",
        f"![Missing]({RAW}/course/pt-BR/no-image.png)",
    ])
    notebook(tree, "pt-BR", FIRST, "Tagged SyntaxError", code="if", tags=["raises-exception"])
    broken = notebook(tree, "pt-BR", bad_path, "Broken", assets, "if")
    contents = nbformat.read(broken, as_version=4)
    contents.cells[-1].execution_count = 3
    nbformat.write(contents, broken)
    notebook(tree, "en", FIRST, "Missing stamp")
    result, problems = build(tree, site, "pt-BR", "en")
    assert result.returncode == 1
    assert {(p["code"], p["path"]) for p in problems} == {
        *((code, bad_path + ".ipynb") for code in (
            "bad-slug", "broken-lesson-link", "compile", "external-image",
            "missing-companion", "missing-image", "unnormalized",
        )),
        ("missing-hash", FIRST + ".ipynb"),
    }


@pytest.mark.slow
def test_real_course(tmp_path):
    tree, site = ROOT / "course", tmp_path / "site"
    result, problems = build(tree, site)
    assert result.returncode == 0, result.stdout + result.stderr
    assert not problems
    for original in (tree / "pt-BR").rglob("*.ipynb"):
        path = original.relative_to(tree / "pt-BR").with_suffix("")
        assert (site / path / "index.html").is_file()
    assert not (site / "en").exists()
    assert not (site / "es").exists()


def test_tracking_dry_run(tmp_path):
    script = ROOT / "tools/track_translations.py"
    report = tmp_path / "course-report.json"
    report.write_text(json.dumps([
        {"code": "outdated-translation", "language": "en", "path": FIRST + ".ipynb"},
    ]), encoding="utf-8")
    command = [sys.executable, "-X", "utf8", str(script), str(report)]
    current = subprocess.check_output(command, text=True, encoding="utf-8")
    assert f"/blob/main/course/en/{FIRST}.ipynb" in current
    assert f"/blob/main/course/pt-BR/{FIRST}.ipynb" in current
    report.write_text("[]", encoding="utf-8")
    assert "Close the tracking issue" in subprocess.check_output(command, text=True, encoding="utf-8")
