"""Curate ignored artwork and compare snapshots by content, never by age."""
from fnmatch import fnmatchcase
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

from core import (child, digest, git, inventory, load, placeholder, require, safe,
                  save, validate_path)

MEDIA = inventory.MEDIA | set((
    '.wav .ogg .flac .aif .aiff .mp3 .aac .opus .m4a .wma .caf .bwf .mid .midi '
    '.mp4 .webm .mkv .mov .avi .mxf .m4v .heic .avif .jxl .bmp .gif .kra .ora '
    '.xmp .dng .vdb .bgeo .abc .dae .usdz .3ds .blend1 .blend2 .blend3 .cube '
    '.exr .ktx .glslfx .sbsar .vrm .bvh .las .zpr .zbrush .pat .xcf').split())
ROOTS = ('blender/authored/', 'blender/baselines/', 'blender/generated/',
         'blender/source-assets/', '.local/recover/blender/authored/',
         '.local/recover/blender/generated/', '.local/recover/blender/baselines/',
         'artistic-assets/')
SKIP = inventory.SKIP | {'dist', 'tmp', 'playwright-report', 'test-results', 'test-out',
                         'cache', 'caches', 'preview', 'previews', 'scratch', '.git', '.hg',
                         '.github', '.config', '.env', '.idea', 'autosave', 'temp'}
IGNORE_LOCAL = ('.local/before/', '.local/rail/', '.local/phase1-routing-check/',
                '.local/3b-isolated/', '.local/stage3-validation/', '.local/pdf/',
                '.local/pdf3/', '.local/wheels/', '.local/recover/artifacts/')
BLOCK = re.compile(r'(?i)(conflicted copy|conflict(?:ed)?[ _-]copy|^desktop-[\w-]+\.|'
                   r'-(?:desktop|laptop)-[a-z\d]{4,}|\.blend@|\.lock$|~$|^\.winter-|'
                   r'^settings\.json$|^machine\.json$|^config\.json$|\.local\.json$|'
                   r'\.(?:pem|key|p12|pfx|kdbx|ovpn|crt|lnk|url|part|tmp|pyc|log)$)')


def matches(path, patterns):
    return any(fnmatchcase(path.casefold(), pattern.casefold()) for pattern in patterns)


def protected(root):
    catalog = root / 'scripts/handoff/approved.json'
    if not catalog.exists():
        return {}, 'development'
    data = load(safe(catalog))
    return data['assets'], data['milestone']


def ignored(path, cfg):
    parts = PurePosixPath(path).parts
    names = [cfg.computer, *cfg.options.get('conflictComputers', [])]
    return (any(c.lower() in SKIP or inventory.SENSITIVE.search(c) or BLOCK.search(c) for c in parts)
            or any(re.search('-' + re.escape(n) + r'(?:-\d+)?(?:\.|$)', parts[-1], re.I) for n in names)
            or path.lower().startswith(IGNORE_LOCAL)
            or path.lower().startswith('.local/') and not path.lower().startswith('.local/recover/blender/')
            or matches(path, cfg.options.get('exclude', [])))


def allowed(name, cfg):
    validate_path(name)
    p = PurePosixPath(name)
    if ignored(name, cfg) or len(p.parts) == 1:
        return False
    prefix = name.lower().startswith(ROOTS)
    if not prefix and (p.parts[0].lower() in {'src', 'scripts', 'tests', 'public', 'artifacts', '.local'}
                       or not matches(name, cfg.options.get('include', []))):
        return False
    ext = p.suffix.lower()
    return (ext in MEDIA or ext == '.zip' and p.name.lower().endswith('-handoff.zip')
            or ext == '.json' and (prefix or matches(name, cfg.options.get('include', [])))
            or ext in {'.txt', '.md'} and p.stem.lower().startswith(('license', 'credits', 'attribution')))


def check_destinations(cfg, names):
    """Require ignored, untracked paths even for a first receive into an empty tree."""
    if not names:
        return
    tracked = {p.casefold() for p in git(cfg.root, 'ls-files', '-z').split('\0')}
    seen = {}
    for name in names:
        require(allowed(name, cfg), f'Unexpected asset destination {name!r}. Review include/exclude rules.')
        path = child(cfg.root, name)
        lower = name.casefold()
        require(lower not in tracked and lower not in seen, f'Tracked or duplicate destination {name}')
        seen[lower] = name
        if path.exists():
            require(path.is_file(), f'Expected a file at {name}')
    for name in names:
        require(not any(str(p).casefold() in seen for p in PurePosixPath(name).parents),
                f'Overlapping file paths at {name}')
    marked = git(cfg.root, 'check-ignore', '-z', '--stdin',
                 stdin=('\0'.join(names) + '\0').encode())
    unexpected = set(names) - set(marked.split('\0'))
    require(not unexpected, f'Destinations must be Git-ignored. Review {sorted(unexpected)}')


def writers_idle(cfg):
    if os.name == 'nt':
        processes = subprocess.check_output(['tasklist.exe', '/FI', 'IMAGENAME eq blender.exe',
                                             '/FO', 'CSV', '/NH'], timeout=20)
        require(b'blender.exe' not in processes.lower(),
                'Save and exit Blender first. An open editor can hold unsaved changes.')
    for folder in ROOTS:
        base = child(cfg.root, folder.rstrip('/'))
        if base.is_dir():
            for f in base.rglob('*.blend*'):
                require(not f.name.lower().endswith(('.lock', '.blend@', '.blend.tmp')),
                        f'Blender lock or partial save present at {f}')


def signature(p):
    s = p.stat()
    return [s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_ino]


def snapshot(cfg, quick=False):
    pins, _ = protected(cfg.root)
    files, uncovered, unavailable, cache = {}, [], [], {}
    cache_path = safe(cfg.home / 'status-cache.json')
    previous = load(cache_path) if quick and cache_path.is_file() else {}
    paths = git(cfg.root, 'ls-files', '-z', '--others', '--ignored', '--exclude-standard',
                '--', '.', ':(exclude)node_modules', ':(exclude)dist',
                ':(exclude).local/3b-isolated').split('\0')
    for name in sorted(filter(None, paths)):
        if ignored(name, cfg):
            continue
        p = child(cfg.root, name)
        if not allowed(name, cfg):
            if p.suffix.lower() in MEDIA or name.lower().startswith(ROOTS) or (
                    'camera' in p.name.lower() and p.suffix == '.json'):
                uncovered.append(name)
            continue
        # OneDrive can append a machine suffix to an otherwise identical filename.
        if name not in pins and '-' in p.stem and not re.search(r'-\d+x\d+$', p.stem):
            twin = p.with_name(p.stem.rsplit('-', 1)[0] + p.suffix)
            if twin.is_file() and not matches(name, cfg.options.get('include', [])):
                uncovered.append(name + ' (possible conflict copy, review before inclusion)')
                continue
        try:
            if placeholder(p):
                unavailable.append(name)
                continue
            sig = signature(p)
            old = previous.get(name, {})
            sha = old['sha256'] if old.get('stat') == sig else digest(p)
            require(signature(p) == sig, f'File changed during scan. Close the writer and retry: {name}')
        except OSError as exc:
            unavailable.append(f'{name} ({exc})')
            continue
        cache[name] = dict(stat=sig, sha256=sha)
        optional = name not in pins and (re.fullmatch(r'\.blend\d+', p.suffix.lower())
                                         or matches(name, cfg.options.get('optional', [])))
        provenance = ('scripts/handoff/approved.json' if name in pins else
                      cfg.options.get('provenance', 'ASSET_MANAGEMENT.md'))
        validate_path(provenance)
        files[name] = dict(bytes=sig[0], sha256=sha, classification='optional' if optional else 'required',
                           provenance=provenance)
    if quick:
        save(cache_path, cache, replace=True)
    return files, uncovered, unavailable


def release_checks(cfg, files):
    pins, _ = protected(cfg.root)
    problems = []
    for name, sha in pins.items():
        if files.get(name, {}).get('sha256') != sha:
            problems.append(('Missing ' if name not in files else 'Changed ') + name)
    # Tracked inputs are validated locally, and never sent via Exchange.
    index = cfg.root / inventory.PHASE / 'asset-manifest.v1.json'
    if index.is_file():
        data = load(safe(index))
        for name, sha in inventory.required(cfg.root, data).items():
            if not sha or name in pins and pins[name] == sha:
                continue
            path = child(cfg.root, name)
            if not path.is_file() or digest(path) != sha:
                problems.append(f'Missing or changed release input {name}')
    return problems


def contents(files):
    return {name: (item['bytes'], item['sha256']) for name, item in files.items()}


def hash_of(files, name):
    return files.get(name, {}).get('sha256')


def delta(base, now):
    added, deleted = set(now) - set(base), set(base) - set(now)
    renamed = []
    by_hash = {}
    for name in sorted(deleted):
        by_hash.setdefault(hash_of(base, name), []).append(name)
    for name in sorted(added):
        choices = by_hash.get(hash_of(now, name))
        if choices:
            old = choices.pop(0)
            renamed.append([old, name])
            added.remove(name)
            deleted.remove(old)
    return dict(added=sorted(added), removed=sorted(deleted), renamed=renamed,
                changed=sorted(n for n in set(base) & set(now) if hash_of(base, n) != hash_of(now, n)))


def compare(base, local, incoming):
    result = {k: [] for k in ('unchanged', 'localOnly', 'remoteOnly', 'identical',
                               'conflicts', 'missing', 'deleted')}
    for name in sorted(set(base) | set(local) | set(incoming)):
        b, here, there = (hash_of(f, name) for f in (base, local, incoming))
        if here is None and there is not None:
            result['missing'].append(name)
        if b is not None and there is None:
            result['deleted'].append(name)
        if here == there:
            key = 'unchanged' if b == here else 'identical'
        elif here == b:
            key = 'remoteOnly'
        elif there == b:
            key = 'localOnly'
        else:
            key = 'conflicts'
        result[key].append(name)
    return result
