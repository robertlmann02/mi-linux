// Only persist enumerated setup choices, never paths, user text or supplied hashes.
const images = {
  Desktop: 'mi-linux-desktop-2027.1-alpha1-amd64.iso',
  Server: 'mi-linux-server-2027.1-alpha1-amd64.iso',
  Founder: 'mi-linux-forky-founder-amd64.iso',
};
const choices = ['Desktop', 'Server'];
const systems = ['Windows', 'macOS', 'Linux'];
const support = 'MI Linux 2027.1 Alpha 1 supports compatible physical computers and virtual machines.';
const needs = 'You’ll need a compatible 64-bit Intel or AMD system with UEFI.';
const server = 'The documented minimal installation uses a serial console at 115200 baud. Keep services isolated, install security updates including the kernel and sudo, and restart before allowing incoming connections.';
const safety = 'Writing a USB erases the selected drive. Back up first. Check the model and capacity and stop if you’re unsure which drive is selected.';
const check = 'Use only your edition’s files. Confirm the signing key fingerprint independently with Mann Industries. Verify the signature on the signed checksum list, then check the exact ISO filename and checksum against that list. Stop if any check fails.';
const founder = 'Founder Preview is the December 12, 2026 desktop based on Debian Testing (Forky). Ongoing security fixes aren’t assured.';
const projects = /nextcloud|talk bridge|hermes|mann memory|waydroid|fedora|other projects|all github projects|build a pc|install a project|linux and pcs/;

export function diskRisk(q) {
  return /\b(?:eras(?:e[sd]?|ing)|wip(?:e[sd]?|ing)|delet(?:e[sd]?|ing)|overwrite|destroy|lose (?:my|the)|which (?:drive|disk))\b|\/dev\//i.test(q) ||
    /\b(?:re)?format(?:s|ted|ting)?\s+(?:(?:the|a|my|this|that|your|selected|hard|entire|external|target)\s+)*(?:usb|drives?|disks?|ssd|hdd|partitions?|volumes?|it|everything|windows)\b/i.test(q) ||
    /\b(?:disk|drive|usb|partition|volume|ssd|hdd)\b.*\b(?:re)?format(?:ted|ting)\b/i.test(q) || /^(?:re)?format$/.test(q);
}

// Only canonical labels may enter session storage.
const services = ['Nginx', 'PostgreSQL', 'Nextcloud', 'Apache', 'MariaDB', 'MySQL', 'Redis', 'Docker', 'Podman', 'Kubernetes', 'Samba', 'Plex', 'Jellyfin', 'VPN', 'WireGuard', 'SSH', 'DNS', 'PHP', 'web server', 'file server', 'mail server', 'database', 'hosting'];
export function editionGuide(q, state) {
  const has = re => re.test(q);
  const c = state.setup ||= {};
  const image = Object.keys(images).find(k => q.split(/[\s"'()\/\\]+/).includes(images[k]));
  const old = has(/founder|forky|2026-12-12/);
  const alpha = has(/2027|alpha|trixie/);
  const headless = /\bserver\b|headless|serial console|115200|home ?lab|without (?:a )?(?:screen|monitor|display|desktop)/.test(q.replace(/\b(?:web|file|mail|database|media|game|print|dns|vpn) server\b/g, ''));
  const graphical = has(/\bdesktop\b|gnome|graphical|calamares|everyday use|web browsing/) && !has(/without (?:a )?desktop/);
  const physical = has(/physical|bare[ -]?metal|real (hardware|computer)|\b(?:pc|laptop|computer|notebook)\b/);
  const vm = has(/\bvms?\b|virtual machines?|virtualbox|vmware|qemu|hyper-v/);
  const usb = has(/usb|flash drive|thumb drive|bootable (media|stick)|rufus|etcher|ventoy/);
  const verify = has(/sha.?256|sha.?512|checks?um|verif|hash|signature|signing key|fingerprint|\.iso\b/);
  const active = c.active && !state.paused;
  const serviceText = q.replace(/\bpostgres\b/g, 'postgresql');
  const workload = services.filter(name => new RegExp(`\\b${name}s?\\b`, 'i').test(serviceText));
  const changing = usb || verify || (!workload.length && has(/\binstall(?:ing|ation)?\b/)) || has(/\b(?:downloads?|updates?|upgrades?|requirements?|secure boot|known issues|roadmap|firmware|uefi|checklist|compare|which edition|projects?|bridge|hermes|talk|mann memory)\b/);
  const production = has(/\b(?:production|prod|live workload|live deployment|go live)\b/) ||
    active && !changing && (c.intent === 'production' || workload.length > 0);
  const explicit = old || alpha || image || has(/mi[ -]?linux|\bisos?\b/);
  if (!explicit && !usb && !verify && !(production && workload.length) && (has(projects) || (state.product !== 'MI Linux' && !production && !headless && !graphical))) {
    c.active = false;
    return;
  }
  if (has(/^(pause|change topic|share|skip)$/)) return;
  const risky = diskRisk(q);
  if (!explicit && !headless && !graphical && !vm && !usb && !verify && !production && !risky &&
      !has(/\binstall(?:ing|ation)?\b|\bdownloads?\b|try (it|this)|live trial|live session|without installing|secure boot|firmware|uefi|bare[ -]?metal|physical (system|machine|hardware|computer)|known issues|which (one|version|edition)|\beditions\b|\bdebian\b|roadmap|latest release|what can i (get|try)|available (now|today)|where .*get it|daily driver|disk encryption|security updates|\bapt\b|\bupdates?\b|\bupgrad/)
      && !(physical && has(/put|run|use|work|support|compatible|boot/)) && !(active && !has(/projects|github|assistant|pc build|what did i|repeat my/)) && !(q === 'resume' && c.active)) return;

  state.paused = false;
  c.active = true;
  if (physical !== vm) c.where = vm ? 'VM' : 'physical computer';
  if (has(/windows|powershell/)) c.os = 'Windows';
  else if (has(/mac ?os|\bmac\b/)) c.os = 'macOS';
  else if (/\blinux\b|sha256sum/.test(q.replace(/mi[ -]?linux/g,''))) c.os = 'Linux';
  const selected = image || (old && !alpha ? 'Founder' : headless !== graphical ? (headless ? 'Server' : 'Desktop') : '');
  if (selected && c.edition !== selected || alpha && c.edition === 'Founder') {
    c.edition = selected;
    c.file = false;
  }
  if (image) c.file = true;
  const ed = c.edition;
  const isOld = ed === 'Founder';
  const isServer = ed === 'Server';
  const install = isOld ? 'founderUSB' : ed ? ed+'Install' : 'alphaInstall';
  const download = isOld ? 'founderISO' : ed ? ed+'ISO' : 'alpha';
  const validation = isOld ? 'verify' : 'alphaVerify';
  const links = [install, download, validation];
  const reply = (answer, links, buttons = [], intent = '') => {
    c.intent = intent;
    const targets = [...new Set(links.map(key => key === 'help' ? install : key))];
    return {answer, links: targets, buttons, topic:'linux-'+download, mode:'guide'};
  };
  const setup = ed || c.where ? `${isOld ? 'Founder Preview' : ed || 'MI Linux'}${c.where ? ' on a '+c.where : ''}: ` : '';
  const pending = c.intent;
  const more = active && has(/^(?:(?:please |can you |could you )*(?:give me |show me |tell me )?(?:more(?: info(?:rmation)?| details)?|simpler|explain (?:that|it)|walk me through it|show technical details)(?: please)?)$/);
  const clarify = selected || alpha || physical || vm || more || has(/^(yes|no|resume)$/);
  if (has(/no serial|without (?:a )?serial|(?:dont have|do not have|lack).*serial/) || pending === 'console' && q === 'no') c.console = 'no';
  else if (has(/(?:have|access to|using) (?:a )?serial/) || pending === 'console' && q === 'yes') c.console = 'yes';
  if (has(/\.iso\b/) && !image) {
    c.file = false;
    return reply('I can’t match that filename to a published ISO. Stop and check the original name on the download page. Share only the ISO filename, not its folder.', [ed ? download : 'download','help'], [], 'verify');
  }
  if (risky)
    return reply(setup+safety+' Installation can erase personal files and other operating systems. I can’t choose a drive for you.', [install]);
  if (production) {
    if (isOld) return reply(setup+founder+' Founder Preview is not intended for production.', ['founderRelease','security'], [], 'production');
    if (workload.length) c.workload = workload;
    else if (pending !== 'production') delete c.workload;
    const apps = c.workload?.join(', ');
    const advice = apps ? `I can’t confirm production compatibility for ${apps}. Check the required versions and dependencies. ` : '';
    return reply(setup+advice+'Alpha 1 is still being tested. Before moving a live workload, check your applications, security updates, backups and recovery process on a separate system. Keep a verified backup and a plan to restore your previous setup. '+(isServer ? server+' ' : '')+(apps || pending === 'production' ? '' : 'Which services do you plan to run?'), [install,'updates','security'], [], 'production');
  }
  if (old && alpha && verify) return reply('No. Do not use Founder checksums for Alpha. '+check, ['alphaVerify',download]);
  const nextTask = has(/install|require|secure boot|compatib|issue|update|download|production|which one/);
  if (verify || !usb && !nextTask && pending === 'verify' && (clarify || has(/windows|mac|linux|powershell|file|match/))) {
    const ask = !c.file && !c.os ? 'Tell me the ISO filename and whether you’re using Windows, macOS or Linux. I’ll point you to the verification steps for that download.' : !c.file ? 'What’s the ISO filename? Leave out the folder.' : !c.os ? 'Are you using Windows, macOS or Linux?' : '';
    if (!ed) return reply(ask || 'Which edition did you download?', ['download'], c.os ? [] : systems, 'verify');
    const gap = !isOld && c.os && c.os !== 'Linux';
    const info = isOld ? 'Compare the full SHA256 and exact byte count with Founder Preview only. Stop if either differs.' : gap ? `On ${c.os}, use ${c.os === "Windows" ? "Get-FileHash in PowerShell" : "shasum -a 256 in Terminal"} and compare the full SHA256 with the signed list for your edition. Commands were checked on Linux, not natively on ${c.os}. Stop and get help if any check fails.` : check;
    return reply(setup+info+' '+ask, [validation,download,...(gap ? ['help'] : [])], c.os ? [] : systems, 'verify');
  }
  if (usb || pending === 'usb' && clarify && !nextTask) {
    if (!ed) return reply('Which download do you have — Desktop 2027.1, Server 2027.1 or Founder Preview? The steps depend on the image. Writing a USB erases the selected drive.', ['download'], [...choices,'Founder Preview'], 'usb');
    return reply(setup+(isOld ? 'Verify the Founder SHA256 and file size first, then follow the Founder Preview USB guide. ' : 'Verify the signed checksum list and ISO before writing the whole image to a spare USB. Follow the installation guide, checking the drive model and capacity before confirming. ')+safety, [install,validation,'help'], [], 'usb');
  }
  if (isOld) return reply(founder+' Use its own verification files and USB guide. A direct upgrade to 2027.1 hasn’t been verified.', has(/issues|notes|retest/) ? ['founderIssues','founderRelease'] : links, ['How do I verify this ISO?', 'Founder USB', 'Founder checklist']);
  if (has(/secure boot/) || more && pending === 'boot') return reply(setup+'Our VM tests used Secure Boot turned off inside the virtual machine. Leave your computer’s firmware settings unchanged.', [install,'alphaIssues'], [], 'boot');
  if (has(/security|updates?|upgrad|channel|\bapt\b/) || more && pending === 'updates') return reply(setup+'Alpha 1 updates are manual. Use an isolated network for outbound updates. Run sudo apt update. Stop on errors, including signature warnings. Otherwise run sudo apt upgrade, review changes before confirming and restart before accepting incoming connections. '+(isServer ? server : 'Public enrollment in the signed update channel hasn’t opened.'), ['updates','security',install], [], 'updates');
  if (has(/issues|compatib|hardware test|tested|firmware|encrypt|wont boot|problems|minimum|\bram\b/) || more && pending === 'issues') return reply(setup+support+' Published installation tests cover VMs. Neither image includes non-free firmware. Check your devices first. Hardware, encryption and minimum memory and storage requirements are still being tested. '+(isServer ? server : needs), ['alphaIssues',install], [], 'issues');
  if (has(/roadmap|next release|release date/)) return reply('Alpha 1 is available now. Desktop and Server advance separately based on testing. Quarterly reviews don’t guarantee new releases.', ['roadmap',download]);
  if (has(/which (one|version|edition)|compare|difference/) || headless && graphical) return reply('Choose Desktop if you want a graphical workspace. Choose Server if you plan to manage the system from the command line. Would you like help checking your setup?', ['DesktopISO','ServerISO'], choices, 'compare');
  if (!ed) {
    const pc = physical || vm || has(/install|put it on/);
    return reply((pc ? 'Yes. ' : '')+support+' '+(pc ? '' : 'Both editions are available now on Debian 13 Stable. Desktop has a live GNOME workspace. Server uses the command line. ')+(has(/try|live session/) ? 'You can try Desktop before installing. ' : '')+'Are you setting up Desktop or Server?', pc ? [install,'alpha','alphaVerify'] : ['alpha',install,'alphaVerify'], choices, 'choose');
  }
  const consoleCheck = isServer && !c.console;
  const details = isServer ? server+(c.console === 'no' ? ' Without console access, ask for help before starting. Other setups are still being tested.' : '') : 'Try the live GNOME session and check your display, Wi-Fi and sound before opening the graphical Calamares installer.';
  const environment = c.where === 'VM' ? ' Create a new 64-bit UEFI VM with a blank virtual disk. Attach the verified ISO, install offline, disconnect the ISO and restart. Leave your computer’s firmware settings unchanged. Keep incoming connections blocked until updated.' : c.where ? ' Verify the ISO and back up first. Check storage and network detection. Identify the drive by model and capacity. Stop if unsure.' : '';
  const statement = has(/support|can i|can it/) ? support+' ' : '';
  return reply(statement+setup+needs+' '+details+environment+(consoleCheck ? ' Do you have access to a serial console?' : ''), c.console === 'no' && isServer ? [install,'help',download] : links, consoleCheck ? ['Yes','No'] : c.where ? ['How do I verify this ISO?'] : ['Physical computer','Virtual machine'], consoleCheck ? 'console' : 'setup');
}
