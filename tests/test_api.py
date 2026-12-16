def auth(client):
    r = client.post("/api/register", json={"email": "a@example.com", "password": "correct horse"})
    return {"Authorization": "Bearer " + r.json()["token"]}


def test_create_and_list(client):
    h = auth(client)
    r = client.post("/api/tickets", json={"title": "Printer jam"}, headers=h)
    assert r.status_code == 201
    assert client.get("/api/tickets").json()[0]["title"] == "Printer jam"


def test_requires_login(client):
    assert client.post("/api/tickets", json={"title": "No token"}).status_code == 401


def test_validation(client):
    h = auth(client)
    assert client.post("/api/tickets", json={"title": "x"}, headers=h).status_code == 422


def test_closing_sets_closed_at(client):
    h = auth(client)
    t = client.post("/api/tickets", json={"title": "Wi-Fi down"}, headers=h).json()
    r = client.patch("/api/tickets/" + str(t["id"]), json={"status": "closed"}, headers=h)
    assert r.json()["closed_at"] is not None


def test_duplicate_email(client):
    auth(client)
    r = client.post("/api/register", json={"email": "a@example.com", "password": "another pass"})
    assert r.status_code == 409


def test_missing_ticket(client):
    r = client.get("/api/tickets/99999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Ticket not found"


def test_search_text(client):
    h = auth(client)
    client.post("/api/tickets", json={"title": "Printer jam on floor 2"}, headers=h)
    client.post("/api/tickets", json={"title": "Wi-Fi keeps dropping"}, headers=h)

    r = client.get("/api/tickets", params={"q": "printer"})
    results = r.json()

    assert r.status_code == 200
    assert len(results) == 1
    assert results[0]["title"] == "Printer jam on floor 2"


def test_filter_by_status(client):
    h = auth(client)
    a = client.post("/api/tickets", json={"title": "Monitor flickers"}, headers=h).json()
    client.post("/api/tickets", json={"title": "Email not syncing"}, headers=h)

    # close the first ticket
    client.patch(f"/api/tickets/{a["id"]}", json={"status": "closed"}, headers=h)

    closed = client.get("/api/tickets", params={"status": "closed"}).json()
    open_ = client.get("/api/tickets", params={"status": "open"}).json()

    assert [t["title"] for t in closed] == ["Monitor flickers"]
    assert [t["title"] for t in open_] == ["Email not syncing"]
                       