from pathlib import Path
import subprocess,shutil,json,hashlib,os,gzip
A=Path('/build/mi-linux/approved-di-rebuild-20261105');B=A/'dispatch-compat-20261105/busybox-portable';W=A/'media-bundle-cache-repair-20261105'
env=dict(os.environ,PATH=str(W/'busybox-bin')+':/usr/sbin:/usr/bin:/sbin:/bin')
def save(n,x):(W/n).write_text(json.dumps(x,indent=2)+'\n')
# Reuse original focused tests, explicitly rebinding old media path to RAM cache.
s=(B/'assemble.py').read_text();s=s[s.index('# Re-run focused'):s.index("T=W/'iso-tree'")];s=s.replace(".replace('/cdrom/mi-founder-sources',str(d/'bundle'))", ".replace('/run/mi-founder-sources',str(d/'bundle'))")
exec(s)
# Save target inventory before and after all new cache/finish fixtures.
def inventory(d):return {str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in d.rglob('*') if p.is_file()}
rows=[]
def call(d,op='init',source=None):return subprocess.run([str(W/'busybox'),'sh',str(W/'fixture-cache-validator.sh'),op,str(source or d/'media'),str(d/'bundle')],env=env,capture_output=True,text=True)
for fault in ['valid','manifest','file','source-symlink','source-dir-symlink','source-hardlink','cache-existing-valid','cache-existing-tampered','cache-existing-unowned','cache-symlink','cache-file-tamper','cache-manifest-tamper','cache-unowned','cache-hardlink','cache-symlink-file','cache-extra','cache-mode']:
 d=W/'fixtures'/('cache-'+fault);d.mkdir();shutil.copytree(W/'bundle',d/'media');shutil.copytree(W/'bundle',d/'target');before=inventory(d/'target')
 p=d/'media/etc/apt/sources.list.d/debian.sources'
 if fault=='manifest':(d/'media/SHA256SUMS').write_text('bad')
 if fault=='file':p.write_text('bad')
 if fault=='source-symlink':p.unlink();p.symlink_to(W/'bundle/etc/apt/sources.list.d/debian.sources')
 if fault=='source-dir-symlink':shutil.rmtree(p.parent);p.parent.symlink_to(W/'bundle/etc/apt/sources.list.d')
 if fault=='source-hardlink':os.link(p,d/'hardlink')
 if fault=='cache-symlink':(d/'bundle').symlink_to(d/'media')
 first=call(d)
 if fault.startswith('cache-existing'):
  assert first.returncode==0
  if fault.endswith('tampered'):(d/'bundle/SHA256SUMS').write_text('bad')
  if fault.endswith('unowned'):os.chown(d/'bundle',1000,1000)
  r=call(d)
 elif fault.startswith('cache-') and fault!='cache-symlink':
  assert first.returncode==0
  p=d/'bundle/etc/apt/sources.list.d/debian.sources'
  if fault=='cache-file-tamper':p.write_text('bad')
  if fault=='cache-manifest-tamper':(d/'bundle/SHA256SUMS').write_text('bad')
  if fault=='cache-unowned':os.chown(p,1000,1000)
  if fault=='cache-hardlink':os.link(p,d/'hardlink')
  if fault=='cache-symlink-file':p.unlink();p.symlink_to(d/'media/etc/apt/sources.list.d/debian.sources')
  if fault=='cache-extra':(d/'bundle/extra').write_text('not allowed')
  if fault=='cache-mode':p.chmod(0o666)
  r=call(d,'verify')
 else:r=first
 assert (r.returncode==0)==(fault=='valid'),(fault,r.returncode,r.stderr)
 assert before==inventory(d/'target')
 rows.append({'case':fault,'rc':r.returncode,'passed':True,'target_unchanged':True,'stderr':r.stderr})
save('cache-tests.json',rows)
# Extract authentic embedded eject hook; full media component hook bodies already inspected.
b=gzip.decompress((B/'iso-tree/install/gtk/initrd.gz').read_bytes());i=0;eject=None
while i+110<=len(b):
 z=[int(b[i+j:i+j+8],16) for j in range(6,110,8)];n=b[i+110:i+110+z[11]-1].decode();k=(i+110+z[11]+3)&~3;data=b[k:k+z[6]];i=(k+z[6]+3)&~3
 if n=='usr/lib/finish-install.d/15cdrom-detect':eject=data.decode();break
assert eject
(W/'authentic-15cdrom-detect').write_text(eject)
stock=B/'every-indexed-component-extraction/usr/lib/finish-install.d'
finish=Path('/build/mi-linux/private-di-feasibility-20261105/integration-review-20261105/controls/finish-install_2.124_all.udeb/postinst').read_text()
finishrows=[]
for tamper in [False,True]:
 d=fixture('media-unavailable-'+str(tamper));shutil.copytree(W/'bundle',d/'cdrom/mi-founder-sources');(d/'target/run').mkdir(parents=True)
 # Authentic helper transitions, not synthetic events or APT success assertions.
 for phase in ['copied','base-apt','apt-setup']:
  r=invoke(d,phase=phase);assert r.returncode==0,(phase,r.stderr)
 put(d,'etc/apt/sources.list','');before=inventory(d/'target');hooks=d/'hooks';hooks.mkdir();bin=d/'boundaries';bin.mkdir();trace=d/'trace'
 def stub(name,text):
  q=bin/name;q.write_text('#!/bin/sh\n'+text+'\n');q.chmod(0o755)
 stub('log-output',f'echo "dispatch:$*" >> {trace}\nshift 2\n"$@"')
 stub('logger',f'echo "logger:$*" >> {trace}')
 stub('mount',f'echo "/dev/fixture on {d}/cdrom type iso9660 (ro)"')
 stub('umount',f'echo "boundary:umount:$*" >> {trace}\nif [ "$1" = "{d}/cdrom" ]; then mv "{d}/cdrom" "{d}/ejected-media"; fi')
 stub('eject',f'echo "boundary:eject:$*" >> {trace}')
 stub('user-setup-apply',f'echo "boundary:user-setup:$*" >> {trace}')
 stub('in-target',f'echo "boundary:in-target:$*" >> {trace}')
 stub('chroot',f'echo "boundary:chroot:$*" >> {trace}')
 stub('pidof','exit 1')
 stub('archdetect','echo amd64/generic')
 conf=f'''db_progress () {{ :; }}
db_subst () {{ :; }}
db_capb () {{ :; }}
db_input () {{ :; }}
db_get () {{ RET=true; }}
db_go () {{ echo boundary:Continue >> {trace}; [ ! -e {d}/cdrom ]; }}
'''
 selected=['05mi-founder-sources','06user-setup','14remove-live-packages','15cdrom-detect','20final-message','60cleanup','94zz-mi-founder-sources','95umount']
 for name in selected:
  text=(W/'replacement/usr/lib/finish-install.d'/name).read_text() if name in ['05mi-founder-sources','94zz-mi-founder-sources'] else eject if name=='15cdrom-detect' else (stock/name).read_text()
  text=text.replace('. /usr/share/debconf/confmodule',conf).replace('[ -e /usr/lib/mi-founder-sources-enabled ] || exit 0',':')
  text=text.replace('/usr/lib/mi-founder-sources','sh '+str(W/'verify-founder-sources.sh')).replace('/run/mi-founder-sources',str(d/'bundle')).replace('/run/mi-founder-source-phase',str(d/'state')).replace('/target',str(d/'target')).replace('/cdrom',str(d/'cdrom'))
  # stock mount predicate contains literal "on /cdrom"; same mapped media path.
  if name=='95umount':text+=f'\ntouch {d}/UNMOUNT\n'
  q=hooks/name;q.write_text(text);q.chmod(0o755)
 if tamper:
  q=hooks/'90fixture-cache-tamper';q.write_text(f'#!/bin/sh\necho evil > {d}/bundle/etc/apt/sources.list.d/debian.sources\n');q.chmod(0o755)
 q=d/'dispatcher';q.write_text(finish.replace('. /usr/share/debconf/confmodule',conf).replace('/usr/lib/finish-install.d',str(hooks)))
 r=subprocess.run([str(W/'busybox'),'sh',str(q)],env=dict(env,PATH=str(bin)+':'+env['PATH']),capture_output=True,text=True)
 assert r.returncode==(10 if tamper else 0),(r.returncode,r.stderr)
 assert not (d/'cdrom').exists() and (d/'ejected-media/mi-founder-sources/SHA256SUMS').exists()
 assert (d/'UNMOUNT').exists()==(not tamper)
 after=inventory(d/'target');expected=dict(before)
 if not tamper:del expected['etc/apt/sources.list']
 assert after==expected,'unexpected target write'
 trace_text=trace.read_text();assert trace_text.index('boundary:eject')<trace_text.index('boundary:Continue')<trace_text.index('boundary:chroot')
 finishrows.append({'tamper':tamper,'rc':r.returncode,'media_genuinely_unavailable':True,'unmount_sentinel_reached':(d/'UNMOUNT').exists(),'top_absent':not (d/'target/etc/apt/sources.list').exists(),'target_delta_only_approved_sentinel':True,'trace':trace_text,'stderr':r.stderr,'scope':'actual stock dispatcher and selected hook bodies; physical-media eject/unmount, debconf Continue, accounts, in-target/chroot are explicit UNIT boundaries; no real APT/installation'})
save('stock-finish-media-unavailable-tests.json',finishrows)
# Original construction cases and actual BusyBox syntax against new protected path manifest.
rows=[]
for fault in ['complete','absent-marker','nonexecutable-guard','changed-helper']:
 d=W/'construction-fixtures'/fault;shutil.copytree(W/'replacement',d)
 if fault=='absent-marker':(d/'usr/lib/mi-founder-sources-enabled').unlink()
 if fault=='nonexecutable-guard':(d/'usr/lib/finish-install.d/05mi-founder-sources').chmod(0o644)
 if fault=='changed-helper':(d/'usr/lib/mi-founder-sources').write_text('bad')
 r=subprocess.run(['python3',str(W/'construction-acceptance.py'),str(d),str(W/'bundle')],capture_output=True,text=True);assert r.returncode==(0 if fault=='complete' else 1);rows.append({'case':fault,'rc':r.returncode})
save('construction-tests.json',rows)
syntax=[]
for rel in json.loads((W/'runtime-acceptance-manifest.json').read_text()):
 if rel.endswith('enabled'):continue
 r=subprocess.run([str(W/'busybox'),'sh','-n',str(W/'replacement'/rel)],capture_output=True,text=True);assert r.returncode==0;syntax.append({'path':rel,'rc':0})
save('shell-syntax.json',syntax)
print('CACHE17_FINISH2_CONSTRUCTION4_SYNTAX7_PASS')
