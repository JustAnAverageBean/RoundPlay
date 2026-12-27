"""Set up two help spaces without changing server-wide settings."""
from discord_setup import api, BASE, GUILD
from community_access import PATH, find, overrides, verify, VIEW, SEND, WRITE
from channel_order import ensure_last

HELP = "troubleshooting"
KNOWN = "known-issues"
TOPICS = ["Hardware", "Software", "CarPlay", "Connectivity", "Display", "Audio", "Installation"]
TAGS = TOPICS + ["🔴 Unresolved", "🟢 Solved"]
GUIDE = """**Troubleshooting • One problem per {unit}**
Check {known} first. If you’re still stuck, {start}

**Example** • [Display] [Unresolved] Map is blank in the factory bezel demo

Copy what’s relevant below.
• **Setup** — Demo name, device, browser or bike model, year and display
• **Expected** — What should have happened?
• **Actual** — What did you see? Include the exact error if there was one.
• **Steps** — How can someone repeat it? What have you tried?

{tags}

Keep replies together. When it works, share the fix and mark it 🟢 Solved. Remove personal details, VINs and serial numbers from photos. Test while parked.

General questions go in {qa}. Reproducible defects go in {bugs}."""
NOTICE = """**Known issues • Confirmed problems and workarounds**
Check here before starting a troubleshooting thread. Each entry will identify the affected version, symptoms, a way to reproduce the issue, any tested workaround and the current status.

**A quick note on v0.1**
The [seven browser demos](https://github.com/JustAnAverageBean/RoundPlay/blob/main/DEMOS.md) use simulated data. They don’t pair with a motorcycle, receive live CarPlay or play audio. Those are current design limits.

Need help with a specific problem? Head to {help}. If you can reliably reproduce a defect, share the steps in {bugs}."""
THREAD = 1 << 38
CREATE = 1 << 35
OLD = "1586600068268564582"
ARCHIVE = "troubleshooting-archive"


def configure(call):
    me = call("/users/@me")
    if not me.get("bot"):
        raise ValueError("Bot required")
    forum = "COMMUNITY" in call(BASE)["features"]
    print("Verified Community feature", forum)
    roles = call(BASE + "/roles")
    mod, = [r["id"] for r in roles if r["name"] == "Moderator" and not r["managed"]]
    default = int(next(r["permissions"] for r in roles if r["id"] == GUILD))
    channels = call(PATH)
    parent = find(channels, "Help Desk", 4) or find(channels, "Testing", 4)
    if not parent or parent["permission_overwrites"]:
        raise ValueError("Review category permissions")
    kind = 15 if forum else 0
    old = next((c for c in channels if c["id"] == OLD), None) if forum else None
    if old:
        if (old["type"] != 0 or old.get("parent_id") != parent["id"]
                or old["name"] not in (HELP, ARCHIVE)
                or any(c["name"] == ARCHIVE and c != old for c in channels)):
            raise ValueError("Review original channel")
        if old["name"] == HELP and old["permission_overwrites"]:
            raise ValueError("Review original permissions")
        history = call("/channels/" + OLD + "/messages?limit=100")
        print("Verified original channel, recent non-bot posts",sum(m["author"]["id"] != me["id"] for m in history))
    for name in (KNOWN, HELP):
        matches = [c for c in channels if c["name"] == name and c != old]
        if matches and (len(matches) != 1 or matches[0].get("parent_id") != parent["id"]
                        or matches[0]["type"] != (kind if name == HELP else 0)):
            raise ValueError("Check existing " + name)
    required = VIEW | SEND | THREAD | (0 if forum else CREATE)
    if default & required != required:
        raise ValueError("Check thread permissions")
    def ref(name):
        return "<#" + find(channels, name)["id"] + ">"
    qa, bugs = ref("q-and-a"), ref("bug-reports")
    known = find(channels, KNOWN)
    if not known:
        known = call(PATH, dict(name=KNOWN, type=0, parent_id=parent["id"],
            topic="Confirmed RoundPlay defects, affected versions, tested workarounds and fix status.",
            permission_overwrites=overrides(me["id"], mod)))
        channels.append(known)
    verify(known, "read")
    if any(o["id"] not in (me["id"],mod) and int(o.get("allow",0)) & WRITE
           for o in known["permission_overwrites"]):
        raise ValueError("Unexpected posting permissions")
    guide = GUIDE.format(known=ref(KNOWN), qa=qa, bugs=bugs,
        unit="post" if forum else "thread",
        start="create a post with a specific title." if forum else
              "send a short description here, then start a thread on your message and add the details there.",
        tags=("Select a topic tag and 🔴 Unresolved. When fixed, replace 🔴 Unresolved with 🟢 Solved." if forum else
              "Use a topic and status in the thread title. Pick from " + ", ".join(TOPICS) + ". Start with 🔴 Unresolved."))
    support = find(channels, HELP, kind)
    if not support:
        data = dict(name=HELP, type=kind, parent_id=parent["id"])
        if forum:
            data.update(topic=guide, available_tags=[dict(name=t,moderated=False) for t in TAGS])
        else:
            data.update(topic="One public thread per problem. Put [Topic] [Unresolved] in the title, then rename it [Solved] and share the fix.")
        support = call(PATH,data)
    fresh = call(PATH)
    support = find(fresh, HELP, kind)
    known = find(fresh, KNOWN)
    verify(known, "read")
    if not support or support["permission_overwrites"]:
        raise ValueError("Check help channel")
    if forum and (support["topic"] != guide or [t["name"] for t in support["available_tags"]] != TAGS
                  or any(t.get("moderated") for t in support["available_tags"])):
        raise ValueError("Check forum tags and guide")
    print("Verified help channel", kind, "https://discord.com/channels/"+GUILD+"/"+support["id"])
    def publish(ch, text, replace_id=None):
        path = "/channels/" + ch["id"] + "/messages"
        prior = call(path + "?limit=100")
        msg = next((m for m in prior if m["author"]["id"] == me["id"] and m.get("content")==text),None)
        if not msg:
            previous = next((m for m in prior if m["id"] == replace_id and m["author"]["id"] == me["id"]),None)
            if previous:
                msg = call(path+"/"+replace_id,dict(content=text,allowed_mentions={"parse":[]}),method="PATCH")
        if not msg:
            if len(prior) >= 100:
                raise ValueError("Review previous messages first")
            msg = call(path,dict(content=text,flags=4,allowed_mentions={"parse":[]}))
        if call(path+"/"+msg["id"])["content"] != text:
            raise ValueError("Message check failed")
        print("Verified",ch["name"],"https://discord.com/channels/"+GUILD+"/"+ch["id"]+"/"+msg["id"])
    mention = "<#" + support["id"] + ">"
    if not forum:
        publish(support,guide)
    publish(known,NOTICE.format(help=mention,bugs=bugs),"1586600073498988676" if old else None)
    publish(find(channels,"q-and-a"),"**Where should I ask?**\nKeep general questions here. For a specific problem, check " +
            ref(KNOWN) + " for a workaround, then open a " + ("post" if forum else "thread") + " in " + mention +
            ". If you can reproduce a defect, report it in " + bugs + ".","1586600077231784039" if old else None)
    if old:
        redirect = "**Troubleshooting has moved**\nStart a post in " + mention + " and choose a topic and status. Previous discussions remain here for reference."
        publish(old,redirect,"1586600070680281200")
        if old["name"] == HELP:
            call("/channels/"+OLD,dict(name=ARCHIVE,topic="Previous discussions. Open new cases in "+mention+".",
                 permission_overwrites=overrides(me["id"],mod)),method="PATCH")
        archived = find(call(PATH),ARCHIVE)
        verify(archived,"read")
        print("Verified read-only archive",archived["id"])
    ensure_last(call)


if __name__ == "__main__":
    configure(api)
