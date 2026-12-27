"""Add two Community channels and publish a read-only CarPlay guide."""
from community_access import find, overrides, verify, PATH, WRITE
from discord_setup import api, GUILD, BASE
from channel_order import ensure_last

BIKES = "what-motorcycle-do-you-ride"
QA = "q-and-a"
TOPICS = {
    BIKES: "Show us your motorcycle! Share the year, make, model, gauge and your favorite mod. All bikes welcome.",
    QA: "Ask a question about RoundPlay, the demos or your gauge. Reply in a thread so the answer stays with the question.",
    "carplay": "Read-only guide to how CarPlay works and what it means for a round motorcycle display. Ask questions in #q-and-a.",
}

GUIDE = """**How does CarPlay work?**
Imagine you tap a destination on the dash. Where does the map actually run?

**1 · The iPhone draws the screen**
Your phone runs the navigation app and prepares a driving interface. It sends that picture as a video stream to a compatible receiver in the vehicle. The receiver decodes it for the display. Your phone can stay in your pocket with a wireless setup.

**2 · Your taps travel back**
When you tap a route, the receiver sends the touch coordinates back to the iPhone. The phone updates the map and sends the next frames. Supported buttons and knobs can send input too.

**3 · Audio takes its own path**
Music, directions, calls and Siri share the audio system. The receiver can lower music for a turn prompt and send microphone audio back for Siri. Wired CarPlay uses USB. Wireless CarPlay uses Bluetooth and Wi-Fi. Pairing a phone for Bluetooth music alone doesn’t add CarPlay.

**4 · What about a round gauge?**
MotoringFile’s MINI OS 9 preview showed a roughly 4:3 CarPlay rectangle inside a circular display. MINI used the space around it for vehicle information and matching wallpaper. That keeps the corners of the projected image visible.

**What we’re testing with RoundPlay**
On a 4-inch Scout gauge, can we keep speed and warnings easy to see while leaving enough room to tap the map? Our [seven demos](https://github.com/JustAnAverageBean/RoundPlay/blob/main/DEMOS.md) simulate that layout. The swipeable lower panel is our design. We haven’t demonstrated a working CarPlay connection to the factory gauge.

**Sources** · [Apple Part 1](https://developer.apple.com/videos/play/wwdc2016/722/) · [Apple Part 2](https://developer.apple.com/videos/play/wwdc2016/723/) · [MINI OS 9 by MotoringFile](https://www.motoringfile.com/2024/01/14/first-look-mini-os9-carplay-integration/)

Questions? Ask in {qa}."""


def publish(call):
    bot = call("/users/@me")
    if not bot["bot"]:
        raise ValueError("Expected a bot")
    roles = call(BASE + "/roles")
    mod, = [r["id"] for r in roles if r["name"] == "Moderator" and not r["managed"]]
    channels = call(PATH)
    parent = find(channels, "Community", 4)["id"]
    car = find(channels, "carplay")
    if car["parent_id"] != find(channels, "Engineering", 4)["id"]:
        raise ValueError("Check existing CarPlay channel")
    if any(o["id"] not in (bot["id"], mod, GUILD) or
           (int(o["allow"]) | int(o["deny"])) & ~WRITE for o in car["permission_overwrites"]):
        raise ValueError("Review nonstandard permissions")
    for name in (BIKES, QA):
        if name == QA and find(channels, "Help Desk", 4):
            parent = find(channels, "Help Desk", 4)["id"]
        existing = find(channels, name)
        if existing and existing["parent_id"] != parent:
            raise ValueError("Check existing category")
        if not existing:
            channels.append(call(PATH, dict(type=0, name=name, parent_id=parent, topic=TOPICS[name])))
    ensure_last(call)
    policy = overrides(bot["id"], mod)
    call("/channels/" + car["id"], dict(topic=TOPICS["carplay"], permission_overwrites=policy), method="PATCH")
    channels = call(PATH)
    for name in TOPICS:
        ch = find(channels, name)
        verify(ch, "read" if name == "carplay" else "open")
        if ch["topic"] != TOPICS[name]:
            raise ValueError("Unexpected channel topic")
    def ref(name):
        return "<#" + find(channels, name)["id"] + ">"
    posts = {
        BIKES: """**🏍️ What motorcycle do you ride?**
Show us your bike! Drop a photo if you like, along with the year, make, model and your favorite mod. Still shopping? Tell us what’s on your list.

We’re especially curious about the view from the seat. What gauge do you have, and what’s the one thing you wish it showed?

All makes welcome. Check photos for plates, VINs and home addresses before posting.""",
        "carplay": GUIDE.format(qa=ref(QA)),
        QA: """**💬 RoundPlay Q&A**
Got a question? Start a new message. Anyone who can help, reply in a thread so the next rider can find the answer.

**Can I install RoundPlay on my Scout today?**
The current version is a [browser demo](https://github.com/JustAnAverageBean/RoundPlay/blob/main/DEMOS.md). A factory gauge installation hasn’t been verified.

**What should I include when asking about my bike?**
Year, model, trim, display size and what you’ve already tried. Leave out your VIN and serial numbers.

Wondering what the phone does and what the gauge does? Start with """ + ref("carplay") + ".",
    }
    for name, content in posts.items():
        channel = find(channels, name)["id"]
        path = "/channels/" + channel + "/messages"
        prior = call(path + "?limit=100")
        msg = next((m for m in prior if m["author"]["id"] == bot["id"] and m.get("content") == content), None)
        if not msg:
            msg = call(path, dict(content=content, flags=4, allowed_mentions={"parse":[]}))
        if call(path + "/" + msg["id"])["content"] != content:
            raise ValueError("Post verification failed")
        print("Verified", name, "https://discord.com/channels/"+GUILD+"/"+channel+"/"+msg["id"])


if __name__ == "__main__":
    publish(api)
