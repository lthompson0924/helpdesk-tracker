const $ = (s) => document.querySelector(s);

let token = sessionStorage.getItem("token") || "";

async function api(path, options) {
    const res = await fetch(path, {
        headers: {
            "Content-Type": "application/json",
            ...(token ? { Authorization: "Bearer " + token} : {}),
        },
        ...options,
    });
    if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(typeof body.detail === "string" ? body.detail : "Please check your input");
    }
    return res.status === 204 ? null : res.json();
}

async function authentication(path, email, password){
    const out = await api(path, { method: "POST", body: JSON.stringify({ email, password }) });
    token = out.token;
    sessionStorage.setItem("token", token);
}

async function load() {
    loadStats();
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

$("#login").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = new FormData(e.target);
    try {
        await authentication(e.submitter.value, f.get("email"), f.get("password"));
        e.target.reset();
        $("#msg").textContent = "";
        load();
    } catch (err) {
        $("#msg").textContent = err.message;
    }
});

async function loadStats() {
    const s = await api("/api/stats");
    const box = $("#stats");
    box.replaceChildren();
    const cards = [
        ["Open", s.by_status.open || 0],
        ["In progress", s.by_status.in_progress || 0],
        ["Closed", s.by_status.closed || 0],
        ["Avg days to close", s.avg_days_to_close ?? "n/a"],
    ];
    for (const [label, value] of cards) {
        const card = document.createElement("div");
        card.className = "card";
        const num = document.createElement("strong");
        num.textContent = value;
        const text = document.createElement("span");
        text.textContent = label;
        card.append(num, text);
        box.append(card);
    }
}
load();
