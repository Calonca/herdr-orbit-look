export const gpuScript = (root = "") => `
r() { x=-; { read -r x <"$1"; } 2>/dev/null; [ -n "$x" ] || x=-; }
found=
for d in ${root}/sys/class/drm/card*/device; do
  [ -e "$d/gpu_busy_percent" ] || continue
  r "$d/power/runtime_status"; line="card $d $x"; state=$x
  r "$d/power/control"; line="$line $x"
  case $state in suspended|suspending|resuming) echo "$line"; continue;; esac
  r "$d/gpu_busy_percent"; line="$line $x"; [ "$x" = - ] || found=1
  for f in vram_used vram_total gtt_used gtt_total; do r "$d/mem_info_$f"; line="$line $x"; done
  echo "$line"
done
if [ -z "$found" ]; then
  PATH="$PATH:/opt/bin"
  if command -v nvidia-smi >/dev/null 2>&1; then
    awake= asleep= control=on
    for d in ${root}/sys/bus/pci/drivers/nvidia/*:*; do
      [ -e "$d" ] || continue
      r "$d/power/control"; [ "$x" = auto ] && control=auto
      r "$d/power/runtime_status"
      case $x in suspended|suspending|resuming) asleep=1;; *) awake="$awake\${awake:+,}\${d##*/}";; esac
    done
    echo "nvidia $control"
    if [ -z "$asleep" ] || [ -n "$awake" ]; then
      [ -d /usr/lib64-nvidia ] && export LD_LIBRARY_PATH="\${LD_LIBRARY_PATH:+$LD_LIBRARY_PATH:}/usr/lib64-nvidia"
      timeout 3 nvidia-smi \${asleep:+-i "$awake"} --query-gpu=utilization.gpu,memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null
    fi
  fi
fi
true`;

const number = (s) => (/^\d+$/.test((s ?? "").trim()) ? Number(s) : null);
const memory = (used, total) => (used !== null && total ? { used, total } : null);

export const FILES = ["gpu_busy_percent", "mem_info_vram_used", "mem_info_vram_total", "mem_info_gtt_used", "mem_info_gtt_total"];
export const asleep = (state) => /^(suspended|suspending|resuming)$/.test((state ?? "").trim());

export function cardOf(values, sleeps) {
  const [busy, used, total, sharedUsed, sharedTotal] = values.map(number);
  return { busy: busy === null ? null : Math.min(1, busy / 100), own: memory(used, total), shared: memory(sharedUsed, sharedTotal), sleeps };
}

export function readCards(text) {
  const out = { found: [], folders: [], nvidia: false };
  let sleeps = false;
  for (const line of (text ?? "").split("\n")) {
    const f = line.trim().split(/\s+/);
    if (f[0] === "card" && f.length >= 4) {
      out.folders.push({ path: f[1], sleeps: f[3] === "auto" });
      if (!asleep(f[2])) out.found.push(cardOf([...f.slice(4), "", "", "", "", ""].slice(0, 5), f[3] === "auto"));
    } else if (f[0] === "nvidia" && f.length === 2) {
      out.nvidia = true;
      sleeps = f[1] === "auto";
    } else if (out.nvidia && line.split(",").length === 3) {
      const [busy, used, total] = line.split(",");
      const bytes = (s) => (number(s) === null ? "" : String(number(s) * 1024 * 1024));
      out.found.push(cardOf([busy, bytes(used), bytes(total), "", ""], sleeps));
    }
  }
  return out;
}

export function choose(cards) {
  return cards.filter((c) => c.busy !== null).sort((a, b) => (b.own?.total ?? 0) - (a.own?.total ?? 0))[0] ?? null;
}
