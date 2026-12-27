"""Publish the RoundPlay archive index once. Never change existing posts."""
from discord_setup import api, BASE, GUILD

ROOT = "https://github.com/JustAnAverageBean/RoundPlay"
ARCHIVE = ROOT + "/blob/main/archive"
TOPIC = "RoundPlay • Sources, design history and interactive demos"
POSTS = {
    "references": [
        f"""**RoundPlay • Sources and credits**
[Full reading list]({ARCHIVE}/REFERENCES.md) · [All 44 designs]({ARCHIVE}/README.md)

**The gauge** • [Indian Motorcycle overview](https://www.youtube.com/watch?v=ex_sFOc979g) · [El Cajon walkthrough](https://www.youtube.com/watch?v=Ro738tQHvpE) · [4-inch display kit](https://shop.indianmotorcycle.com/en-us/shop/accessories/audio/2890837/)
Compare the fixed bezel controls with the space inside the screen.

**The shape** • [MINI OS 9](https://www.motoringfile.com/2024/01/14/first-look-mini-os9-carplay-integration/) · [Matt Green Works](https://www.youtube.com/shorts/kKBsZ4bEWuA) · [Mattia Confalonieri](https://github.com/OneMakerShow/round-carplay)
How much room should the map get? How much should stay available for instruments?

**Receiver experiments** • [Byron Coughlin](https://github.com/byroncoughlin/motoCarPlay) · [Thomas Dye](https://github.com/thomasdye12/tds-car-kit)
**Apple engineering talks** • [Part 1](https://developer.apple.com/videos/play/wwdc2016/722/) · [Part 2](https://developer.apple.com/videos/play/wwdc2016/723/) · [2023 session](https://developer.apple.com/videos/play/wwdc2023/10150/)

These projects inspired our design. We have not demonstrated CarPlay on the stock Scout display.""",
        f"""**RoundPlay • Seven interactive demos**
[Download the ZIP]({ROOT}/archive/refs/heads/main.zip) · [Demo guide]({ROOT}/blob/main/DEMOS.md)

Extract the ZIP and open **demos.html** in a browser. Keep the folders together. Use Back to pick another demo.

1. **Midnight** — Try each app with a different lower panel.
2. **Classic** — Swipe the panel independently of the app.
3. **First app screens** — Compare a shared trip panel.
4. **Clean dial** — Toggle the gear indicator.
5. **First dial** — Try the quick controls.
6. **Factory bezel** — Change the call status.
7. **Swipe experiment** — Switch off trip data and swipe again.

These are stationary browser simulations. No bike or phone connection is needed."""
    ],
    "renders": [
        f"""**RoundPlay • From the first maps to Midnight**
[Browse all 44 renders in order]({ARCHIVE}/README.md) · [Try the seven demos]({ROOT}/blob/main/DEMOS.md)

**01–08**  Apple Maps, Google Maps, Waze and Drive Smarter with call and text variations
**09–19**  Shift lights, segmented tach, compact playback controls and album art
**20–26**  Trip summary, expanded map and the four swipeable pages
**27–31**  Factory bezel and four information panels
**32–36**  Optional gear indicator and the first app screens
**37–44**  Classic and Midnight

Which version would you bring back? Drop the number and the detail you liked.
https://raw.githubusercontent.com/JustAnAverageBean/RoundPlay/main/renders/Black-Map.png"""
    ]
}


def publish(call):
    me = call("/users/@me")
    if not me.get("bot"):
        raise SystemExit("Expected the RoundPlay bot")
    channels = call(BASE + "/channels")
    def find(name, kind):
        matches = [c for c in channels if c["type"] == kind and c["name"].casefold() == name.casefold()]
        if len(matches) > 1:
            raise SystemExit("Ambiguous channel " + name)
        return matches[0] if matches else None
    start, design = find("Start Here", 4), find("Design", 4)
    renders, refs = find("renders", 0), find("references", 0)
    if not start or not design or not renders or renders.get("parent_id") != design["id"]:
        raise SystemExit("Check server layout")
    if refs and (refs.get("parent_id") != start["id"] or refs.get("topic") != TOPIC):
        raise SystemExit("Existing references channel needs review")
    if not refs:
        refs = call(BASE + "/channels", dict(name="references", type=0, topic=TOPIC,
            parent_id=start["id"], permission_overwrites=[
                dict(id=GUILD, type=0, deny="2048"),
                dict(id=me["id"], type=1, allow="2048")]))
    for channel in [refs, renders]:
        path = "/channels/" + channel["id"] + "/messages"
        for content in POSTS[channel["name"]]:
            title = content.splitlines()[0]
            before = None
            while True:
                batch = call(path + "?limit=100" + ("&before=" + before if before else ""))
                prior = next((m for m in batch if m["author"]["id"] == me["id"]
                              and m.get("content", "").startswith(title)), None)
                if prior or len(batch) < 100:
                    break
                before = batch[-1]["id"]
            result = prior or call(path, dict(content=content, allowed_mentions={"parse":[]},
                                             flags=4 if channel == refs else 0))
            check = call(path + "/" + result["id"])
            if check["author"]["id"] != me["id"] or check["content"] != content:
                raise SystemExit("Check message in " + channel["name"])
            print("Verified", channel["name"], "https://discord.com/channels/" +
                  GUILD + "/" + channel["id"] + "/" + check["id"])


if __name__ == "__main__":
    publish(api)
