def test_unset_constants_are_null(client):
    response = client.get("/constants")
    assert response.status_code == 200
    assert response.json() == {"emergency_fund_target": None, "monthly_pay": None,
                               "planned_repayment": None}


def test_put_sets_then_updates_a_constant(client):
    response = client.put("/constants/planned_repayment", json={"value_amount": "6959.89"})
    assert response.status_code == 200
    assert response.json() == {"name": "planned_repayment", "value_amount": "6959.89"}

    client.put("/constants/planned_repayment", json={"value_amount": "7000"})
    values = client.get("/constants").json()
    assert values["planned_repayment"] == "7000.00"
    assert values["monthly_pay"] is None


def test_unknown_constant_is_404(client):
    response = client.put("/constants/rent", json={"value_amount": "100"})
    assert response.status_code == 404


def test_constant_must_be_positive_with_two_decimals(client):
    assert client.put("/constants/monthly_pay", json={"value_amount": "0"}).status_code == 422
    assert client.put("/constants/monthly_pay", json={"value_amount": "-5"}).status_code == 422
    assert client.put("/constants/monthly_pay", json={"value_amount": "1.234"}).status_code == 422