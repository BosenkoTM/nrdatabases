# -*- coding: utf-8 -*-
"""Генерация блокнотов лабораторных работ (labs/) и решений преподавателя (teacher/)
из приложений А–Р учебника (Markdown): 14 лабораторных работ. Запуск: python3 tools/build_notebooks.py <путь к 11_ch11.md>"""
import hashlib, json, os, re, sys
import nbformat as nbf

SRC = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/book/src/11_ch11.md"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "teacher"))   # материалы решений хранятся в teacher/
try:
    from teacher_content import TEACHER
except ImportError:
    TEACHER = {}

NAMES = {"А": "lab01_project_design", "Б": "lab02_stand", "В": "lab03_object_relational", "Г": "lab04_document_db",
         "Д": "lab05_document_aggregation_backup", "Е": "lab06_key_value", "Ж": "lab07_column_streaming",
         "И": "lab08_graph_db", "К": "lab09_search", "Л": "lab10_backup_recovery", "М": "lab11_replication_monitoring",
         "Н": "lab12_hardening", "П": "lab13_audit", "Р": "lab14_final"}
NUM = {k: i for i, k in enumerate(NAMES, 1)}
BOOK_FIG = "/home/claude/book"          # каталог учебника с рисунками (figures/screens/...)

PG = "docker exec -i edu-postgres psql -U dba_admin -d practice_db -v ON_ERROR_STOP=0 <<'SQL'\n{code}\nSQL"
MONGO = ("docker exec -i edu-mongodb mongosh --quiet "
         "\"mongodb://dba_admin:ChangeMe_Mongo2027!@127.0.0.1:27017/practice_doc?authSource=admin&directConnection=true\" <<'JS' 2>&1 \\\n  | grep -v -E \"^\\s+'[0-9]+': ObjectId\" | sed -E 's/^(rs0 \\[direct: [a-z]+\\] [a-z_]+> )+//; s/^(\\| )+//'\n{code}\nJS")
NEO = "docker exec -i edu-neo4j cypher-shell -u neo4j -p 'ChangeMe_Neo2027!' <<'CYPHER'\n{code}\nCYPHER"

SETUP = '''# Подготовка окружения блокнота: каталог стенда ~/nrdb_stand -> stand/ репозитория
import pathlib, os
REPO = pathlib.Path.cwd().resolve().parent
STAND = pathlib.Path.home() / "nrdb_stand"
if not STAND.exists():
    STAND.symlink_to(REPO / "stand")
%cd ~/nrdb_stand
print("Каталог стенда:", os.getcwd())'''

CHECK = '''%%bash
# Проверка, что основной стенд запущен (если нет — выполните ./init.sh в каталоге stand)
docker compose ps --format "table {{.Name}}\\t{{.Status}}"'''

INTERACTIVE = re.compile(r"^\s*docker exec -it (\S+) (psql|mongosh|cqlsh|cypher-shell|clickhouse-client|redis-cli)\b(?!.*(<<|--eval|-c |-e |\|))")


def bash_cell(code):
    out = []
    for ln in code.split("\n"):
        if INTERACTIVE.match(ln) and not ln.rstrip().endswith("\\"):
            out.append("# Интерактивный сеанс (выполняется в терминале): " + ln.strip())
        else:
            out.append(ln.replace("docker exec -it ", "docker exec -i "))
    # в %%bash сценарий передаётся через stdin: команды, читающие stdin, «съедают» остаток ячейки
    fixed, cont = [], False
    for ln in out:
        is_cmd = re.search(r"docker compose (exec|run)\b", ln) is not None
        if is_cmd and "<" not in ln:
            ln = re.sub(r"docker compose exec (?!-T)", "docker compose exec -T ", ln)
            cont = True
        if cont and not ln.rstrip().endswith("\\"):
            if "|" in ln:
                ln = re.sub(r"(docker compose (?:exec|run)[^|]*?)(\s*\|)", r"\1 </dev/null\2", ln, count=1)
            elif "||" not in ln:
                ln = ln.rstrip() + " </dev/null"
            else:
                ln = ln.replace(" ||", " </dev/null ||", 1)
            cont = False
        fixed.append(ln)
    return "%%bash\n" + "\n".join(fixed).strip("\n")


def split_labs(text):
    parts = re.split(r"^## (Приложение ([А-Я]))\. ", text, flags=re.M)
    labs = []
    for i in range(1, len(parts), 3):
        letter, body = parts[i + 1], parts[i + 2]
        if letter in NAMES:
            body = re.split(r"^---\s*$", body, flags=re.M)
            labs.append((letter, "\n---\n".join(body).rstrip("-\n ")))
    return labs


def blocks(body):
    """Разбить текст ЛР на markdown-фрагменты и блоки кода (с учётом отступа в списках)."""
    L = body.split("\n")
    res, md, i = [], [], 0
    while i < len(L):
        st = L[i].strip()
        if st.startswith("```"):
            ind = len(L[i]) - len(L[i].lstrip())
            lang = st[3:].strip()
            j, buf = i + 1, []
            while j < len(L) and not L[j].strip().startswith("```"):
                ln = L[j]
                buf.append(ln[ind:] if ln[:ind].strip() == "" else ln)
                j += 1
            if md:
                res.append(("md", "\n".join(md).strip("\n"))); md = []
            res.append((lang or "text", "\n".join(buf)))
            i = j + 1
            continue
        md.append(L[i]); i += 1
    if md:
        res.append(("md", "\n".join(md).strip("\n")))
    return [b for b in res if b[1].strip()]


def md_fix(s, teacher=False):
    s = re.sub(r"^(#{2,6}) ", lambda m: "#" * (len(m.group(1)) - 1) + " ", s, flags=re.M)

    def img(m):
        src = os.path.join(BOOK_FIG, m.group(2))
        name = os.path.basename(m.group(2))
        dst = os.path.join(REPO, "labs", "img", name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(src):
            import shutil
            shutil.copy(src, dst)
        cap = re.sub(r"^Рисунок ([А-Я])\.(\d+) — ", r"Рис. \1.\2. ", m.group(1))
        return f"![{cap}]({'../labs/' if teacher else ''}img/{name})\n\n*{cap}*"
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+\.png)\)", img, s)
    # значок рубрики (раздел «Условные обозначения» учебника)
    icon = f'<img src="{"../labs/" if teacher else ""}img/icons/employer.png" width="22" alt=""> '
    return s.replace("> **Требования работодателей и отечественных", "> " + icon + "**Требования работодателей и отечественных")


def build(letter, body, teacher=False):
    title = body.split("\n")[0].strip()
    rest = "\n".join(body.split("\n")[1:])
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.metadata["language_info"] = {"name": "python"}
    C = nb.cells
    head = f"# {title}\n\n*Учебник «Нереляционные базы данных» (СПО), приложение {letter}.*"
    if letter == "А":
        head += ("\n\n> Работа выполняется без учебного стенда. Проектную записку оформите в отдельном блокноте "
                 "`labs/lab01_design.ipynb`; заготовки разделов записки и диаграмм — в каталоге `labs/lab01/`. "
                 "Образец приёмов работы с данными сквозного примера — демонстрационная база данных (каталог `demo/`).")
    if teacher:
        head += ("\n\n> **Решение для преподавателя.** Блокнот выполнен на эталонном стенде: под ячейками сохранены "
                 "фактические выводы команд. Ниже приведены ответы на контрольные вопросы, типичные ошибки и "
                 "указания по оценке. **Не выдавать студентам.**")
    else:
        head += ("\n\n> Выполняйте ячейки сверху вниз. Ячейки с `%%bash` запускают команды на хосте, где работает "
                 "стенд (каталог `~/nrdb_stand`). Ответы на контрольные вопросы впишите в отведённые ячейки, "
                 "скриншоты вставьте в ячейку отчёта.")
    C.append(nbf.v4.new_markdown_cell(head))
    if letter != "А":
        C.append(nbf.v4.new_code_cell(SETUP))
    if letter not in ("А", "Б"):
        C.append(nbf.v4.new_code_cell(CHECK))
    T = TEACHER.get(letter, {})
    for kind, s in blocks(rest):
        if kind == "md":
            s = md_fix(s, teacher)
            # контрольные вопросы: ячейка ответов
            if "## 4. Контрольные вопросы" in s:
                pre, q = s.split("## 4. Контрольные вопросы", 1)
                if pre.strip():
                    emit_md(C, pre, T, teacher)
                qtext = "## 4. Контрольные вопросы" + q
                # критерии оценки могут идти в том же фрагменте
                crit = ""
                if "## 5. Критерии оценки" in qtext:
                    qtext, crit = qtext.split("## 5. Критерии оценки", 1)
                    crit = "## 5. Критерии оценки" + crit
                C.append(nbf.v4.new_markdown_cell(qtext.strip()))
                n = len(re.findall(r"^\d+\.\s", qtext, re.M))
                if teacher and T.get("answers"):
                    ans = "\n\n".join(f"**{k}.** {a}" for k, a in enumerate(T["answers"], 1))
                    C.append(nbf.v4.new_markdown_cell("### Эталонные ответы\n\n" + ans))
                else:
                    C.append(nbf.v4.new_markdown_cell("### Ответы\n\n" + "\n\n".join(f"**{k}.** _ваш ответ_" for k in range(1, n + 1))))
                if crit:
                    C.append(nbf.v4.new_markdown_cell(crit.strip()))
                continue
            emit_md(C, s, T, teacher)
            continue
        if kind in ("bash", "sh", "shell"):
            code = bash_cell(s)
        elif kind == "sql":
            code = "%%bash\n" + PG.format(code=s.strip())
        elif kind == "javascript":
            code = "%%bash\n" + MONGO.format(code=s.strip())
        elif kind == "cypher":
            code = "%%bash\n" + NEO.format(code=s.strip())
        elif kind == "python":
            code = s.strip()
        else:   # yaml, text, json, ini — показываем как фрагмент
            C.append(nbf.v4.new_markdown_cell(f"```{kind}\n{s.rstrip()}\n```"))
            continue
        # дополнительные ячейки для конкретных ЛР (до кода шага)
        for key, extra in T.get("before", {}).items():
            if key in s and not teacher_only_skip(extra, teacher):
                for e in extra["cells"]:
                    C.append(nbf.v4.new_code_cell(e) if e.startswith(("%%", "%cd", "import")) else nbf.v4.new_markdown_cell(e))
        C.append(nbf.v4.new_code_cell(code))
        m = re.search(r"^\s*(?:mkdir -p (~/\S+) && )?cd (~/[\w./-]+)\s*$", s, re.M)
        if m and "nrdb_stand" not in m.group(2):
            C.append(nbf.v4.new_code_cell(f"%cd {m.group(2)}"))
    if teacher:
        for sec in ("mistakes", "grading"):
            if T.get(sec):
                ttl = {"mistakes": "Типичные ошибки студентов и их диагностика", "grading": "Указания по проверке"}[sec]
                C.append(nbf.v4.new_markdown_cell(f"## {ttl}\n\n" + "\n".join(f"- {x}" for x in T[sec])))
        if T.get("extra_md"):
            C.append(nbf.v4.new_markdown_cell(T["extra_md"]))
    return nb


def emit_md(C, s, T, teacher):
    for piece in re.split(r"(?m)^(?=### Шаг |### Дополнительное задание|## 3\. Обязательные)", s):
        if not piece.strip():
            continue
        C.append(nbf.v4.new_markdown_cell(piece.strip()))
        if "## 3. Обязательные снимки экрана" in piece and not teacher:
            C.append(nbf.v4.new_markdown_cell("### Отчёт: снимки экрана\n\n_Перетащите изображения в эту ячейку "
                                              "(режим редактирования Markdown) и подпишите их номерами из списка выше._"))
        for key, extra in T.get("after_md", {}).items():
            if key in piece and not teacher_only_skip(extra, teacher):
                for e in extra["cells"]:
                    C.append(nbf.v4.new_code_cell(e) if e.startswith(("%%", "%cd", "import")) else nbf.v4.new_markdown_cell(e))


def keep_outputs(nb, path):
    """Перенести выводы эталонного прогона в ячейки, код которых не изменился; вернуть число ячеек без вывода."""
    if not os.path.exists(path):
        return
    old, prev = {}, nbf.read(path, as_version=4)
    nb.metadata = prev.metadata
    for c in prev.cells:
        if c.cell_type == "code":
            old.setdefault(c.source, []).append(c)
    changed = 0
    for c in nb.cells:
        if c.cell_type != "code":
            continue
        if old.get(c.source):
            o = old[c.source].pop(0)
            c.outputs, c.execution_count, c.metadata = o.outputs, o.execution_count, o.metadata
        else:
            changed += 1
    if changed:
        print(f"   {os.path.basename(path)}: изменённых ячеек кода — {changed}, выполните tools/run_teacher.py")


def keep_ids(nb, path):
    """Сохранить идентификаторы ячеек, чтобы git показывал только содержательные изменения."""
    old = {}
    if os.path.exists(path):
        for c in nbf.read(path, as_version=4).cells:
            old.setdefault((c.cell_type, c.source), []).append(c.id)
    for i, c in enumerate(nb.cells):
        ids = old.get((c.cell_type, c.source))
        c.id = ids.pop(0) if ids else hashlib.sha1(f"{i}|{c.source}".encode()).hexdigest()[:8]


def write(nb, path):
    keep_ids(nb, path)
    nbf.write(nb, path)


def teacher_only_skip(extra, teacher):
    return (extra.get("teacher_only") and not teacher) or (extra.get("student_only") and teacher)


def build_generator(teacher=False):
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    C = nb.cells
    C.append(nbf.v4.new_markdown_cell(
        "# Генератор индивидуальных вариантов данных\n\n*Учебник «Нереляционные базы данных» (СПО), общие указания к лабораторным работам, п. 3.*\n\n"
        "Выполните блокнот **один раз перед лабораторной работой 1**: раздел карточки «Проектные параметры» используется в ЛР 1, наборы данных — в ЛР 3–14. Укажите учебный год, код своей группы и свой номер "
        "в списке группы. Генератор сформирует в каталоге `stand/variant/` наборы данных для всех СУБД стенда и карточку "
        "варианта `variant.md`. Одинаковые параметры всегда дают одинаковые данные, поэтому преподаватель может "
        "воспроизвести ваш вариант; ход лабораторных работ у всех одинаков, а таблицы, объёмы и результаты различаются.\n\n"
        "Карточку варианта приложите к отчёту по каждой лабораторной работе."))
    C.append(nbf.v4.new_code_cell(
        "# Параметры варианта (заполните)\nУЧЕБНЫЙ_ГОД = \"2026/2027\"     # например: 2026/2027\n"
        "ГРУППА = \"ИСП-31\"              # код группы по расписанию\nНОМЕР_ПО_СПИСКУ = 1             # номер обучающегося в журнале группы"))
    C.append(nbf.v4.new_code_cell(
        "import sys, pathlib, json\nfrom IPython.display import Markdown, display\n"
        "REPO = pathlib.Path.cwd().resolve().parent\nsys.path.insert(0, str(REPO / \"tools\"))\n"
        "from variant_gen import generate, seed_of\n\n"
        "OUT = REPO / \"stand\" / \"variant\"\n"
        "p = generate(УЧЕБНЫЙ_ГОД, ГРУППА, НОМЕР_ПО_СПИСКУ, str(OUT))\n"
        "print(\"Зерно генератора:\", p[\"зерно\"])\nprint(\"Файлы варианта:\", sorted(x.name for x in OUT.iterdir()))\n"
        "display(Markdown((OUT / \"variant.md\").read_text(encoding=\"utf-8\")))"))
    C.append(nbf.v4.new_markdown_cell(
        "## Загрузка данных в СУБД стенда\n\nДанные загружаются на шагах лабораторных работ командой "
        "`./load_variant.sh <набор>` в каталоге `stand` (листинг 0.3 учебника):\n\n"
        "| Набор | Лабораторная работа |\n|---|---|\n| `pg` | 3 |\n| `mongo` | 4 (используется в 5, 10, 14) |\n| `redis` | 6 |\n"
        "| `cassandra`, `kafka` | 7 |\n| `neo4j` | 8 |\n| `opensearch` | 9 |\n| `audit` | 13 |\n\n"
        "Демонстрационная база данных (одинакова у всех, команда `./load_demo.sh`) загружается отдельно в базы `demo_*` "
        "и данные варианта не затрагивает."))
    if teacher:
        C.append(nbf.v4.new_markdown_cell(
            "## Проверка варианта обучающегося (для преподавателя)\n\nСформируйте вариант обучающегося во временный "
            "каталог и сравните контрольные значения карточки с отчётом: число строк и документов, долю навыка Docker, "
            "число утверждённых отчётов, параметры учебного инцидента ЛР 13. Совпадение зерна подтверждает, что "
            "обучающийся работал со своими данными."))
        C.append(nbf.v4.new_code_cell(
            "import tempfile\nCHECK_GROUP, CHECK_NUM = \"ИСП-31\", 2      # группа и номер проверяемого обучающегося\n"
            "tmp = tempfile.mkdtemp()\nq = generate(УЧЕБНЫЙ_ГОД, CHECK_GROUP, CHECK_NUM, tmp)\n"
            "print(json.dumps({k: q[k] for k in ('зерно', 'n_students', 'students_with_docker', 'n_reports', 'reports_approved', "
            "'attendance_rows', 'graph_students', 'incident', 'project')}, ensure_ascii=False, indent=1))"))
    return nb


if __name__ == "__main__":
    write(build_generator(False), os.path.join(REPO, "labs", "lab00_variant_generator.ipynb"))
    gen, gpath = build_generator(True), os.path.join(REPO, "teacher", "lab00_variant_generator_solution.ipynb")
    keep_outputs(gen, gpath)
    write(gen, gpath)
    text = open(SRC).read()
    for letter, body in split_labs(text):
        name = NAMES[letter]
        write(build(letter, body, False), os.path.join(REPO, "labs", name + ".ipynb"))
        sol, spath = build(letter, body, True), os.path.join(REPO, "teacher", name + "_solution.ipynb")
        keep_outputs(sol, spath)
        write(sol, spath)
        print("ok", name)
