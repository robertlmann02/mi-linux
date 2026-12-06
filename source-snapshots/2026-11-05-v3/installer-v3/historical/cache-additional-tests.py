from pathlib import Path
import subprocess,shutil,json,os
W=Path('/build/mi-linux/approved-di-rebuild-20261105/media-bundle-cache-repair-20261105');env=dict(os.environ,PATH=str(W/'busybox-bin')+':/usr/sbin:/usr/bin:/sbin:/bin');rows=[]
for fault,expected in [('post-copy-corruption',80),('unowned-parent',75),('symlink-parent',75),('missing-cache',76),('unexpected-cache-directory',76)]:
 d=W/'fixtures'/('extra-'+fault);d.mkdir();source=d/'media';shutil.copytree(W/'bundle',source);cache=d/'bundle';e=env
 if fault=='unowned-parent':os.chown(d,1000,1000)
 if fault=='symlink-parent':
  real=d.with_name(d.name+'-physical');d.rename(real);d.symlink_to(real);source=real/'media'
 if fault=='post-copy-corruption':
  bin=d/'boundaries';bin.mkdir();q=bin/'cat';q.write_text(f'''#!/bin/sh
{W}/busybox cat "$@"
case "$1" in */etc/apt/sources.list.d/debian.sources) echo injected ;; esac
''');q.chmod(0o755);e=dict(env,PATH=str(bin)+':'+env['PATH'])
 if fault=='unexpected-cache-directory':
  r=subprocess.run([str(W/'busybox'),'sh',str(W/'fixture-cache-validator.sh'),'init',str(source),str(cache)],env=env,capture_output=True,text=True);assert r.returncode==0;(cache/'unexpected').mkdir(mode=0o700)
 operation='verify' if fault in ['missing-cache','unexpected-cache-directory'] else 'init'
 r=subprocess.run([str(W/'busybox'),'sh',str(W/'fixture-cache-validator.sh'),operation,str(source),str(cache)],env=e,capture_output=True,text=True)
 assert r.returncode==expected,(fault,r.returncode,r.stderr)
 if operation=='init':assert not cache.exists() and not cache.is_symlink()
 if fault=='post-copy-corruption':assert not list(d.glob('.mi-founder-sources.*'))
 rows.append({'case':fault,'rc':r.returncode,'expected':expected,'passed':True,'cache_not_promoted_after_failure':not cache.exists() if operation=='init' else None,'stderr':r.stderr})
(W/'cache-additional-tests.json').write_text(json.dumps(rows,indent=2)+'\n');print('ADDITIONAL_CACHE5_PASS')
