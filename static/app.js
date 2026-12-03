const $ = (s) => document.querySelector(s);

async function api(path, options) {
    const res = await fetch(path, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(typeof body.detail === "string" ? body.detail : "Please check your input");
    }
    return res.status === 204 ? null : res.json();
}

async function load() {
    const params = new URLSearchParams();
    if ($("#filter").value) params.set("status", $("#filter").value);
    if ($("#search").value) params.set("q", $("#search").value);
    const tickets = await api("/api/tickets?" + params);
    const list = $("#list");
    list.replaceChildren();
    for (const t of tickets) {
        const li = document.createElement("li");
        if (t.priority === "high") li.className = "high";
        li.textContent = "#" + t.id + " " + t.title + " [" + t.priority + " / " + t.status + "] ";
        const btn = document.createElement("button");
        btn.textContent = t.status === "closed" ? "Reopen" : "Close";
        btn.onclick = async () => {
            const next = t.status === "closed" ? "open" : "closed";
            await api("/api/tickets/" + t.id, { method: "PATCH", body: JSON.stringify({ status: next }) });
            load();
        };
        li.append(btn);
        list.append(li);
    }
}

$("#new").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = new FormData(e.target);
    try {
        await api("/api/tickets", {
            method: "POST",
            body: JSON.stringify({title: f.get("title"), priority: f.get("priority") }),
        });
        e.target.reset();
        $("#msg").textContent = "";
        load();
    } catch (err) {
        $("#msg").textContent = err.message;
    }
});

$("#filter").addEventListener("change", load);
$("#search").addEventListener("input", load);
load();