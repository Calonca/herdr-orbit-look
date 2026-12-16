const PICTURES = /\.(png|jpe?g|webp)$/i;

// Copies the chosen picture into herdr-app's backgrounds/ and prints its name
// there. A path of the host's is under /run/host from a toolbox. A KDE
// wallpaper package (Name/contents/images/WxH.png) is named after the package.
const COPY = `
p=$1 home=$2
[ -e "$p" ] || p=/run/host$p
[ -e "$p" ] || { echo "can't read $1" >&2; exit 1; }
case "$p" in
  */contents/images/*) name=$(basename "$(dirname "$(dirname "$(dirname "$p")")")") ;;
  *) name=$(basename "\${p%.*}") ;;
esac
ext=$(printf %s "\${p##*.}" | tr A-Z a-z)
file=$(printf %s "$name" | tr -c 'A-Za-z0-9._-' -).$ext
mkdir -p "$home/backgrounds" && cp -f "$p" "$home/backgrounds/$file" && printf %s "$file"
`;

let picking = false;

export async function pickBackground() {
  if (picking) return;
  picking = true;
  try {
    const path = (await pickFiles({ prompt: "Use this picture" }))?.[0];
    if (!path) return;
    if (!PICTURES.test(path)) throw new Error("choose a png, jpg or webp picture");
    const c = await exec("sh", ["-c", COPY, "sh", path, appHome()]);
    if (c.code !== 0) throw new Error(c.stderr.trim() || "couldn't copy it");
    await apply({ background: `backgrounds/${c.stdout.trim()}` });
    await blurBackground();
  } finally {
    picking = false;
  }
}
import { apply, blurBackground } from "./layout.js";
import { appHome, exec, pickFiles } from "herdr";
