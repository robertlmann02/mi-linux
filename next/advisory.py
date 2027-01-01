"""Private image inventories. Debian thresholds are release-specific, not upstream versions."""
import apt_pkg
import re
from email.utils import parsedate_to_datetime

apt_pkg.init_system()
SUITES = {'founder': 'forky', 'desktop': 'trixie', 'server': 'trixie', 'core': 'trixie', 'mann': None}


def expiry(text, now):
    dates = re.findall(r'^Valid-Until: (.+)$', text, re.M)
    if len(dates) != 1:
        return 'unknown'
    try:
        return 'expired' if parsedate_to_datetime(dates[0]) <= now else 'current'
    except (ValueError, TypeError, OverflowError):
        return 'unknown'


def verdict(edition, version, releases):
    entry = releases.get(SUITES[edition], {})
    fixed = entry.get('fixed_version')
    if entry.get('status') == 'resolved' and fixed:
        if fixed == '0':
            return 'not-affected'
        if apt_pkg.version_compare(version, fixed) >= 0:
            return 'fixed-version'
        return 'candidate'
    return 'candidate' if entry.get('status') == 'open' else 'unknown'


def package(record, edition, digest):
    name = record['Package']
    src = record.get('Source', name).split()
    return dict(binary=name, version=record['Version'], architecture=record['Architecture'],
                source=src[0], source_version=src[1].strip('()') if len(src)>1 else record['Version'],
                release=SUITES[edition], image_sha256=digest, edition=edition)


def review(images, tracker, kev):
    unknown = []
    results = {}
    for edition, suite in SUITES.items():
        rows = images.get(edition)
        if not rows or not tracker or not kev or not suite:
            unknown.append(edition)
            continue
        sources = set()
        for row in rows:
            if (row['release'] != suite or not re.fullmatch('[a-f0-9]{64}',row['image_sha256'])
                    or (edition != 'core' and row['edition'] != edition)
                    or not all(row.get(k) for k in ('source','source_version','binary','version','architecture'))):
                raise ValueError('inconsistent inventory')
            src = row['source']
            if src.startswith('mi-linux-'):
                continue
            if src == 'linux-signed-amd64' and re.match(r'linux-image-\d', row['binary']):
                sources.add(('linux', row['version']))
            sources.add((src, row['source_version']))
        flags = []
        missing = []
        for src, version in sorted(sources):
            if not tracker.get(src):
                missing.append(src)
            for cve, issue in tracker.get(src, {}).items():
                releases = issue.get('releases', {})
                status = verdict(edition, version, releases)
                if status in ('unknown', 'candidate'):
                    info = releases.get(suite, {})
                    flags.append([src, version, cve, info.get('fixed_version'), info.get('urgency'), cve in kev, status])
        if missing or not sources or any(x[-1]=='unknown' for x in flags):
            unknown.append(edition)
        results[edition] = dict(release=suite, missing=missing, findings=flags,
                                digests=sorted({row['image_sha256'] for row in rows}))
    return dict(unknown=sorted(unknown), results=results)
