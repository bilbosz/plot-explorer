if (window._halfKeyBound) return;
window._halfKeyBound = true;
let tick = 0;
document.addEventListener("keydown", (e) => {
    const t = e.target;
    const tag = t && t.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || (t && t.isContentEditable)) return;
    let delta = 0;
    if (e.key === "ArrowLeft") delta = -1;
    else if (e.key === "ArrowRight") delta = 1;
    else return;
    e.preventDefault();
    tick += 1;
    src.data = {delta: [delta], tick: [tick]};
});
