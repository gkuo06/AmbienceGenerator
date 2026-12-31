"""Winter Cafe project policy. No network, Blender saves or Git writes."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import zipfile

PHASE = 'artifacts/phase2b3b/'
MASTER = 'blender/authored/phase2b3b/Winter-Cafe-2B3B.blend'
BAR_PHASE = 'artifacts/phase2b3c/'
BAR_MASTER = 'blender/authored/phase2b3c/Winter-Cafe-2B3C.blend'
PRIOR = 'blender/authored/phase2b3a/Winter-Cafe-2B3A.blend'
RUNTIME = 'public/assets/fireplace/fireplace-v1.glb'
HANDOFFS = [p.replace('.blend', '-handoff.zip') for p in (PRIOR, MASTER)]
PROJECT_DIRS = {'artistic-assets', 'artifacts', 'blender', 'output', 'public', 'scripts', 'src', 'tests', 'WinterCafe'}
LOCAL_DIRS = {'before', 'phase1-routing-check', 'rail', 'recover'}
METADATA = {'art.json', 'wood-meta.json', 'wool_boucle-info.json', 'wool_boucle.json',
            'croissant-info.json', 'croissant.json'}
SWATCHES = {'fibre.jpg', 'w.jpg'}
ROOT_FILES = {'.gitignore', '.gitattributes', 'index.html', 'package.json', 'package-lock.json',
              'tsconfig.json', 'vite.config.ts', 'playwright.config.ts', 'playwright.bench.ts'}
SKIP = {'.git', '.svn', 'node_modules', '__pycache__', '.cache', '.venv', '.pytest_cache',
        '.idea', '.vscode', '.agents', '.codex', '.aws', '.ssh', 'venv', '.npm'}
SENSITIVE = re.compile(r'(^\.env|^\.npmrc|credentials?|secrets?|passwords?|private[_-]?key|'
                       r'(^|[._-])(tokens?|auth|apikey|api_key)([._-]|$)|^id_(rsa|ed25519))', re.I)
MEDIA = set('.blend .glb .gltf .bin .fbx .obj .mtl .usd .usda .usdc .usdz .abc .stl .ply '
            '.png .jpg .jpeg .exr .hdr .webp .svg .tif .tiff .tga .psd .ktx2 .basis .dds '
            '.sbsar .sbs .mat .ies .vdb .otf .ttf .woff .woff2'.split())
SOURCE = set('.md .pdf .json .ts .js .css .html .mjs .cjs .py .ps1 .txt .tsx .jsx .glsl '
             '.vert .frag .cpuprofile .csv .tsv .yaml .yml .toml .xml .bat .cmd'.split())
AUTHOR, EXPENSIVE, EASY = 'irreplaceable', 'expensive', 'easy'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def git(root, *args):
    return subprocess.check_output(['git', '--no-optional-locks', '-C', str(root), *args],
                                   encoding='utf-8').rstrip('\n')


def linked(path):
    if path.is_symlink():
        return True
    # Directory junctions under Python 3.11 too. Cloud files can have other reparse tags.
    return getattr(path.lstat(), 'st_reparse_tag', 0) == 0xA0000003


def selected(path):
    parts, name, suffix = path.parts, path.name, path.suffix.lower()
    if len(parts) == 1 and (name in ROOT_FILES or suffix == '.md' or
                            name.startswith('Winter-Cafe-Technical-Audit-') and suffix == '.pdf'):
        return True
    if parts[0] == '.local' and len(parts) == 2 and name in METADATA | SWATCHES:
        return True
    known = parts[0] in PROJECT_DIRS or (parts[0] == '.local' and len(parts) > 2
                                          and parts[1] in LOCAL_DIRS)
    if suffix == '.zip':
        return parts[0] == 'blender' and 'handoff' in name.lower()
    if re.fullmatch(r'\.blend\d*', suffix):
        return True
    return known and (suffix in SOURCE | MEDIA or name.startswith('LICENSE'))


def walk(root, additional=()):
    """Classify local files independently of Git, including explicitly scoped ignored roots."""
    paths, temporary, skipped = {}, {}, Counter()

    def fail(exc):
        raise exc

    for parent, dirs, names in os.walk(root, onerror=fail):
        folder = Path(parent)
        for name in dirs.copy():
            sub = folder / name
            if (name.lower() in SKIP or SENSITIVE.search(name) or linked(sub)
                    or sub.relative_to(root).as_posix() in {
                        '.local/3b-isolated', '.local/stage3-validation', '.local/pdf',
                        '.local/pdf3', '.local/wheels', 'artifacts/preservation'}):
                dirs.remove(name)
                skipped['excludedDirectories'] += 1
        for name in names:
            full = folder / name
            p = full.relative_to(root)
            if SENSITIVE.search(name) or linked(full) or not full.is_file():
                skipped['privateOrLink'] += 1
                continue
            top = p.parts[0]
            if (top in {'dist', 'tmp', 'test-results', 'playwright-report'}
                    or 'test-out' in p.parts or p.suffix in {'.log', '.tmp', '.pyc'}):
                group = 'build and test outputs' if p.suffix != '.log' else 'logs'
            elif p.as_posix() in additional or selected(p):
                paths[p.as_posix()] = full
                continue
            elif top == '.local' and len(p.parts) == 2 and p.suffix in {'.jpg', '.png', '.tsv', '.txt'}:
                group = 'scratch proofs and extracts'
            else:
                skipped['otherFiles'] += 1
                continue
            bump(temporary, group, full.stat().st_size)
    return paths, temporary, dict(skipped)


def classify(p, license_record):
    path = Path(p)
    name, ext = path.name.lower(), path.suffix.lower()
    if ext == '.zip':
        return 'Handoff archives', AUTHOR, 'historical package'
    if re.fullmatch(r'\.blend\d*', ext):
        if p in (MASTER, PRIOR, BAR_MASTER):
            return 'Approved Blender masters', AUTHOR, 'packed edition'
        if ext != '.blend':
            return 'Blender rollback copies', AUTHOR, 'Blender backup'
        if p.startswith('.local/recover/') or name == 'recovered-2b2.blend':
            return 'Recovered Blender scenes', EXPENSIVE, 'reconstruction'
        return 'Other Blender scenes', AUTHOR, 'preserve as authored'
    if ext == '.glb':
        return 'GLB exports', EXPENSIVE, 'optimized runtime' if p == RUNTIME else 'reconstructed export'
    if name in SWATCHES:
        return 'Reference swatches', AUTHOR, 'unverified local reference'
    if license_record:
        if license_record['license'] == 'Original project work':
            return 'Generated surface plates', EXPENSIVE, 'generated'
        if ext in {'.gltf', '.bin'}:
            return 'Imported model and binary', EXPENSIVE, 'external download'
        if name in ('print0.jpg', 'print1.jpg'):
            return 'Museum prints', EXPENSIVE, 'external download'
        return 'Downloaded textures', EXPENSIVE, 'external download'
    if name.startswith('license') or name in METADATA | {
            'asset-manifest.v1.json', 'external-sources.json', 'sources.json', 'prints.json',
            'baseline-preservation.json', 'handoff.json'}:
        return 'Licensing and provenance', AUTHOR, 'asset record'
    if ('camera' in name and ext == '.json') or name == 'landmarks.json':
        return 'Camera records', AUTHOR, 'configuration or export'
    if name in {'materials.py', 'materials.ts', 'workshop.py'}:
        return 'Material libraries', AUTHOR, 'source'
    if ext == '.pdf':
        return 'Audit PDFs', AUTHOR, 'published evidence'
    if ext in MEDIA:
        if 'textures' in path.parts and 'authored' in path.parts:
            return 'Baked textures', EXPENSIVE, 'bake'
        if 'artifacts' in path.parts or p.startswith(('.local/before/', '.local/rail/', '.local/phase1-')):
            return 'Reference renders and captures', EXPENSIVE, 'render or capture'
        return 'Other authored assets', AUTHOR, 'project asset'
    if 'artifacts' in path.parts or name == 'manifest.json' or 'phase1-routing-check' in path.parts:
        if name in {'master-check.json', 'build.json', 'final.json', 'preflight.json',
                    'rebuild-check.json', 'authored-geometry.json', 'geometry.json', 'comparison.json'}:
            return 'Scene validation records', AUTHOR, 'verification evidence'
        return 'Other diagnostics and exports', EASY, 'generated report'
    if p.startswith('.local/recover/'):
        return 'Reconstruction source snapshot', EASY, 'source copy'
    return 'Project source and documentation', AUTHOR, 'working tree'


def bump(table, key, n):
    entry = table.setdefault(key, {'files': 0, 'bytes': 0})
    entry['files'] += 1
    entry['bytes'] += n


def history(root, files):
    """Retain gaps as evidence. Never substitute reconstructions for absent originals."""
    report = []
    for record in read(root / 'artifacts/phase2b2/baseline-preservation.json')['files']:
        name = record['path']
        entry = {**record, 'status': 'missing'}
        if name in files:
            entry['status'] = 'exact' if files[name]['sha256'] == record['sha256'] else 'changed'
            if entry['status'] == 'changed' and Path(name).suffix in ('.md', '.json'):
                lf = (root / name).read_bytes().replace(b'\r\n', b'\n')
                for style, data in [('LF', lf), ('CRLF', lf.replace(b'\n', b'\r\n'))]:
                    if hashlib.sha256(data).hexdigest() == record['sha256']:
                        entry.update(status='line endings only', historicalEOL=style)
        else:
            copy = '.local/recover/' + name
            if copy in files:
                entry.update(reconstruction=copy, identical=files[copy]['sha256'] == record['sha256'])
        report.append(entry)
    prefix = 'blender/authored/phase2b2/'
    for file in ['fireplace-authored.blend', 'fireplace-runtime.blend']:
        p = prefix + file
        report.append(dict(path=p, status='unverified' if p in files else 'missing'))
    for item in read(root / 'artifacts/phase2b2/runtime-export.json')['textureFiles']:
        p = prefix + 'textures/' + item['file']
        report.append(dict(path=p, bytes=item['bytes'], status='unverified' if p in files else 'missing'))
    for rec in read(root / 'artifacts/phase2b2/external-sources.json'):
        p = prefix + 'sources/' + rec['file']
        alt = '.local/recover/' + p
        for location, status in [(p, 'exact'), (alt, 'exact in recovery folder')]:
            if files.get(location, {}).get('sha256') == rec['sha256']:
                break
        else:
            location, status = None, 'missing'
        report.append(dict(path=p, status=status, foundAt=location, sha256=rec['sha256']))
    return report


def bar_release(root):
    """Earlier recovery trees remain verifiable without the later espresso edition."""
    manifest = root / BAR_PHASE / 'asset-manifest.v1.json'
    catalog = root / 'scripts/handoff/approved.json'
    if manifest.is_file() or (catalog.is_file() and BAR_MASTER in read(catalog)['assets']):
        return read(manifest)
    return None


def required(root, assets):
    wanted = dict(assets['base'])
    wanted.update((r['file'], r['sha256']) for r in assets['inputs'])
    record = read(root / PHASE / 'master-check.json')
    wanted[MASTER] = record['sha256']
    wanted[HANDOFFS[1]] = read(root / PHASE / 'handoff.json')['sha256']
    wanted[RUNTIME] = read(root / 'artifacts/phase2b2/bundle-verification.json')['fireplaceSha256']
    for r in read(root / PHASE / 'final.json')['views'].values():
        wanted[PHASE + r['file']] = r['sha256']
    for key, data in read(root / PHASE / 'comparison.json').items():
        wanted[PHASE + f'comparison-{key}.png'] = data['plate']
    audit = read(root / PHASE / 'audit-check.json')
    # The published audit moved to the repository root. Both layouts share its pin.
    name = audit['file']
    wanted[name if (root / name).is_file() else 'output/pdf/' + name] = audit['sha256']
    for name in [HANDOFFS[0], 'public/assets/fireplace/LICENSES.md', 'package-lock.json',
                 'ASSET_MANAGEMENT.md', 'scripts/preservation/preserve.py',
                 'scripts/preservation/check_blender.py', 'scripts/preservation/inventory.py',
                 PHASE + 'build.json', PHASE + 'preflight.json', 'blender/phase2b3b/verify.py',
                 'blender/phase2b3b/preflight.py', 'blender/phase2b3b/studio.py']:
        wanted[name] = None
    bar = bar_release(root)
    if bar:
        if bar['master']['file'] != BAR_MASTER or bar['base'][MASTER] != wanted[MASTER]:
            raise ValueError('Espresso edition has the wrong master or parent')
        wanted[BAR_MASTER] = bar['master']['sha256']
        for item in bar['inputs']:
            wanted[item['file']] = item['sha256']
        for name in ('asset-manifest.v1.json', 'master-check.json', 'build.json', 'rebuild-check.json',
                     'final.json', 'comparison.json', 'handoff-readiness.json', 'audit-check.json'):
            wanted[BAR_PHASE + name] = None
        for name in ('atelier', 'comptoir', 'joinery', 'machine', 'patisserie', 'press', 'servicebar',
                     'verify', 'compare', 'audit', 'plan'):
            wanted['blender/phase2b3c/' + name + '.py'] = None
        for doc in ['PHASE2B3C.md', 'blender/phase2b3c/README.md', 'HANDOFF.md']:
            wanted[doc] = None
        plate = root / BAR_PHASE / 'comparison.json'
        if plate.is_file():
            wanted[BAR_PHASE + 'comparison-A.png'] = read(plate)['plate']
        final = root / BAR_PHASE / 'final.json'
        if final.is_file():
            report = read(final)
            if (report['source'] != bar['master']['sha256'] or
                    set(report['views']) != {'A', 'C', 'F', 'Stool', 'Station', 'Machine', 'Pastry'}):
                raise ValueError('Incomplete or mismatched espresso render set')
            for row in report['views'].values():
                wanted[BAR_PHASE + row['filename']] = row['sha256']
        audit_path = root / BAR_PHASE / 'audit-check.json'
        if audit_path.is_file():
            audit = read(audit_path)
            wanted[audit['file']] = audit['sha256']
    return wanted


def inventory(root, additional=()):
    if Path(git(root, 'rev-parse', '--show-toplevel')).resolve() != root:
        raise ValueError('Use the Git project root')
    tracked = set(git(root, 'ls-files', '-z').split('\0')) - {''}
    modified = set(git(root, 'diff', '--name-only', '-z', 'HEAD', '--').split('\0')) - {''}
    untracked = set(git(root, 'ls-files', '--others', '--exclude-standard', '-z').split('\0')) - {''}
    paths, temporary, skipped = walk(root, additional)
    assets = read(root / PHASE / 'asset-manifest.v1.json')
    licenses = {r['sha256']: r for r in assets['inherited'] + assets['inputs']}
    bar = bar_release(root)
    if bar:
        licenses.update({r['sha256']: r for r in bar['inputs']})
    counts = Counter()
    files, archives = {}, {}
    summary = {k: {} for k in ('category', 'tier', 'git', 'singleByGit')}
    for p, path in sorted(paths.items()):
        status = ('modified' if p in modified else 'tracked') if p in tracked else (
            'untracked' if p in untracked else 'ignored')
        sha = digest(path)
        counts[sha] += 1
        credit = licenses.get(sha)
        group, tier, origin = classify(p, credit)
        if p.endswith('.cpuprofile'):
            tier = EXPENSIVE
        rights = credit['license'] if credit else 'Project records or work, no redistribution grant'
        if p in HANDOFFS or p.endswith('.blend') or p.endswith('.blend1') or p == RUNTIME:
            rights = 'Project container, preserve embedded credits and LICENSES.md'
        if path.name in SWATCHES | METADATA:
            rights = 'Reference only, rights unverified'
        files[p] = dict(path=p, bytes=path.stat().st_size, sha256=sha, git=status,
                        category=group, tier=tier, origin=origin, license=rights)
        if p.endswith('.zip'):
            with zipfile.ZipFile(path) as z:
                copies = {}
                for item in z.infolist():
                    if item.is_dir():
                        continue
                    with z.open(item) as f:
                        h = hashlib.file_digest(f, 'sha256').hexdigest()
                    counts[h] += 1
                    copies[item.filename] = h
                archives[p] = copies
    problems = []
    for p, sha in required(root, assets).items():
        if p not in files:
            problems.append('missing ' + p)
        elif sha and files[p]['sha256'] != sha:
            problems.append('changed ' + p)
    for r in files.values():
        r['knownCopiesBeforePackage'] = counts[r['sha256']]
        for key in ('category', 'tier', 'git'):
            bump(summary[key], r[key], r['bytes'])
        if r['knownCopiesBeforePackage'] == 1:
            bump(summary['singleByGit'], r['git'], r['bytes'])
    for p in sorted(tracked - files.keys()):
        if selected(Path(p)) and not (root / p).is_file():
            problems.append('missing tracked ' + p)
    archive_info = {p: dict(members=len(members), differentOrAbsentLocally=[
        name for name, sha in members.items() if files.get(name, {}).get('sha256') != sha])
        for p, members in archives.items()}
    # A retired duplicate inside an old handoff may now live at the repository root.
    # Accept that relocation only for the audit and only with identical archived bytes.
    for members in archives.values():
        for name, sha in members.items():
            if name in files:
                continue
            if (name.startswith('output/pdf/Winter-Cafe-Technical-Audit-') and
                    files.get(Path(name).name, {}).get('sha256') == sha):
                continue
            problems.append('missing handoff member ' + name)
    scene = read(root / PHASE / 'master-check.json')
    if (scene['sha256'] != read(root / PHASE / 'build.json')['editionSHA256'] or
            scene['authoredDigest'] != read(root / PHASE / 'rebuild-check.json')['geometry']):
        problems.append('inconsistent master-check, build or rebuild record')
    evidence = {k: scene[k] for k in ('sha256', 'fixedDigest', 'authoredDigest', 'cameraErrors',
                                      'fixedMeshes', 'editionMeshes', 'placedTriangles', 'lights')}
    evidence.update(path=MASTER, record=PHASE + 'master-check.json',
                    rig=read(root / PHASE / 'preflight.json')['rig'],
                    inputs=len(assets['base']) + len(assets['inputs']))
    if bar:
        latest = read(root / BAR_PHASE / 'master-check.json')
        if (latest['sha256'] != bar['master']['sha256'] or
                latest['sha256'] != read(root / BAR_PHASE / 'build.json')['sha256'] or
                latest['geometry'] != read(root / BAR_PHASE / 'rebuild-check.json')['geometry']):
            problems.append('Inconsistent espresso master, build or reconstruction record')
        evidence['espresso'] = dict(path=BAR_MASTER, record=BAR_PHASE + 'master-check.json',
                                    sha256=latest['sha256'], geometry=latest['geometry'],
                                    decoded=latest['decoded'], bar=latest['bar'])
    return dict(git=dict(revision=git(root, 'rev-parse', 'HEAD'),
                         branch=git(root, 'branch', '--show-current'),
                         trackedOutsideSelection=len(tracked - files.keys())),
                blender=assets['blender'], scene=evidence,
                assetVersion=(bar or assets)['version'], credits=list(licenses.values()),
                authored=(bar or assets)['authored'], externalReference=(bar or assets)['reference'],
                history=history(root, files), checks=problems, handoffs=archive_info,
                storage=summary, temporaryExcluded=temporary, skipped=skipped, files=list(files.values()))
