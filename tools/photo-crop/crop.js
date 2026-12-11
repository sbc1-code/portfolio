const formats = [
  { name: "Square post", ratio: "1:1", w: 1, h: 1 },
  { name: "Portrait post", ratio: "4:5", w: 4, h: 5 },
  { name: "Vertical story", ratio: "9:16", w: 9, h: 16 },
  { name: "Widescreen slide", ratio: "16:9", w: 16, h: 9 },
];
const fileInput = document.querySelector("#photo");
const notice = document.querySelector("#notice");
const workspace = document.querySelector("#workspace");
const horizontal = document.querySelector("#horizontal");
const vertical = document.querySelector("#vertical");
const previews = document.querySelector("#previews");
let picture;
let selection = 0;

function cropFor(format) {
  const iw = picture.naturalWidth;
  const ih = picture.naturalHeight;
  const width = Math.min(iw, ih * format.w / format.h);
  const height = Math.min(ih, iw * format.h / format.w);
  const x = Math.max(0, Math.min(iw - width, horizontal.valueAsNumber / 100 * iw - width / 2));
  const y = Math.max(0, Math.min(ih - height, vertical.valueAsNumber / 100 * ih - height / 2));
  return { x, y, width, height };
}
function draw(canvas, crop, scale) {
  canvas.width = Math.max(1, Math.round(crop.width * scale));
  canvas.height = Math.max(1, Math.round(crop.height * scale));
  const ctx = canvas.getContext("2d");
  ctx.drawImage(picture, crop.x, crop.y, crop.width, crop.height, 0, 0, canvas.width, canvas.height);
}
function exportScale(crop) {
  return Math.min(1, Math.sqrt(16000000 / (crop.width * crop.height)));
}
function saveCrop(format) {
  if (!picture) return;
  const canvas = document.createElement("canvas");
  const crop = cropFor(format);
  draw(canvas, crop, exportScale(crop));
  canvas.toBlob(blob => {
    if (!blob) { notice.textContent = "Your browser could not export this crop."; return; }
    const link = document.createElement("a");
    const url = URL.createObjectURL(blob);
    link.href = url;
    link.download = "photo-" + format.w + "x" + format.h + ".png";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }, "image/png");
}
const views = formats.map(format => {
  const card = document.createElement("figure");
  const well = document.createElement("div");
  well.className = "preview-well";
  const canvas = document.createElement("canvas");
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", format.name + " crop");
  well.append(canvas);
  const caption = document.createElement("figcaption");
  const title = document.createElement("strong");
  title.textContent = format.name + " (" + format.ratio + ")";
  const dimensions = document.createElement("small");
  caption.append(title, dimensions);
  const save = document.createElement("button");
  save.textContent = "Save PNG";
  save.setAttribute("aria-label", "Save " + format.name.toLowerCase() + " as PNG");
  save.addEventListener("click", () => saveCrop(format));
  card.append(well, caption, save);
  previews.append(card);
  return { format, canvas, dimensions };
});
function render() {
  if (!picture) return;
  for (const { format, canvas, dimensions } of views) {
    const crop = cropFor(format);
    draw(canvas, crop, Math.min(1, 520 / Math.max(crop.width, crop.height)));
    const scale = exportScale(crop);
    dimensions.textContent = Math.max(1, Math.round(crop.width * scale)) + " × " + Math.max(1, Math.round(crop.height * scale)) + " px";
  }
}
horizontal.addEventListener("input", render);
vertical.addEventListener("input", render);
fileInput.addEventListener("change", async () => {
  const version = ++selection;
  const file = fileInput.files[0];
  picture = null;
  workspace.hidden = true;
  notice.textContent = "";
  if (!file) return;
  if (!["image/jpeg", "image/png", "image/webp"].includes(file.type) || file.size > 10 * 1024 * 1024) {
    notice.textContent = "Choose a JPEG, PNG or WebP up to 10 MiB.";
    return;
  }
  const url = URL.createObjectURL(file);
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    if (version !== selection) return;
    if (image.naturalWidth * image.naturalHeight > 24000000) {
      notice.textContent = "Choose a photo up to 24 megapixels.";
      return;
    }
    picture = image;
    horizontal.value = vertical.value = "50";
    workspace.hidden = false;
    render();
    notice.textContent = image.naturalWidth + " × " + image.naturalHeight + " px original";
  } catch {
    if (version === selection) notice.textContent = "This image could not be opened. Try a JPEG, PNG or WebP.";
  } finally {
    URL.revokeObjectURL(url);
  }
});
