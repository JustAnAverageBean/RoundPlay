"""Apply the RoundPlay posting policy only to designated server channels."""
from discord_setup import api, BASE, GUILD
from channel_order import ensure_last

PATH = BASE + "/channels"
VIEW = 1 << 10
SEND = 1 << 11
WRITE = SEND | (1 << 35) | (1 << 36) | (1 << 38)
READ = {"welcome", "rules", "announcements", "references", "renders", "updates", "polls", "carplay"}
SLOW = {"breakthroughs": 30, "bench-testing": 15, "bug-reports": 30,
        "compatibility": 15, "member-renders": 30, "got-an-idea": 30}
NEW = {
    "member-renders": ("Design", "Post your own RoundPlay mockups here. Share the change you made and the feedback you want."),
    "updates": ("Start Here", "Follow RoundPlay development, demo revisions and test results. Major releases go in #announcements."),
    "got-an-idea": ("Design", "Pitch a new feature here. Use #suggestions for tweaks to things already in the demos."),
}
OPEN = {"general", "introductions", "suggestions", "hardware", "software", "what-motorcycle-do-you-ride", "q-and-a",
        "ride-command", "interface", "just-chatting", "discussion", "contributors", "waffles-vs-pancakes"}


def find(channels, name, kind=0):
    matches = [c for c in channels if c["name"] == name and (c["type"] == kind or (kind == 0 and name == "announcements" and c["type"] == 5))]
    if len(matches) > 1:
        raise ValueError("Ambiguous channel")
    return matches[0] if matches else None


def overrides(bot, moderator):
    return [dict(id=GUILD, type=0, deny=str(WRITE)),
            dict(id=moderator, type=0, allow=str(SEND)),
            dict(id=bot, type=1, allow=str(SEND))]


def verify(ch, mode):
    rows = ch.get("permission_overwrites", [])
    deny = next((int(o["deny"]) for o in rows if o["id"] == GUILD), 0)
    if mode == "private":
        if not deny & VIEW or any(int(o.get("allow",0)) & VIEW for o in rows):
            raise ValueError("Private channel verification failed")
    elif mode == "read":
        if deny & WRITE != WRITE or deny & VIEW:
            raise ValueError("Posting restrictions missing")
    elif deny & (VIEW | SEND) or ch.get("rate_limit_per_user",0) != SLOW.get(ch["name"],0):
        raise ValueError("Check public channel " + ch["name"])


def configure(call):
    me = call("/users/@me")
    if not me["bot"]:
        raise ValueError("Bot required")
    bot = me["id"]
    roles = call(BASE + "/roles")
    moderator, = [r["id"] for r in roles if r["name"] == "Moderator" and not r["managed"]]
    everyone = int(next(r["permissions"] for r in roles if r["id"] == GUILD))
    if everyone & 8 or everyone & (VIEW | SEND | 32768) != VIEW | SEND | 32768:
        raise ValueError("Check default member permissions")
    channels = call(PATH)
    locked = overrides(bot, moderator)
    for name, (parent, topic) in NEW.items():
        category = find(channels, parent, 4)["id"]
        old = find(channels, name)
        if old:
            if old.get("parent_id") != category or old.get("topic") != topic:
                raise ValueError("Review existing " + name)
            continue
        data = dict(name=name, type=0, parent_id=category, topic=topic,
                    rate_limit_per_user=SLOW.get(name,0))
        if name in READ:
            data["permission_overwrites"] = locked
        channels.append(call(PATH, data))

    for name in sorted(READ | set(SLOW)):
        ch = find(channels, name)
        if name in READ:
            if any(o["id"] not in (bot, GUILD, moderator) or
                   (int(o.get("allow",0)) | int(o.get("deny",0))) & ~WRITE
                   for o in ch["permission_overwrites"]):
                raise ValueError("Custom permissions require review")
            if name == "references":
                policy = [o for o in locked if o["id"] != moderator]
            else:
                policy = locked
            data = dict(permission_overwrites=policy)
        else:
            if ch.get("rate_limit_per_user",0) == SLOW[name]:
                continue
            data = dict(rate_limit_per_user=SLOW[name])
        call("/channels/" + ch["id"], data, method="PATCH")

    channels = call(PATH)
    for name in sorted(READ | set(SLOW) | OPEN):
        ch = find(channels, name)
        verify(ch, "read" if name in READ else "open")
        if name in READ and any(o["id"] not in (bot,moderator) and int(o.get("allow",0)) & WRITE
                                for o in ch["permission_overwrites"]):
            raise ValueError("Unexpected writer")
    print("Verified posting policy", len(READ),len(SLOW),len(OPEN))
    ensure_last(call)
    def ref(name):
        return "<#" + find(channels,name)["id"] + ">"
    posts = {
        "introductions": """**👋 What do you ride?**
Welcome to RoundPlay! Tell us what to call you, what you ride (or want to ride) and the first thing you’d want on your gauge. No bike required.

Want to help build it? Find a teammate in """ + ref("contributors") + ".",
        "member-renders": """**🎨 Let’s see your renders**
Drop a sketch, screenshot or finished design. What did you change, and what would you like another rider to look at?

One example: “I moved the next turn above the map. Can you still read the speed at a glance?”

Credit the original designer if you’re building on someone else’s work. Please cover personal details before uploading.""",
        "got-an-idea": """**💡 Got an idea? Tell us here.**
What happened on a ride that made you think, “I wish my gauge could do that”? Tell us what you’d like it to do and when it would help. A rough sketch is plenty.

For changes to an existing feature, use """ + ref("suggestions") + ".",
        "updates": """**RoundPlay v0.1 • Where we are**
Classic and Midnight are available to try, along with five earlier interactive designs. All seven run locally with simulated data. Factory gauge integration is still a research question.

[Try the demos](https://github.com/JustAnAverageBean/RoundPlay/blob/main/DEMOS.md) · [Browse the 44 renders](https://github.com/JustAnAverageBean/RoundPlay/tree/main/archive)

Share feedback in """ + ref("discussion") + " or your own design in " + ref("member-renders") + ".",
        "welcome": "**New here? Start with a hello**\nIntroduce yourself in " + ref("introductions") +
            ". Follow progress in " + ref("updates") + ", post a concept in " + ref("member-renders") +
            " or pitch a feature in " + ref("got-an-idea") + ".",
    }
    for name, content in posts.items():
        if name == "welcome" and find(channels, "Help Desk", 4):
            continue
        path = "/channels/" + find(channels,name)["id"] + "/messages"
        prior = call(path + "?limit=100")
        msg = next((m for m in prior if m["author"]["id"] == bot and m.get("content") == content), None)
        if not msg:
            if len(prior) >= 100:
                raise ValueError("Review history first")
            msg = call(path,dict(content=content,flags=4,allowed_mentions={"parse":[]}))
        if call(path + "/" + msg["id"])["content"] != content:
            raise ValueError("Post verification failed")
        print("Verified",name,"https://discord.com/channels/"+GUILD+"/"+find(channels,name)["id"]+"/"+msg["id"])
    # Never create an open channel and then try to make it private.
    admin = find(channels,"admins")
    if not admin:
        admin = call(PATH, dict(type=0,name="admins",topic="Private server administration and moderation planning.",
                               permission_overwrites=[dict(type=0,id=GUILD,deny=str(VIEW))]))
    verify(admin,"private")
    print("Verified admin visibility restricted")


if __name__ == "__main__":
    configure(api)
