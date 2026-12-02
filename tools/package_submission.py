"""Create the submission archive ClassID_GroupID_StudentID.zip.

The archive has exactly the layout required by the assignment:

    ClassID_GroupID_StudentID/
    ├── README.md
    ├── report.pdf                 (copied from report/report.pdf)
    ├── source/
    ├── database/  (schema.sql, seed-data.sql, init/00-create-roles.sql)
    ├── tests/
    ├── evidence/
    ├── contribution/  (member-a.pdf, member-b.pdf, member-c.pdf)
    ├── demo-video-link.txt
    ├── docker-compose.yml         (needed to run the system, see README)
    └── .env.example               (template for the git-ignored .env)

Working files (report sources, report builders, the assignment PDF, the demo
script, contribution .md sources), secrets (.env), the git repository and
caches are not included.

Usage (from the project folder):
    python tools/package_submission.py --student-id 523H0040            # dist/<name>.zip
    python tools/package_submission.py --student-id 523H0040 --folder   # dist/<name>/ (zip it yourself)
Class and group ids are read from docs/group.json (or --class-id / --group-id).
"""
import argparse
import json
import pathlib
import shutil
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

# archive path -> source path (files)
FILES = {
    "README.md": "README.md",
    "report.pdf": "report/report.pdf",
    "database/schema.sql": "database/schema.sql",
    "database/seed-data.sql": "database/seed-data.sql",
    "database/init/00-create-roles.sql": "database/init/00-create-roles.sql",
    "contribution/member-a.pdf": "contribution/member-a.pdf",
    "contribution/member-b.pdf": "contribution/member-b.pdf",
    "contribution/member-c.pdf": "contribution/member-c.pdf",
    "demo-video-link.txt": "demo-video-link.txt",
    "docker-compose.yml": "docker-compose.yml",
    ".env.example": ".env.example",
}
DIRS = ["source", "tests", "evidence"]                 # copied recursively
SKIP_DIRS = {"__pycache__", ".pytest_cache", "results", ".venv", "venv"}
SKIP_SUFFIXES = {".pyc"}


def dir_files(name):
    for p in sorted((ROOT / name).rglob("*")):
        rel = p.relative_to(ROOT)
        if p.is_file() and not SKIP_DIRS.intersection(rel.parts) and p.suffix not in SKIP_SUFFIXES \
                and p.name != ".env":
            yield rel.as_posix(), p


def main():
    group = json.loads((ROOT / "docs" / "group.json").read_text(encoding="utf-8"))
    ap = argparse.ArgumentParser()
    ap.add_argument("--class-id", default=group.get("class_id"))
    ap.add_argument("--group-id", default=group.get("group_id"))
    ap.add_argument("--student-id", required=True, help="student id of the submitting member")
    ap.add_argument("--folder", action="store_true", help="create the folder dist/<name>/ instead of a .zip")
    args = ap.parse_args()
    for value, label in ((args.class_id, "class id"), (args.group_id, "group id")):
        if not value or value.startswith("<"):
            raise SystemExit(f"Set the {label} in docs/group.json or pass it on the command line.")

    missing = [src for src in FILES.values() if not (ROOT / src).is_file()]
    missing += [d for d in DIRS if not (ROOT / d).is_dir()]
    if missing:
        raise SystemExit(f"Missing required items: {missing}")
    link = (ROOT / "demo-video-link.txt").read_text(encoding="utf-8")
    if "<paste" in link:
        print("WARNING: demo-video-link.txt still contains the placeholder - paste the video link first.")

    entries = [(arc, ROOT / src) for arc, src in FILES.items()]
    for d in DIRS:
        entries += list(dir_files(d))

    name = f"{args.class_id}_{args.group_id}_{args.student_id}"
    if args.folder:
        out = ROOT / "dist" / name
        # always a fresh copy of the current files; the folder itself is kept (it may be open in Explorer)
        for child in (out.iterdir() if out.exists() else []):
            shutil.rmtree(child) if child.is_dir() else child.unlink()
        for arc, path in entries:
            target = out / arc
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        print(f"{len(entries)} files -> {out.relative_to(ROOT)}/")
        return
    out = ROOT / "dist" / f"{name}.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for arc, path in entries:
            zf.write(path, f"{name}/{arc}")
    print(f"{len(entries)} files -> {out.relative_to(ROOT)} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
