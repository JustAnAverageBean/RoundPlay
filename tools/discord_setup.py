"""One-time, additive server setup. Preview by default. No gateway connection."""
import json
import os
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

GUILD = "1586579486135287902"
BASE = "/guilds/" + GUILD
ROLES = ("Moderator", "Developer", "Designer", "Tester", "Rider")
LAYOUT = {
    "Start Here": ("welcome", "rules", "announcements"),
    "Community": ("general", "introductions", "suggestions"),
    "Engineering": ("hardware", "software", "carplay", "ride-command"),
    "Design": ("renders", "interface", "polls"),
    "Testing": ("bench-testing", "bug-reports", "compatibility"),
}
POSTS = {
    "welcome": """**Welcome to RoundPlay!**
We're exploring how navigation, music and messages could fit on a round motorcycle gauge. Our first target is the 4-inch display on the 2025 Indian Scout Bobber.
Tell us what you ride in #introductions. Check out the preview at https://github.com/JustAnAverageBean/RoundPlay and share what you would change in #interface.""",
    "rules": """**Community rules**
1. Keep feedback respectful and specific.
2. Remove VINs, serial numbers, addresses and private conversations from uploads.
3. Only share files you have permission to distribute.
4. Label concepts and measured results clearly. Keep prototypes on the bench.
5. No spam, impersonation or unsolicited sales.""",
    "announcements": """**RoundPlay v0.1 is ready for feedback**
Try Classic and Midnight at https://github.com/JustAnAverageBean/RoundPlay. All readings and phone features are simulated. Which lower panel would you keep visible? Share your choice in #interface.""",
}
MARK = "RoundPlay • Start Here • "


def api(path, data=None, *, method=None):
    req = Request("https://discord.com/api/v10" + path,
                  data=None if data is None else json.dumps(data).encode(), method=method,
                  headers={"Authorization": "Bot " + os.environ["DISCORD_BOT_TOKEN"],
                           "Content-Type": "application/json",
                           "User-Agent": "DiscordBot (https://github.com/JustAnAverageBean/RoundPlay, 0.1)"})
    for _ in range(5):
        try:
            with urlopen(req, timeout=20) as response:
                return None if response.status == 204 else json.load(response)
        except HTTPError as exc:
            if exc.code != 429:
                raise SystemExit(f"Discord HTTP {exc.code} for {path.split('?')[0]}. Check the bot installation and permissions.") from None
            time.sleep(float(json.load(exc)["retry_after"]) + 0.2)
    raise SystemExit("Discord rate limit. Run again later.")


def setup(call, apply=False):
    me = call("/users/@me")
    if not me.get("bot"):
        raise SystemExit("Expected a bot account")
    channels = call(BASE + "/channels")
    roles = {r["name"]: r for r in call(BASE + "/roles") if not r["managed"]}
    def add(path, data):
        print("Create" if apply else "Would create", data.get("name", "starter post"))
        return call(path, data) if apply else dict(data, id="preview")

    for name in ROLES:
        if name not in roles:
            roles[name] = add(BASE + "/roles", {"name": name, "permissions": "0"})
    # Allow the bot and moderators to post in new information channels.
    locked = [
        {"id": GUILD, "type": 0, "deny": "2048"},
        {"id": roles["Moderator"]["id"], "type": 0, "allow": "2048"},
        {"id": me["id"], "type": 1, "allow": "2048"},
    ]
    for category, names in LAYOUT.items():
        parent = next((c for c in channels if c["type"] == 4 and
                       c["name"].casefold() == category.casefold()), None)
        if not parent:
            parent = add(BASE + "/channels", {"name": category, "type": 4})
        for name in names:
            existing = [c for c in channels if c["name"].casefold() == name and c["type"] != 4]
            if existing:
                print("Keep existing", name)
                ch = existing[0]
                if (len(existing) != 1 or name not in POSTS or ch["type"] != 0 or
                        ch.get("topic") != MARK + name or ch.get("parent_id") != parent["id"]):
                    continue
                # Only retry an interrupted first post in an empty setup channel.
                if call("/channels/" + ch["id"] + "/messages?limit=1"):
                    continue
            else:
                data = {"name": name, "type": 0, "parent_id": parent["id"]}
                if name in POSTS:
                    data.update(topic=MARK + name, permission_overwrites=locked)
                ch = add(BASE + "/channels", data)
            if name in POSTS:
                print("Starter channel", name)
                add("/channels/" + ch["id"] + "/messages",
                    {"content": POSTS[name], "allowed_mentions": {"parse": []}})


if __name__ == "__main__":
    if not os.getenv("DISCORD_BOT_TOKEN"):
        sys.exit("Add DISCORD_BOT_TOKEN as an Actions secret.")
    setup(api, sys.argv[1:] == ["apply"])
    if sys.argv[1:] == ["apply"]:
        from channel_order import ensure_last
        ensure_last(api)
