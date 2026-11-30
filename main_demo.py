import json
import random
from typing import Any

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
config = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
example_data = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}


def load_apartments(
    path: str | None = "data/apartments.json",
    cache: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if path is None:
        print("no path")
        return {}
    if cache:
        return cache

    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("Expected a dictionary of apartments")
    if cache is not None:
        cache.update(data)
        return cache
    return data


class RentManager:
    def __init__(
        self,
        name: str,
        apartments: dict[str, Any] | None = None,
        tenants: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history = []
        self._last_error = None

    def add_tenant(self, tenant_id: str, tenant: dict[str, Any]) -> bool:
        if tenant_id in self.tenants:
            print("already exists")
            return False
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self, tenant_id: str, month: int, year: int, discount: float = 0
    ) -> float | None:
        if tenant_id not in self.tenants:
            return None
        if not 1 <= month <= 12:
            raise ValueError("Month must be between 1 and 12")
        if not 0 <= discount <= 1:
            raise ValueError("Discount must be between 0 and 1")

        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total = total - (total * discount)
        if total == 0:
            print("weird")
        total = round(total, 2)
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total},
        )
        return total

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        fee = config["late_fee"] if days > 7 else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        txt = ""
        for item in self.history:
            txt += (
                f"Tenant: {item['tenant']} Month: {item['month']} "
                f"Year: {item['year']} Total: {item['total']}\n"
            )
        with open(output_file, "w", encoding="utf-8") as file:
            file.write(txt)
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    adjusted = []
    for v in values:
        if v < 0:
            continue
        if v > 1000:
            break
        adjusted.append(v + random.randint(-5, 5))
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    result = []
    for n in names:
        if not n.strip():
            continue
        result.append(n.strip().title())
    return result


async def fake_api_call(payload: Any, retries: int = 3) -> dict[str, Any]:
    for i in range(retries):
        try:
            if i == 0:
                raise ConnectionError("network")
            response = {"status": "ok", "payload": payload}
            return response
        except ConnectionError:
            continue
    return {"status": "error"}


def pretty_print_tenants(tenants: dict[str, dict[str, Any]]) -> None:
    for k, v in tenants.items():
        print(k, v)


def do_many_things(
    data: dict[str, Any], flag: bool = True, x: int = 10, y: int = 20, z: int = 30
) -> dict[Any, Any]:
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict[Any, Any] = dict(data)

    for i, number in enumerate(numbers):
        output[i] = number * number

    for name in names:
        if flag:
            output[name] = name.upper()
        else:
            output[name] = name.lower()

    if all(value > 0 for value in (x, y, z)) and x + y + z > 50 and x * y * z > 5000:
        print("complex condition met for values that should be validated separately")

    for number in (1, 2, 3):
        print(number)

    return output


def parse_amount(amount: str) -> float:
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except ValueError as e:
        print("parse error", e)
        return 0


def dead_code_example(x: int) -> str:
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things({"x": 1}, True, 12, 25, 30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
