// To do widget for Scriptable. Shows today's list from your To do app.
const URL_APP = "https://hayleylaing.github.io/TO-DO-LIST/";
const RED = new Color("#E3123F"), DEEP = new Color("#B80D35"), WHITE = Color.white();
const pad = n => String(n).padStart(2, "0");
const now = new Date();
const today = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
const DAYS = ["SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY"];

let tasks = [];
try {
  const req = new Request(URL_APP + "week.json?t=" + Date.now());
  const week = await req.loadJSON();
  tasks = (week.tasks || []).filter(t => t.date === today).sort((a, b) => a.order - b.order);
} catch (e) {}

const size = config.widgetFamily || "large";
const max = size === "small" ? 4 : size === "medium" ? 5 : 12;

const w = new ListWidget();
const g = new LinearGradient();
g.colors = [RED, DEEP]; g.locations = [0, 1];
w.backgroundGradient = g;
w.url = URL_APP;
w.setPadding(14, 16, 14, 16);

const h = w.addText(DAYS[now.getDay()]);
h.font = Font.boldSystemFont(size === "small" ? 15 : 18);
h.textColor = WHITE;
w.addSpacer(6);

if (!tasks.length) {
  const t = w.addText("Nothing on today");
  t.font = Font.italicSystemFont(14); t.textColor = WHITE;
}
for (const t of tasks.slice(0, max)) {
  const row = w.addStack();
  row.centerAlignContent();
  const dot = row.addText("○ ");
  dot.font = Font.systemFont(13); dot.textColor = WHITE;
  const tx = row.addText(t.title.toUpperCase());
  tx.font = Font.mediumSystemFont(13); tx.textColor = WHITE; tx.lineLimit = 1;
  w.addSpacer(3);
}
if (tasks.length > max) {
  const more = w.addText(`+${tasks.length - max} more`);
  more.font = Font.systemFont(12); more.textColor = new Color("#FFFFFF", 0.8);
}
w.addSpacer();
w.refreshAfterDate = new Date(Date.now() + 60 * 60 * 1000);

if (config.runsInWidget) Script.setWidget(w); else await w.presentLarge();
Script.complete();
