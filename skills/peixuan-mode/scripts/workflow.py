"""Render checklists and keep a private, resumable task journal. No network calls."""
import argparse
import csv
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import io
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / 'references' / 'workflows.md'
FIELDS = ('ts', 'phase', 'decision', 'why', 'evidence', 'result')
DEFAULT = Path.home() / '.codex' / 'peixuan-runs'


def templates():
    result = {}
    for line in SOURCE.read_text(encoding='utf-8').splitlines():
        if line.startswith('## '):
            key = line.split()[1]
            if key in result:
                raise ValueError('duplicate profile')
            result[key] = []
        elif line.startswith('- [ ] '):
            result[key].append(line)
    if not result or not all(result.values()):
        raise ValueError('empty template')
    return result


def plan(names):
    groups = templates()
    if len(names) != len(set(names)) or any(n not in groups for n in names):
        raise ValueError('unknown or duplicate profile')
    return '\n\n'.join('## ' + name + '\n\n' + '\n'.join(groups[name]) for name in names) + '\n'


def safe(text):
    text = ' '.join(text.split())
    if not text or '\x00' in text:
        raise ValueError('empty or invalid field')
    if re.search(r'(?i)(?:bearer\s+\S+|(?:password|token|api[_-]?key|secret)\s*[=:]\s*\S+|gh[pousr]_[a-z0-9]{12,}|sk-[a-z0-9_-]{14,}|https?://[^/\s]+:[^/\s]+@)', text):
        raise ValueError('redact sensitive values before recording')
    return "'" + text if text.startswith(('=', '+', '-', '@')) else text


def directory(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError('use a real directory')
    info = path.stat()
    if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError('a private directory owned by this user is required')


def check_file(p):
    if p.is_symlink() or not p.is_file() or p.stat().st_nlink != 1:
        raise ValueError('expected an unlinked regular file')
    if p.stat().st_uid != os.getuid() or p.stat().st_mode & 0o077:
        raise ValueError('private file required')


@contextmanager
def locked(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def replace(path, text):
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, encoding='utf-8', delete=False) as stream:
            temp = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


def row(fields):
    buf = io.StringIO()
    csv.writer(buf, delimiter='\t', lineterminator='\n').writerow(fields)
    return buf.getvalue()


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=DEFAULT)
    sub = parser.add_subparsers(dest='action', required=True)
    for op in ('list', 'plan', 'start', 'status', 'tick', 'add', 'log', 'check'):
        item = sub.add_parser(op)
        if op not in ('list', 'plan'):
            item.add_argument('run')
        if op in ('plan', 'start'):
            item.add_argument('profiles', nargs='+')
        if op == 'start':
            item.add_argument('--goal', required=True)
        if op == 'tick':
            item.add_argument('numbers', type=int, nargs='+')
        if op == 'add':
            item.add_argument('step')
        if op == 'log':
            for field in FIELDS[1:]:
                item.add_argument(field)
    args = parser.parse_args()
    op = args.action
    if op == 'list':
        print(' '.join(templates()))
        return 0
    if op == 'plan':
        print(plan(args.profiles), end='')
        return 0
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,91}', args.run):
        raise ValueError('invalid run identifier')
    root = args.root.expanduser().absolute()
    if any(p.is_symlink() for p in (root, *root.parents) if p not in (Path('/tmp'), Path('/var'), Path('/etc'))):
        raise ValueError('no symlink in the journal root')
    folder = root / args.run
    todo = folder / 'TODO.md'
    log = folder / 'decisions.tsv'
    if op == 'start':
        content = '# ' + safe(args.goal) + '\n\n' + plan(args.profiles)
        root.mkdir(parents=True, mode=0o700, exist_ok=True)
        directory(root)
        folder.mkdir(mode=0o700)
        replace(log, row(FIELDS))
        replace(todo, content)
    directory(root)
    directory(folder)
    with locked(folder):
        check_file(todo)
        check_file(log)
        text = todo.read_text(encoding='utf-8')
        lines = text.splitlines()
        ids = [i for i, line in enumerate(lines) if line.startswith(('- [ ] ', '- [x] '))]
        if not ids:
            raise ValueError('no checklist items')
        if op == 'tick':
            if any(n < 1 or n > len(ids) for n in args.numbers):
                raise ValueError('item out of range')
            for n in args.numbers:
                i = ids[n - 1]
                lines[i] = lines[i].replace('- [ ] ', '- [x] ', 1)
            replace(todo, '\n'.join(lines) + '\n')
        if op == 'add':
            step = safe(args.step)
            if step not in [lines[i][6:] for i in ids]:
                replace(todo, text.rstrip() + '\n- [ ] ' + step + '\n')
        if op == 'log':
            record = [datetime.now(timezone.utc).isoformat(timespec='seconds')]
            record.extend(safe(getattr(args, key)) for key in FIELDS[1:])
            with log.open('a', encoding='utf-8', newline='') as stream:
                stream.write(row(record))
                stream.flush()
                os.fsync(stream.fileno())
        if op == 'check':
            with log.open(encoding='utf-8', newline='') as f:
                rows = list(csv.reader(f, delimiter='\t', strict=True))
            if not rows or tuple(rows[0]) != FIELDS or any(len(r) != len(FIELDS) or not all(r) for r in rows[1:]):
                raise ValueError('invalid journal')
            pending = sum(lines[i].startswith('- [ ] ') for i in ids)
            print(f'items={len(ids)} pending={pending} decisions={len(rows)-1}')
            return int(pending > 0 or ('## continuous\n' in text and len(rows) < 2))
        if op == 'status':
            for n, i in enumerate(ids, 1):
                print(n, lines[i])
            print(log)
        elif op == 'start':
            print(todo)
            print(content, end='')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit('workflow: ' + str(exc))
