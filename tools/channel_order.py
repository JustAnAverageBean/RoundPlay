"""Keep the breakfast debate last among Community text channels."""
from discord_setup import BASE, api

TARGET = "1586593480564809788"
PATH = BASE + "/channels"


def siblings(channels):
    target = next(c for c in channels if c["id"] == TARGET)
    if not any(c["type"] == 4 and c["name"] == "Community" and
               c["id"] == target.get("parent_id") for c in channels):
        raise ValueError("Check Community category")
    return sorted((c for c in channels if c.get("parent_id") == target["parent_id"]
                   and c["type"] in (0, 5, 15, 16)),
                  key=lambda c: (c["position"], int(c["id"])))


def ensure_last(call):
    ordered = siblings(call(PATH))
    if ordered[-1]["id"] != TARGET:
        print("Moving waffles-vs-pancakes to the bottom of Community")
        call(PATH, [{"id": TARGET, "position": ordered[-1]["position"] + 1}], method="PATCH")
        ordered = siblings(call(PATH))
        if ordered[-1]["id"] != TARGET:
            raise RuntimeError("Discord order verification failed")
    print("Verified waffles-vs-pancakes last in Community")


if __name__ == "__main__":
    ensure_last(api)
