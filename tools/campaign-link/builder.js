const form = document.querySelector("#builder");
const result = document.querySelector("#result");
const output = document.querySelector("#url");
const notice = document.querySelector("#notice");
const historyKey = "portfolio_campaign_links_v1";
const tags = ["id", "source", "medium", "campaign", "term", "content"];

function build() {
  const values = new FormData(form);
  const address = values.get("destination").trim();
  const hasPort = /^(?:localhost|[\w.-]+\.[a-z]+):\d+(?:[/?#]|$)/i.test(address);
  const hasScheme = /^[a-z][a-z\d+.-]*:/i.test(address) && !hasPort;
  if (hasScheme && !/^https?:\/\//i.test(address)) throw new Error("Use an http or https page address.");
  const url = new URL(hasScheme ? address : "https://" + address);
  if (!url.hostname || url.username || url.password) throw new Error("Enter an ordinary web page address.");
  for (const key of [...url.searchParams.keys()]) {
    if (key.toLowerCase().startsWith("utm_")) url.searchParams.delete(key);
  }
  for (const tag of tags) {
    let value = values.get(tag).trim();
    if (values.has("normalize")) value = value.toLowerCase().replace(/\s+/g, "-");
    if (value) url.searchParams.set("utm_" + tag, value);
  }
  return url.href;
}

function resetOutput() {
  result.hidden = true;
  output.value = "";
  notice.textContent = "";
  form.elements.destination.setCustomValidity("");
}
form.addEventListener("input", resetOutput);
form.addEventListener("submit", event => {
  event.preventDefault();
  try {
    output.value = build();
    result.hidden = false;
    notice.textContent = "Your link is ready.";
  } catch {
    resetOutput();
    form.elements.destination.setCustomValidity("Enter a valid http or https page address.");
    form.elements.destination.reportValidity();
  }
});
document.querySelector("#example").addEventListener("click", () => {
  form.reset();
  resetOutput();
  form.elements.destination.value = "https://example.com/prints";
  form.elements.source.value = "newsletter";
  form.elements.medium.value = "email";
  form.elements.campaign.value = "Winter prints";
  form.requestSubmit();
});
document.querySelector("#copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(output.value);
    notice.textContent = "Link copied.";
  } catch {
    output.focus();
    output.select();
    notice.textContent = "Your link is selected. Use your device’s copy command.";
  }
});

function savedLinks() {
  try {
    const entries = JSON.parse(localStorage.getItem(historyKey) || "[]");
    return Array.isArray(entries) ? entries.filter(value => typeof value === "string").slice(0,50) : [];
  } catch {
    return [];
  }
}
function storeLinks(links) {
  try {
    localStorage.setItem(historyKey, JSON.stringify(links));
    showSaved();
    return true;
  } catch {
    notice.textContent = "This browser could not save your change.";
    return false;
  }
}
function showSaved() {
  const list = document.querySelector("#history");
  const links = savedLinks();
  document.querySelector("#saved").hidden = !links.length;
  list.replaceChildren();
  for (const link of links) {
    const item = document.createElement("li");
    const address = document.createElement("div");
    address.textContent = link;
    const remove = document.createElement("button");
    remove.className = "secondary";
    remove.textContent = "Remove";
    remove.setAttribute("aria-label", "Remove saved link " + link);
    remove.addEventListener("click", () => storeLinks(savedLinks().filter(value => value !== link)));
    item.append(address, remove);
    list.append(item);
  }
}
document.querySelector("#save").addEventListener("click", () => {
  const link = output.value;
  if (link && storeLinks([link, ...savedLinks().filter(value => value !== link)].slice(0, 50))) {
    notice.textContent = "Saved in this browser.";
  }
});
window.addEventListener("storage", event => { if (event.key === historyKey || !event.key) showSaved(); });
showSaved();
