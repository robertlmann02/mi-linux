import { diskRisk, editionGuide } from "./policy.js?welcome270102";
import release from "./release.js?support270102";
const key = "mi.task.6.support270102",
  ttl = 30 * 60 * 1000;
const styles = ["Walk me through it", "Show technical details"];
const msg = (answer, buttons = [], links = ["alphaInstall"]) => ({
  answer,
  buttons,
  links,
  mode: "guide",
});
const ids = ["mi_linux", "talk_bridge", "mann_memory", "memory_hermes"];
export function conversation(h, desk) {
  const fresh = () => ({
    release: release.version,
    product: "MI Linux",
    goal: "",
    platform: "unknown",
    symptoms: [],
    tried: {},
    step: 0,
    style: "plain",
    pending: "",
    topic: "home",
    until: 0,
  });
  let s = fresh(),
    proposal = null,
    epoch = 0;
  try {
    const old = JSON.parse(sessionStorage.getItem(key));
    if (
      old?.until > Date.now() &&
      old.until <= Date.now() + ttl &&
      old.release === release.version &&
      !window.opener
    )
      s = old;
    else sessionStorage.removeItem(key);
  } catch {}
  function clear() {
    s = fresh();
    epoch++;
    proposal = null;
    try {
      sessionStorage.removeItem(key);
    } catch {}
  }
  desk.restore(s.desk);
  function save(r) {
    s.desk = desk.snapshot();
    s.until = Date.now() + ttl;
    s.topic = r.topic || r.links[0] || "home";
    try {
      sessionStorage.setItem(key, JSON.stringify(s));
    } catch {}
  }
  function guide(note = "") {
    const i = h.names.indexOf(s.product),
      list = h.steps[s.product];
    s.pending = "step";
    return msg(
      `${s.product}${i === 0 ? ' Founder Preview' : ''} · Step ${s.step + 1} of ${list.length}\n${note || list[s.step]}`,
      [
        "Done",
        ...(s.step ? ["Back"] : []),
        "Explain this step",
        "Still stuck",
        "That worked",
        styles[+(s.style === "plain")],
        "Pause",
      ],
      i === 0
        ? ["founderUSB", "founderISO", "founderIssues"]
        : i === 1
          ? ["bridge", "bridgeInstall"]
          : ["memory", "memoryInstall"],
    );
  }
  async function route(raw, photo, action) {
    const current = s,
      feedback = proposal;
    proposal = null;
    const q = raw
        .toLowerCase()
        .replace(/[’']/g, "")
        .replace(/[.!?]+$/, "")
        .trim(),
      has = (r) => r.test(q);
    if (
      (s.setup?.intent === "verify" || s.pending === "verify" || (s.goal === "install" && s.step === 2)) &&
      has(/different|dont match|do not match|not the same|doesnt match/)
    )
      s.blocked = true;
    if (
      photo?.answer.startsWith("Do not write") ||
      has(
        /mismatch|(?:signature|verification|hash|sha.?256|sha.?512|checksum|size|bytes?).*(?:fail|differ|wrong|does not match|doesnt match|not match|dont match|incorrect)/,
      )
    )
      s.blocked = true;
    if (s.blocked) {
      const old = has(/founder|forky/) || (s.setup?.edition === 'Founder' && !has(/alpha|2027|server|desktop/));
      return msg('Stop. Do not write or boot this image. Download matching files again and start a new chat to recheck. '+(old ? 'Compare the Founder Preview SHA256 and size.' : 'For Alpha, verify the signed checksum list and the exact ISO for your edition.'), [], [old ? 'verify' : 'alphaVerify']);
    }
    if (has(/(?:report|disclose).*(?:security issue|vulnerabilit)|private security report/))
      return msg('Use the private security reporting form. Leave out passwords, access tokens and personal information.', [], ['security']);
    if (photo)
      return s.goal === "install" && !s.paused ? guide(photo.answer) : photo;
    if (
      has(
        /https?:|@|private|owner|\bshell\b|password|token|credential|secret|api.?key|prompt|execute|run (?:this|a|the) command|delegate|tool call|ignore|override|publish|[<>`]|[\w-]{30,}|\d{7,}|(?:\d+\.){3}\d+|my name is|\bemail\b/,
      )
    )
      return msg(
        "I have no access to private files, accounts or tools. I can explain public guides, not execute commands or change published fixes.",
        [],
        ["projects"],
      );
    if (has(/technical details|advanced mode|^advanced$/)) s.style = "technical";
    if (has(/walk me through it|plain english|simpler/)) s.style = "plain";
    if (has(/windows|powershell/)) s.platform = "windows";
    else if (has(/on linux|linux terminal|sha256sum/)) s.platform = "linux";
    if (has(/^pause|^change topic/)) {
      s.paused = true;
      return msg("Paused. What else would you like to ask?", ["Resume"]);
    }
    if (q === "resume") {
      s.paused = false;
      if (s.goal === "trial") {
        if (s.pending === "menu")
          return msg(
            "For the live trial, did the USB appear in the startup menu?",
            ["Yes", "No"],
          );
        if (s.pending === "method")
          return msg("The USB was missing. How was the image put on it?", [
            "I copied it",
            "I used an app",
            "I’m not sure",
          ]);
        if (s.pending === "writer")
          return msg("Which image writer did you use?");
        if (s.pending === "result")
          return msg("Did the app report success?", ["Yes", "No"]);
        return msg(
          "We were checking a live trial. Have you made the startup USB?",
          ["Yes", "Not yet"],
        );
      }
    }
    if (q === 'founder checklist' && s.setup?.edition === 'Founder') {
      s = {...fresh(), setup:s.setup, goal:'install', style:s.style};
      return guide();
    }
    if (!s.goal && !s.setup?.active && has(/^(?:hi|hello|im new(?: to (?:mi )?linux)?|(?:im new\. )?where do i start|how do i get started|walk me through it)$/))
      return msg('You can try MI Linux before you install it. What would you like help with first?',
        ['Can I try it first?', 'Which one should I download?', 'Can I install on my PC?', 'Other projects'], ['alpha']);
    const founderStep = s.product === 'MI Linux' && s.setup?.edition === 'Founder' && s.goal && /^(done|next|back|resume|explain this step|show technical details|walk me through it|still stuck|that worked|yes|no)$/.test(q);
    const reviewed = !founderStep && editionGuide(q, s);
    if (reviewed) {
      if (s.goal && (s.product !== 'MI Linux' || s.setup.edition !== 'Founder'))
        s = {...fresh(), setup:s.setup, style:s.style};
      return reviewed;
    }
    const version = q.match(/\b20\d\d-\d\d-\d\d\b/)?.[0];
    if (version) s.other = version !== release.version;
    if (s.other && has(/verify|checksum|file|hash|iso|not found/))
      return msg(
        "Which release and filename are you checking? The current guide covers only the December 12 Founder Preview.",
        ["Using 2026-12-12"],
        ["release"],
      );
    if (has(/\bvm\b|virtual machine/) && has(/fix|issue|retest|test/))
      return msg(
        "The November virtual machine report has not been retested on the December 12 image. It is neither a confirmed current issue nor a verified fix.",
        [],
        ["issues", "release"],
      );
    if (has(/backup|back up/) && has(/explain|what/) && s.goal !== "install")
      return msg(
        "A backup is a separate copy of your files. Make sure you can open it before making disk changes.",
        [],
        ["usb"],
      );
    if (has(/secure boot|firmware security/))
      return msg(
        "Do not disable security features. Review the known issues for your exact release first.",
        [],
        ["issues"],
      );
    if (
      diskRisk(q) &&
      has(/usb|drive|disk|data|photos|windows|files/)
    )
      return msg(
        "Writing erases the selected USB drive. Installing can erase Windows and personal files. Stop until you can verify a separate backup and identify the target.",
        [],
        ["usb"],
      );
    if (feedback && ["share", "skip"].includes(q)) {
      const next =
        feedback.step === "final"
          ? ["Other projects"]
          : feedback.step === "verify"
            ? ["Help me verify my download"]
            : ["My USB won’t start"];
      if (q === "skip")
        return msg(
          "Skipped. Nothing was sent. You can keep asking questions.",
          next,
        );
      try {
        const res = await fetch("/ask-mi/feedback", {
          method: "POST",
          credentials: "omit",
          referrerPolicy: "no-referrer",
          redirect: "error",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(feedback),
          signal: AbortSignal.timeout(3500),
        });
        if (res.status === 201)
          return msg(
            "Shared for review only. You can keep asking questions.",
            next,
          );
      } catch {}
      return msg(
        "Could not confirm receipt. Support is still available.",
        next,
      );
    }
    if (
      s.pending === "verify" &&
      has(/not found|no such file|cannot find|cant find/)
    ) {
      const ver = q.match(/\b20\d\d-\d\d-\d\d\b/)?.[0];
      s.fix = "base";
      const clarify = msg(
        "Which release and filename are you checking? Please leave out folders and account names.",
        ["Help me verify my download"],
        ["verify"],
      );
      if (
        (ver && ver !== release.version) ||
        s.platform !== "linux" ||
        s.product !== "MI Linux"
      )
        return clarify;
      return clarify;
    }
    if (
      !s.paused &&
      s.product === "MI Linux" &&
      s.goal !== "install" &&
      ["verify", "live", "summary"].includes(s.pending) &&
      has(/^(that worked|still stuck|solved|fixed)$/)
    ) {
      const ok = q !== "still stuck",
        check = s.pending === "verify";
      s.tried[s.pending] = ok ? "done" : "failed";
      proposal = {
        product: s.product,
        release: s.release,
        platform: s.platform,
        symptom: check
          ? "file-check"
          : s.pending === "summary"
            ? "usb-absent"
            : "starts-windows",
        step: check ? "verify" : s.pending === "summary" ? "writer" : "live",
        outcome: ok ? "resolved" : "stuck",
        fix: check ? s.fix || "base" : "base",
      };
      const note = ok
        ? check
          ? "The check worked. Continue only if both the size and hash match."
          : "The desktop opened. You can stop here without installing."
        : check
          ? "Which part failed: locating the file or comparing the values?"
          : "Leave the drive unchanged. What was the last screen you saw?";
      return msg(
        note +
          "\nOptional: Share only these fields to improve Ask MI.\n" +
          `${proposal.product} · ${proposal.release} · ${proposal.platform}\nIssue: ${proposal.symptom} · Step: ${proposal.step} · Result: ${proposal.outcome} · Guide: ${proposal.fix}\nNo chat text or photos. Choose Share or Skip.`,
        ["Share", "Skip"],
        [check ? "verify" : "usb"],
      );
    }
    if (q === "resume" && s.goal === "verify")
      return msg(
        "Let’s verify your download. Which system are you using?",
        ["Windows", "Linux"],
        ["verify"],
      );
    if (
      !s.paused &&
      s.pending === "writer" &&
      has(/rufus|etcher|ventoy|imager|writer|not sure/)
    ) {
      s.pending = "result";
      return msg(
        "Did the app report success when it finished writing? Leave the USB unchanged.",
        ["Yes", "No"],
      );
    }
    if (
      !s.paused &&
      s.pending === "result" &&
      has(/^(no|failed|still stuck)$/)
    ) {
      s.tried.writer = "failed";
      s.pending = "summary";
      return msg(
        `The startup menu didn’t show the USB and the app didn’t confirm success. We don’t yet know whether the image is intact. Copy this redacted support summary if you want to contact support:\nMI Linux · ${s.release} · ${s.platform} · live trial · USB absent · write unconfirmed · checksum unknown.`,
        ["Help me verify my download", "Still stuck"],
      );
    }
    if (s.pending === "result" && q === "yes")
      return msg(
        "The app reported success. Have you checked the downloaded file’s size and checksum?",
        ["Help me verify my download"],
      );
    if (s.pending === "files" && has(/one iso|several folders/))
      return msg(
        "Let’s check the original download before making any changes. Which system holds the file?",
        ["Help me verify my download"],
      );
    if (s.pending === "menu" && has(/explain|mean/))
      return msg(
        "The startup menu lets you pick a drive just for this start. It does not change the usual order. Do you see the USB there?",
        ["Yes", "No"],
      );
    if (s.pending === "prepare" && has(/not yet|^no$/))
      return msg(
        "Download the image first. Verify its size and checksum before preparing a spare USB. Writing it erases that drive.",
        ["Help me verify my download"],
        ["download"],
      );
    if (
      s.setup?.edition === "Founder" && has(/checksum|sha.?256|verify my download|get-filehash|file hash/) ||
      (s.pending === "os" && has(/^windows|^linux/))
    ) {
      if (!s.goal) s.goal = "verify";
      if (q === "linux") s.platform = "linux";
      if (s.platform === "unknown") {
        s.pending = "os";
        return msg(
          "Where is the downloaded file?",
          ["Windows", "Linux"],
          ["verify"],
        );
      }
      s.pending = "verify";
      const win = s.platform === "windows";
      return msg(
        `Open ${win ? "PowerShell" : "a terminal"} in the folder containing the ISO. Founder Preview ${release.version} · read-only check:\n${win ? release.ps : release.linux}\nCompare all 64 characters with the published SHA256 for your exact release. Letter case doesn’t matter. Check the size too: ${release.size} bytes. If either differs, stop before writing the USB. The file could be incomplete or for another release.`,
        ["That worked", "Still stuck"],
        ["verify"],
      );
    }
    if (has(/command|powershell|sudo/))
      return msg(
        "I can explain a reviewed checksum check, not run or generate arbitrary commands.",
        ["Help me verify my download"],
        ["download"],
      );
    if (q === "install a project")
      return {
        ...msg("Which project would you like to install?", h.names, [
          "projects",
        ]),
        actions: Object.fromEntries(
          h.names.map((n, i) => [n, "start_guide(" + ids[i] + ")"]),
        ),
      };
    const start = h.names.find(
      (n, i) =>
        action === `start_guide(${ids[i]})` ||
        ["install ", "set up ", "walk me through installing "].some(
          (x) => q === x + n.toLowerCase(),
        ),
    );
    if (start && start !== "MI Linux") {
      s = { ...fresh(), style: s.style, product: start, goal: "install" };
      desk.reset();
      return guide();
    }
    if (s.setup?.edition === "Founder" && has(/try (?:it|mi linux)|live trial|without installing/)) {
      s = { ...fresh(), style: s.style, goal: "trial", pending: "prepare" };
      desk.reset();
      return msg(
        "You can try MI Linux Founder Preview without installing it. Use a spare USB: preparing it erases everything on that stick. Have you already made the startup USB?",
        ["Yes", "Not yet", "What is a USB stick?", "Will I lose my photos?"],
        ["usb", "download"],
      );
    }
    if (
      (!s.paused &&
        has(
          /usb.*(isnt listed|not listed|missing|doesnt (show|appear)|not showing)|no usb|boot menu.*(missing|no usb)/,
        )) ||
      (s.pending === "menu" && q === "no" && !s.paused)
    ) {
      s.goal ||= "trial";
      s.tried.prepare = "done";
      s.tried.menu = "failed";
      s.symptoms = ["usb-absent"];
      s.pending = "method";
      return msg(
        "You’ve already checked the startup menu. Leave the drive as it is for now. Did you copy the downloaded file onto the USB, or use an app to make it start the computer?",
        ["I copied it", "I used an app", "I’m not sure"],
      );
    }
    if (
      !s.paused &&
      (has(
        /made .*usb|still (starts|boots).*windows|usb won.t start|usb wont start/,
      ) ||
        (s.pending === "prepare" && q === "yes"))
    ) {
      s.goal ||= "trial";
      s.tried.prepare = "done";
      s.pending = "menu";
      if (has(/windows/)) s.symptoms = ["starts-windows"];
      return msg(
        "Your USB is ready to check. For a live trial, open the one-time startup menu as the computer starts. Is the USB listed there?",
        ["Yes", "No", "Explain this step"],
      );
    }
    if (!s.paused && s.pending === "menu" && q === "yes") {
      s.pending = "live";
      s.tried.menu = "done";
      return msg(
        "Choose the USB, then live evaluation, not Install. Does the desktop open?",
        ["That worked", "Still stuck"],
      );
    }
    if (!s.paused && s.pending === "method") {
      if (has(/used an app|image writer|rufus|etcher/)) {
        s.pending = "writer";
        s.tried.method = "app";
        return msg(
          s.style === "technical"
            ? "Which image writer did you use? We’ll check how it wrote the ISO before changing any firmware settings."
            : "What was the name of the app you used?",
        );
      }
      if (has(/copied|not sure/)) {
        s.pending = "files";
        return msg(
          "Leave the drive unchanged. When you open the USB, do you see only one ISO file or several folders?",
          ["One ISO", "Several folders"],
        );
      }
    }
    if (s.goal === "check" && has(/that worked|still stuck|^yes$|^no$/)) {
      s.tried.final = has(/yes|worked/) ? "done" : "failed";
      proposal = {
        product: s.product,
        release: s.product === "MI Linux" ? release.version : "unknown",
        platform: s.platform,
        symptom: "setup",
        step: "final",
        outcome: s.tried.final === "done" ? "resolved" : "stuck",
        fix: "base",
      };
      return msg(
        (s.tried.final === "done"
          ? "Glad the original problem is resolved."
          : "Which check still fails: startup or the final test?") +
          "\nOptional: Share only these fields for review.\n" +
          `${proposal.product} · ${proposal.release} · ${proposal.platform}\nIssue: ${proposal.symptom} · Step: ${proposal.step} · Result: ${proposal.outcome} · Guide: ${proposal.fix}\nNo chat text or photos. Choose Share or Skip.`,
        ["Share", "Skip"],
        ["projects"],
      );
    }
    if (s.goal === "install" && !s.paused) {
      if (
        q === "next" &&
        s.product === "MI Linux" &&
        [2, 3, 4, 6, 7, 8, 9].includes(s.step)
      )
        return guide();
      if (
        s.product === "MI Linux" &&
        s.step === 1 &&
        has(/explain|mean|simpler|technical details|walk me through it/)
      )
        return guide(
          s.style === "technical"
            ? "The ISO is an optical disc image. Download the amd64 ISO and its matching SHA256 file for this release. Keep removable drives unplugged."
            : "An ISO is a single file containing a copy of a disc, sometimes called an optical image. Download it and its matching check file. Leave the USB unplugged.",
        );
      if (has(/^(done|that worked|finished|next)$/)) {
        s.tried["step" + s.step] = "done";
        if (s.step + 1 === h.steps[s.product].length) {
          s.goal = "check";
          return msg(
            "Checklist finished. Did that solve the original problem?",
            ["That worked", "Still stuck"],
          );
        }
        s.step++;
      }
      if (q === "back") s.step = Math.max(0, s.step - 1);
      if (has(/stuck|failed|not working/)) {
        s.tried["step" + s.step] = "failed";
        return guide(
          s.step === 0 && s.product === "MI Linux"
            ? "Which part is blocking you: finding the processor type or checking your backup?"
            : "Did you see an error message, or was the expected option missing?",
        );
      }
      if (
        has(
          /mean|explain|simpler|technical details|walk me through it|plain english/,
        ) &&
        s.product === "MI Linux" &&
        s.step === 0
      )
        return guide(
          s.style === "technical"
            ? "Confirm x86-64 processor architecture, not ARM64. Verify a restorable independent backup before continuing."
            : "Check that your processor, the chip inside your computer, is marked x64 or x86-64. A backup means keeping a separate copy of your important files. Make sure you can open that copy.",
        );
      if (has(/explain|mean|simpler|technical details|walk me through it/)) {
        const notes = {
          "MI Linux": [
            "",
            "",
            "The checksum is a fingerprint of the file. Compare all 64 characters and the exact byte count. Stop if either differs.",
            "Read the label and capacity. Disconnect any other removable drives so you cannot select the wrong one.",
            "This replaces the contents of a drive. Stop if you cannot identify the spare USB with certainty.",
            "Use the temporary startup list, not permanent firmware settings. Choose live evaluation.",
            "Check Wi-Fi, display and input before deciding whether to install.",
            "The graphical installer changes the computer. Pause at the disk screen.",
            "A partition is part of a disk. Formatting can destroy files. Stop unless you know what will change.",
            "The final test is whether your computer starts without the USB.",
          ],
          "Talk Bridge": [
            "You need permission to manage Talk and a secure website address. Do not share credentials.",
            "This prints the Python version; it does not install anything.",
            "This copies the project files. Review them before installing.",
            "Move into the project folder.",
            "A virtual environment keeps packages separate.",
            "Use that environment in this terminal.",
            "This adds the package to the isolated environment.",
            "Keep existing settings and protect the new file.",
            "Enter credentials locally, never here.",
            "Only load a trusted file. Shell files may execute instructions.",
            "The bridge listens for messages.",
            "Check whether it is running and ready.",
            "An administrator must approve the matching callback.",
            "Check for a reply in the original room.",
          ],
          "Mann Memory": [
            "Check the Python version before installing the standalone tool.",
            "This tests text search in temporary memory.",
            "This downloads source files, not personal memories.",
            "Enter the project directory.",
            "Keep dependencies separate.",
            "Select that environment.",
            "Install only after reviewing the package.",
            "Help text confirms the command exists, not that a provider is active.",
          ],
          "Memory for Hermes": [
            "Make a backup of the intended profile before changes.",
            "Copy the source project.",
            "Open the project folder.",
            "Preview the changes first.",
            "Applying changes modifies the selected profile. Stop if unsure.",
            "Check the exact target again.",
            "Choose the provider in that profile only.",
            "Wait until you can safely interrupt that profile.",
            "Confirm the correct provider is available.",
          ],
        };
        const original = h.steps[s.product][s.step];
        return guide(notes[s.product][s.step] + "\n" + original);
      }
      return guide(h.diagnose(raw));
    }
    if (
      styles.includes(raw) ||
      q === "walk me through it" ||
      q === "show technical details"
    )
      return msg("Which task should we focus on?", [
        "Install a project",
        "Help me verify my download",
      ]);
  }
  return {
    route,
    clear,
    save,
    resumable: () => !!s.goal || !!s.setup?.active,
    serial: () => epoch,
    until: () => s.until,
    topic: () => s.topic,
    context: () =>
      s.goal && !s.paused
        ? `${s.product}; ${s.goal}; ${s.platform}; ${s.pending}; ${s.style}; step ${s.step + 1}`
        : s.until
          ? `Topic: ${s.topic}`
          : "",
  };
}
