"""Versioned, offline Winter Cafe backups. Python 3.11+. See ASSET_MANAGEMENT.md."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import sys
import uuid
import zipfile

sys.dont_write_bytecode = True
FORMAT = 'winter-cafe-preservation/1'
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ZIP, INDEX, GUIDE, TOOL = 'assets.zip', 'manifest.json', 'ASSET_MANAGEMENT.md', 'preserve.py'
COMPONENTS = (ZIP, INDEX, GUIDE, TOOL)
RECEIPT = 'SHA256SUMS.txt'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def new_file(path, data):
    with path.open('xb') as f:
        f.write(data)


def canonical(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode()


def validate_path(name):
    require(isinstance(name, str) and name and not re.search(r'[\x00-\x1f\\:*?"<>|]', name),
            f'Unsafe path {name!r}')
    for part in name.split('/'):
        reserved = ntpath.isreserved(part) if hasattr(ntpath, 'isreserved') else PureWindowsPath(part).is_reserved()
        require(part and part.rstrip(' .') == part and part.lower() != '.git'
                and not reserved, f'Unsafe path {name!r}')


def records(manifest):
    require(manifest['format'] == FORMAT and manifest['files'], 'Unknown or empty manifest')
    expected, unique = {}, set()
    for record in manifest['files']:
        name = record['path']
        validate_path(name)
        require(name.casefold() not in unique, f'Duplicate path {name}')
        unique.add(name.casefold())
        require(re.fullmatch('[0-9a-f]{64}', record['sha256']) and
                isinstance(record['bytes'], int) and record['bytes'] >= 0, f'Bad record {name}')
        expected[name] = record
    return expected


def receipt(folder):
    data = {}
    for line in (folder / RECEIPT).read_text(encoding='ascii').splitlines():
        sha, name = line.split('  ', 1)
        require(name in COMPONENTS and name not in data and re.fullmatch('[0-9a-f]{64}', sha),
                'Invalid checksum receipt')
        data[name] = sha
    require(set(data) == set(COMPONENTS), 'Incomplete checksum receipt')
    return data


def index(folder, full=False, pinned=None):
    checksums = receipt(folder)
    for name in COMPONENTS if full else [INDEX]:
        path = folder / name
        require(path.is_file() and digest(path) == checksums[name], f'Checksum failed for {name}')
    if pinned:
        require(checksums[ZIP] == pinned.lower(), 'ZIP differs from separately recorded digest')
    data = (folder / INDEX).read_bytes()
    manifest = json.loads(data)
    records(manifest)
    return data, manifest


def check_archive(folder, data, output=None):
    """Never extract by ZIP pathname. Only create validated regular files with exclusive opens."""
    expected = records(json.loads(data))
    with zipfile.ZipFile(folder / ZIP) as archive:
        names = [i.filename for i in archive.infolist()]
        require(len(names) == len(expected) + 1 and
                set(names) == {INDEX} | {'project/' + name for name in expected},
                'Missing, duplicate or unexpected ZIP members')
        require(archive.getinfo(INDEX).file_size == len(data) and archive.read(INDEX) == data,
                'Embedded and standalone manifests differ')
        for name, item in expected.items():
            info = archive.getinfo('project/' + name)
            require(not stat.S_ISLNK(info.external_attr >> 16)
                    and info.file_size == item['bytes'], f'Invalid member {name}')
            with archive.open(info) as f:
                if output is None:
                    sha = hashlib.file_digest(f, 'sha256').hexdigest()
                else:
                    target = output / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    require(target.resolve().is_relative_to(output), f'Path escapes restore root {name}')
                    with target.open('xb') as dest:
                        shutil.copyfileobj(f, dest, 1024 * 1024)
                    sha = digest(target)
            require(sha == item['sha256'], f'File checksum failed for {name}')
    for name, member in ((GUIDE, GUIDE), (TOOL, 'scripts/preservation/preserve.py')):
        require(digest(folder / name) == expected[member]['sha256'], f'Bootstrap changed {name}')


def compare(manifest, root, missing_only=False):
    missing, changed = [], []
    for name, item in records(manifest).items():
        p = root / name
        if not p.resolve().is_relative_to(root) or not p.is_file():
            missing.append(name)
        elif not missing_only and (p.stat().st_size != item['bytes'] or digest(p) != item['sha256']):
            changed.append(name)
    return dict(checked=len(manifest['files']), missing=missing,
                changed=None if missing_only else changed)


def version(cmd):
    try:
        return subprocess.check_output(cmd, encoding='utf-8', errors='replace',
                                       stderr=subprocess.DEVNULL).splitlines()[0].strip()
    except (OSError, subprocess.CalledProcessError, IndexError):
        return None


def inspect(root, additional=()):
    from inventory import inventory
    inv = inventory(root, additional)
    tool = os.getenv('BLENDER_PATH') or shutil.which('blender')
    if not tool and os.name == 'nt':
        series = '.'.join(inv['blender'].split('.')[:2])
        tool = Path(os.environ['ProgramFiles']) / 'Blender Foundation' / ('Blender ' + series) / 'blender.exe'
    env = dict(python=sys.version.split()[0], blenderInstalled=version([tool, '--version']) if tool else None,
               node=version(['node', '--version']), npm=version(['npm.cmd' if os.name == 'nt' else 'npm', '--version']),
               git=version(['git', '--version']))
    return dict(format=FORMAT, capturedUTC=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                environment=env, **inv)


def create(root, out, label, additional=(), check_paths=None):
    require(not out.is_relative_to(root), 'Select local storage outside the project')
    for key in ('OneDrive', 'OneDriveConsumer', 'OneDriveCommercial'):
        if os.getenv(key):
            require(not out.is_relative_to(Path(os.environ[key]).resolve()),
                    'Create locally outside OneDrive first')
    require(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]{0,39}', label), 'Invalid milestone')
    manifest = inspect(root, additional)
    if check_paths:
        check_paths(manifest)
    require(not manifest['checks'], 'Preservation checks failed: ' + str(manifest['checks']))
    clock = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    tag = f"WinterCafe-{label}-{clock}-{manifest['git']['revision'][:8]}-{uuid.uuid4().hex[:6]}"
    manifest['package'] = tag
    data = canonical(manifest)
    entries = records(manifest)
    folder = out / tag
    folder.mkdir(parents=True, exist_ok=False)
    print('Building', folder, flush=True)
    new_file(folder / INDEX, data)
    new_file(folder / TOOL, (root / 'scripts/preservation/preserve.py').read_bytes())
    new_file(folder / GUIDE, (root / GUIDE).read_bytes())
    with zipfile.ZipFile(folder / ZIP, 'x', compression=zipfile.ZIP_STORED, allowZip64=True) as z:
        z.writestr(INDEX, data)
        for name in entries:
            z.write(root / name, 'project/' + name)
    check_archive(folder, data)
    # Never issue a completion receipt for a tree modified during the backup.
    from inventory import git, walk
    changes = compare(manifest, root)
    require(not changes['missing'] and not changes['changed'] and
            set(walk(root, additional)[0]) == set(entries) and
            git(root, 'rev-parse', 'HEAD') == manifest['git']['revision'],
            f'Source changed. Start a new snapshot: {changes}')
    sums = {part: digest(folder / part) for part in COMPONENTS}
    new_file(folder / RECEIPT, ''.join(f'{sha}  {name}\n' for name, sha in sums.items()).encode())
    print(json.dumps(dict(folder=str(folder), files=len(entries), bytes=(folder / ZIP).stat().st_size,
                          sha256=sums[ZIP], complete=True), indent=2))
    return folder


def restore(folder, dest, pinned=None, checkout=None):
    require(not dest.exists() and not dest.is_symlink(), 'Restore destination must not exist')
    dest = dest.resolve()
    require(not dest.is_relative_to(folder), 'Restore outside the preservation package')
    data, manifest = index(folder, full=True, pinned=pinned)
    if checkout:
        # Optional, only for a fresh clone from a local repository. No checkout or index edits at source.
        source = checkout.resolve(strict=True)
        require(source.is_dir(), 'Expected a local Git repository')
        revision = manifest['git']['revision']
        require(subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'],
                                       text=True).strip() == revision, 'Use a clone at the exact snapshot HEAD')
    dest.mkdir(parents=True, exist_ok=False)
    if checkout:
        subprocess.run(['git', 'clone', '--no-hardlinks', '--no-checkout', '--', str(source), str(dest)],
                       check=True)
        require(subprocess.check_output(['git', '-C', str(dest), 'rev-parse', 'HEAD'],
                                       text=True).strip() == revision, 'Clone HEAD differs from snapshot')
        subprocess.run(['git', '-C', str(dest), 'read-tree', 'HEAD'], check=True)
    check_archive(folder, data, output=dest)
    print(f"Restored and verified {len(manifest['files'])} files in {dest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    for action in ('inventory', 'create', 'verify', 'missing', 'compare', 'restore'):
        sub = commands.add_parser(action)
        if action in ('inventory', 'create', 'missing', 'compare'):
            sub.add_argument('--root', type=Path, required=not (HERE / 'inventory.py').is_file(), default=ROOT)
        if action == 'compare':
            sub.add_argument('--extras', action='store_true', help='Also list new in-scope paths (project tool only)')
        if action in ('inventory', 'create'):
            sub.add_argument('--out', type=Path, required=action == 'create',
                             help='New inventory JSON file or parent directory for versioned packages')
        else:
            sub.add_argument('package', type=Path, help='Directory containing assets.zip and SHA256SUMS.txt')
        if action in ('verify', 'restore'):
            sub.add_argument('--sha256', help='Trusted SHA-256 of assets.zip from a separate record')
        if action == 'create':
            sub.add_argument('--milestone', default='2B.3B')
        if action == 'restore':
            sub.add_argument('--to', required=True, type=Path, help='A new, nonexistent directory')
            sub.add_argument('--git-from', type=Path, help='Optional local Git clone at matching HEAD')
    args = parser.parse_args()
    if (args.action in ('inventory', 'create') or getattr(args, 'extras', False)) and not (HERE / 'inventory.py').is_file():
        parser.error('Use scripts/preservation/preserve.py in the project for inventory, create or --extras')
    if args.action == 'inventory':
        report = inspect(args.root.resolve())
        if args.out:
            new_file(args.out, canonical(report))
        print(json.dumps({k: report[k] for k in ('git', 'environment', 'storage', 'temporaryExcluded',
                                                  'skipped', 'checks')}, indent=2))
        return int(bool(report['checks']))
    if args.action == 'create':
        create(args.root.resolve(), args.out.resolve(), args.milestone)
    elif args.action == 'restore':
        restore(args.package.resolve(), args.to.absolute(), args.sha256, args.git_from)
    elif args.action == 'verify':
        data, manifest = index(args.package, True, args.sha256)
        check_archive(args.package, data)
        print(f"VERIFIED {manifest['package']}, {len(manifest['files'])} files, SHA-256 {receipt(args.package)[ZIP]}")
    else:
        _, manifest = index(args.package)
        report = compare(manifest, args.root.resolve(), args.action == 'missing')
        if getattr(args, 'extras', False):
            from inventory import walk
            report['extra'] = sorted(walk(args.root.resolve())[0].keys() - records(manifest).keys())
        print(json.dumps(report, indent=2))
        return int(bool(report['missing'] or report['changed'] or report.get('extra')))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, RuntimeError, zipfile.BadZipFile,
            subprocess.CalledProcessError) as error:
        sys.exit(f'FAILED: {error}')
