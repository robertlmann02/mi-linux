from pathlib import Path
import shutil,subprocess,json,hashlib,os
A=Path('/build/mi-linux/approved-di-rebuild-20261105');B=A/'dispatch-compat-20261105/busybox-portable';W=A/'media-bundle-cache-repair-20261105';W.mkdir()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for n in ['replacement','bundle','originals']:shutil.copytree(B/n,W/n)
for n in ['busybox','original-helper.sh','construction-acceptance.py']:shutil.copy2(B/n,W/n)
assert h(W/'busybox')=='c6ba3ec53d605b831068d4ec71954974bbb9da18f78b59e244a772bf3273dc90'
D=W/'busybox-bin';D.mkdir()
for name in subprocess.check_output([str(W/'busybox'),'--list'],text=True).splitlines():(D/name).symlink_to(W/'busybox')
cache=W/'replacement/usr/lib/mi-founder-source-cache';shutil.copyfile(A/'source-cache-input.sh',cache);cache.chmod(0o755)
for p in (W/'replacement').rglob('*'):
 if not p.is_file() or p.name in ['mi-founder-sources-enabled','mi-founder-source-cache']:continue
 s=p.read_text().replace('/cdrom/mi-founder-sources','/run/mi-founder-sources')
 if p.name=='live-installer.postinst':
  s=s.replace('mi_founder_copied () { /usr/lib/mi-founder-sources', 'mi_founder_copied () {\n        /usr/lib/mi-founder-source-cache init /cdrom/mi-founder-sources /run/mi-founder-sources || exit 1\n        /usr/lib/mi-founder-sources')
 if p.name=='mi-founder-sources':
  needle='(cd "$bundle" && sha256sum -c SHA256SUMS >/dev/null) || exit 67'
  s=s.replace(needle,needle+'\n/usr/lib/mi-founder-source-cache verify unused "$bundle" || exit 76')
 p.write_text(s)
manifest=json.loads((B/'runtime-acceptance-manifest.json').read_text());manifest['usr/lib/mi-founder-source-cache']={'mode':'0755'}
for rel,v in manifest.items():v['sha256']=h(W/'replacement'/rel);(W/'replacement'/rel).chmod(int(v['mode'],8))
(W/'runtime-acceptance-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
# Explicit fixture-only path mapping. Shipped cache initializer accepts /run only.
validator=cache.read_text().replace('[ "$cache" = /run/mi-founder-sources ] || exit 75',f'case "$cache" in {W}/fixtures/*/bundle) : ;; *) exit 75 ;; esac')
(W/'fixture-cache-validator.sh').write_text(validator);(W/'fixture-cache-validator.sh').chmod(0o755)
helper=(W/'replacement/usr/lib/mi-founder-sources').read_text().replace('/usr/lib/mi-founder-source-cache',str(W/'fixture-cache-validator.sh'))
(W/'verify-founder-sources.sh').write_text(helper)
s=(B/'regression.py').read_text()
s=s.replace("d.mkdir(); shutil.copytree(W/'bundle',d/'target');shutil.copytree(W/'bundle',d/'bundle')", "d.mkdir(); shutil.copytree(W/'bundle',d/'target');subprocess.run([str(W/'busybox'),'sh',str(W/'fixture-cache-validator.sh'),'init',str(W/'bundle'),str(d/'bundle')],check=True)")
s=s.replace(".replace('/cdrom/mi-founder-sources',str(d/'bundle'))", ".replace('/run/mi-founder-sources',str(d/'bundle'))")
s=s.replace("registration=live[live.index", "registration=live[live.index")
s=s.replace("# Only absolute test-bound paths", "registration=registration.replace('/usr/lib/mi-founder-source-cache',':') # explicit cache-init unit boundary; tested separately\n# Only absolute test-bound paths")
(W/'regression.py').write_text(s)
# Archive provenance is stock-authenticated input plus explicit local changes.
s=(B/'package-adapter.py').read_text().replace("W=A/'dispatch-compat-20261105/busybox-portable'","W=A/'media-bundle-cache-repair-20261105'")
s=s.replace("'usr/lib/mi-founder-sources',", "'usr/lib/mi-founder-sources','usr/lib/mi-founder-source-cache',")
s=s.replace("'live-installer':['var/lib/dpkg/info/live-installer.postinst']", "'live-installer':['var/lib/dpkg/info/live-installer.postinst'],'apt-setup-udeb':['usr/bin/apt-setup']")
s=s.replace('+mi20261105.3','+mi20261105.4')
s=s.replace(" (eff/'usr/bin').mkdir(parents=True); shutil.copy2(R/'usr/bin/apt-setup',eff/'usr/bin/apt-setup')", " (eff/'usr/bin').mkdir(parents=True)")
(W/'package-adapter.py').write_text(s)
print(W)
