"""Add RoundPlay community spaces and a jump list to the welcome channel."""
from discord_setup import api, BASE, GUILD

PAGES = {
    "just-chatting": (
        "Ride photos, garage stories, weekend routes and whatever else is on your mind.",
        """**🏍️ Just chatting**
Pull up a chair. Show us what you ride, what’s sitting half finished in your garage, or where you stopped for lunch on your last ride.

First question. You’ve got a full tank and nowhere to be for three hours. Where are you headed?""",
        "Swap ride stories and talk about anything."),
    "discussion": (
        "Talk through RoundPlay ideas, ask questions and compare designs before we build them.",
        """**💬 Let's talk RoundPlay**
Have an idea for the 4-inch screen? Tell us what you’re trying to do, what gets in the way and what you’d change. Sketches are welcome.

Here’s one to start. With the map open, would you keep your ETA, music, messages or calls in the lower panel? What would make you swipe to a different one?

Check out the [seven demos](https://github.com/JustAnAverageBean/RoundPlay/blob/main/DEMOS.md) if you want to try it first.""",
        "Debate a design choice or ask for a second opinion."),
    "breakthroughs": (
        "Share working demos, useful measurements and repeatable fixes. Include enough detail for someone else to try it.",
        """**🔧 Breakthroughs**
Got something working? Even a small fix can save the next person a weekend.

**What worked?** Give us the result in one sentence.
**What did you use?** List the parts, software version or demo.
**How did you check it?** Share the steps and what still needs testing.

Label simulations and bench tests clearly. Cover VINs and serial numbers in photos. If you’re still working through an idea, bring it to {discussion}.""",
        "Document a result someone else can reproduce."),
    "contributors": (
        "Find someone to build with. Share what you can offer, what you need and how you prefer to connect.",
        """**🤝 Want to help build RoundPlay?**
You can help with a spare gauge and a ruler, a design sketch, a few lines of code or ten minutes to try a demo. Drop a short intro so people know how to team up with you.

**I can help with** …
**I’m looking for** …
**Time zone and availability** (optional) …
**Public GitHub or portfolio** (optional) …
**Best way to reach me** — reply here, start a thread or DMs welcome

**Example**
“I’ve got a spare 4-inch Scout display and can measure the bezel this weekend. Anyone working on a CAD model? Reply here and tell me which dimensions you need.”

See a good match? Reply with one specific thing you can do together. Ask before sending a DM unless they’ve already invited one. This channel is public, so keep phone numbers, personal emails, addresses and VINs out of your post.

[Open project issues](https://github.com/JustAnAverageBean/RoundPlay/issues) · [Contributor guide](https://github.com/JustAnAverageBean/RoundPlay/blob/main/CONTRIBUTING.md)""",
        "Find collaborators and share how to reach you."),
    "waffles-vs-pancakes": (
        "Which is superior? Cast your vote with 🧇 or 🥞 and defend your breakfast of choice.",
        """**🧇 Waffles vs. pancakes 🥞**
We’re trying to make CarPlay round, so naturally we need to settle the most important engineering question first.

🧇 **Waffles** have built-in syrup storage and a crispy edge in every bite.
🥞 **Pancakes** stack higher and let you hide an unreasonable amount of butter between layers.

Reply with your emoji and your strongest argument. If both cost the same at the diner after a morning ride, which one are you ordering?""",
        "Pick a side in the breakfast debate."),
}


def publish(call):
    bot = call("/users/@me")
    if not bot.get("bot"):
        raise ValueError("Expected a bot")
    channels = call(BASE + "/channels")

    def find(name, kind):
        matches = [c for c in channels if c["name"].casefold() == name and c["type"] == kind]
        if len(matches) > 1:
            raise ValueError("Ambiguous channel " + name)
        return matches[0] if matches else None

    community = find("community", 4)
    welcome = find("welcome", 0)
    if not community or not welcome or welcome.get("parent_id") != find("start here", 4)["id"]:
        raise ValueError("Check server layout")
    engineering = find("engineering", 4) or community
    def parent_for(name):
        return engineering if name in ("contributors","breakthroughs") else community
    targets = {name: find(name, 0) for name in PAGES}
    for name, ch in targets.items():
        if ch and (ch.get("parent_id") != parent_for(name)["id"] or ch.get("topic") != PAGES[name][0]):
            raise ValueError("Existing channel needs review: " + name)

    def post(ch, text, previous=None):
        path = "/channels/" + ch["id"] + "/messages"
        prior = call(path + "?limit=100")
        msg = next((m for m in prior if m["author"]["id"] == bot["id"] and
                    m.get("content") == text), None)
        if not msg and previous:
            old = next((m for m in prior if m["author"]["id"] == bot["id"] and
                        m.get("content") == previous), None)
            if old:
                msg = call(path + "/" + old["id"], {"content": text,
                           "allowed_mentions": {"parse": []}}, method="PATCH")
        if not msg:
            if len(prior) >= 100:
                raise ValueError("Review older posts before adding another")
            msg = call(path, {"content": text, "allowed_mentions": {"parse": []}, "flags": 4})
        check = call(path + "/" + msg["id"])
        if check["content"] != text or check["author"]["id"] != bot["id"]:
            raise ValueError("Post verification failed")
        url = "https://discord.com/channels/" + GUILD + "/" + ch["id"] + "/" + msg["id"]
        print("Verified", ch["name"], url)
        return url

    guide = ["**Find your way around RoundPlay**", "Tap a channel to join in or open its first post."]
    for name, (topic, intro, summary) in PAGES.items():
        ch = targets[name] or call(BASE + "/channels", dict(type=0, name=name,
            parent_id=parent_for(name)["id"], topic=topic))
        targets[name] = ch
        if ch["topic"] != topic or ch["parent_id"] != parent_for(name)["id"]:
            raise ValueError("Channel verification failed")
        if name == "breakthroughs":
            intro = intro.format(discussion="<#" + targets["discussion"]["id"] + ">")
        link = post(ch, intro)
        guide.append("<#" + ch["id"] + "> · " + summary + " [First post](" + link + ")")
    previous = [line for line in guide if not line.startswith("<#" + targets["contributors"]["id"] + ">")]
    if find("help desk", 4):
        return  # The full directory is maintained by layout.py.
    post(welcome, "\n\n".join(guide), "\n\n".join(previous))


if __name__ == "__main__":
    publish(api)
    from channel_order import ensure_last
    ensure_last(api)
