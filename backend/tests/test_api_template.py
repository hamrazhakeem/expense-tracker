"""The Price Template API, checked with the real template values from BUDGET_RULES.md."""
NEEDS_LEAVES = {"For Umma": 15000, "Scooter": 750, "Rent": 6800}
MISC = {"Facewash": 285, "Face Moisturizer": 332, "Suncreen": 332, "Toothpaste": 139,
        "Mouthwash": 117, "Bodywash": 200, "Hair serum": 189, "Heat Protectant": 567,
        "Roll On Deodrant": 179, "Deodrant Spray": 168, "Handwash": 128,
        "Detergent Liquid": 154, "Bathroom Cleaning": 125, "Water": 520,
        "Electricity Bill": 250, "Wifi Recharge": 120, "Mobile Recharge": 349, "Gym": 1000}
NOT_MONTHLY = {"Shampoo": 251, "Conditioner": 279, "Lip balm": 285, "Perfume": 700,
               "Toilet Cleaner": 68, "Bathroom Cleaner": 117, "Floor Cleaner": 80}
FOOD = {"Chicken": 2600, "Rice": 300, "Milk": 475, "Oats": 499, "Peanut Butter": 599,
        "Cashew/Almond": 500, "Honey": 70, "Dates": 718, "Spices/Misc": 500}
WANTS = {"Outside Food": 4400, "Youtube Premium": 89, "Netflix": 199, "JioHotstar": 149,
         "Spotify": 139, "Fun Money": 1000}


def add(client, name, parent_id=None, amount=None, **extra):
    body = {"name": name, "parent_id": parent_id, "value_amount": amount, **extra}
    response = client.post("/template/items", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def add_group(client, name, leaves, **extra):
    parent = add(client, name)
    for leaf, amount in leaves.items():
        add(client, leaf, parent["id"], amount)
    for leaf, amount in extra.get("not_monthly", {}).items():
        add(client, leaf, parent["id"], amount, is_monthly=False)
    return parent


def top(client, name):
    return next(n for n in client.get("/template").json()["items"] if n["name"] == name)


def test_sheet_template_matches_the_rules(client):
    client.put("/constants/monthly_pay", json={"value_amount": "56672"})
    for name, amount in NEEDS_LEAVES.items():
        add(client, name, amount=amount)
    add_group(client, "Misc", MISC, not_monthly=NOT_MONTHLY)
    add_group(client, "Food", FOOD)
    add_group(client, "Wants", WANTS)

    data = client.get("/template").json()
    assert top(client, "Misc")["allocated_amount"] == "5154.00"
    assert top(client, "Food")["allocated_amount"] == "6261.00"
    assert data["needs_total"] == "33965.00"
    assert data["wants_total"] == "5976.00"
    assert data["regular_savings"] == "16731.00"  # 56,672 - 33,965 - 5,976
    # a non-monthly item still shows its own amount; it is just outside the parent's total
    misc = top(client, "Misc")
    shampoo = next(c for c in misc["children"] if c["name"] == "Shampoo")
    assert shampoo["allocated_amount"] == "251.00" and shampoo["is_monthly"] is False


def test_regular_savings_is_null_until_monthly_pay_is_set(client):
    add(client, "Rent", amount=6800)
    data = client.get("/template").json()
    assert data["monthly_pay"] is None and data["regular_savings"] is None
    assert data["needs_total"] == "6800.00"


def test_adding_a_child_clears_the_parents_amount(client):
    food = add(client, "Food", amount=6261)
    add(client, "Rice", food["id"], 300)
    node = top(client, "Food")
    assert node["value_amount"] is None
    assert node["allocated_amount"] == "300.00"


def test_a_parent_cannot_hold_an_amount(client):
    food = add_group(client, "Food", {"Rice": 300})
    response = client.patch(f"/template/items/{food['id']}", json={"value_amount": "100"})
    assert response.status_code == 422


def test_an_item_cannot_move_under_itself(client):
    food = add(client, "Food")
    rice = add(client, "Rice", food["id"], 300)
    assert client.patch(f"/template/items/{food['id']}",
                        json={"parent_id": rice["id"]}).status_code == 422
    assert client.patch(f"/template/items/{food['id']}",
                        json={"parent_id": food["id"]}).status_code == 422


def test_move_rename_and_reorder(client):
    food = add(client, "Food")
    misc = add(client, "Misc")
    rice = add(client, "Rice", food["id"], 300)
    moved = client.patch(f"/template/items/{rice['id']}",
                         json={"parent_id": misc["id"], "name": "Basmati", "sort_order": 5})
    assert moved.status_code == 200
    assert moved.json()["parent_id"] == misc["id"] and moved.json()["name"] == "Basmati"
    assert top(client, "Food")["allocated_amount"] == "0.00"
    assert top(client, "Misc")["allocated_amount"] == "300.00"
    to_top = client.patch(f"/template/items/{rice['id']}", json={"parent_id": None})
    assert to_top.json()["parent_id"] is None


def test_null_name_is_rejected_on_patch(client):
    item = add(client, "Rent", amount=6800)
    assert client.patch(f"/template/items/{item['id']}", json={"name": None}).status_code == 422


def test_deleting_a_parent_removes_its_children(client):
    food = add_group(client, "Food", FOOD)
    assert client.delete(f"/template/items/{food['id']}").status_code == 204
    assert client.get("/template").json()["items"] == []


def test_unknown_ids_are_404(client):
    assert client.post("/template/items", json={"name": "X", "parent_id": 999}).status_code == 404
    assert client.patch("/template/items/999", json={"note": "x"}).status_code == 404
    assert client.delete("/template/items/999").status_code == 404


def test_new_items_go_to_the_end_of_their_level(client):
    first, second = add(client, "Rent"), add(client, "Scooter")
    assert second["sort_order"] == first["sort_order"] + 1
    assert [n["name"] for n in client.get("/template").json()["items"]] == ["Rent", "Scooter"]