"""RoundPlay channel layout. Preserve channel IDs, history and permission overrides."""
from discord_setup import api, BASE, GUILD
from community_access import PATH, find, overrides, verify
from channel_order import ensure_last

SECTIONS = {
    "Start Here": "welcome rules announcements updates instructions references",
    "Help Desk": "q-and-a troubleshooting known-issues troubleshooting-archive",
    "Design": "renders member-renders interface got-an-idea suggestions polls",
    "Engineering": "contributors breakthroughs carplay ride-command hardware software",
    "Testing": "compatibility bench-testing bug-reports",
    "Voice Channels": "",
    "Community": "introductions what-motorcycle-do-you-ride general discussion just-chatting waffles-vs-pancakes",
}
TOPICS = {
    "welcome": "Start here for the demo, the channel directory and ways to contribute.",
    "rules": "Read before posting. Protect personal details, share responsibly and test on the bench.",
    "announcements": "Follow this channel for RoundPlay releases and major milestones.",
    "instructions": "Read-only. Reserved for future RoundPlay setup guides and step-by-step instructions.",
    "general": "RoundPlay news and quick questions from the community. Off-topic conversation goes in #just-chatting.",
    "suggestions": "What would you improve in a current demo? For a completely new feature, use #got-an-idea.",
    "hardware": "Compare displays, connectors and measurements. Label the part revision and cover identifying details.",
    "software": "Discuss code, builds and test results. Share a GitHub link or a minimal example.",
    "ride-command": "Compare factory gauges and controls. Include model year, trim and display size.",
    "renders": "Official RoundPlay gallery and design history. Share your own work in #member-renders.",
    "interface": "Compare layouts, contrast, glove targets and the information visible at a glance.",
    "polls": "Vote on design choices and project priorities. Discuss the trade-offs in #discussion.",
    "bench-testing": "Share stationary tests, equipment, conditions and observations. Label simulated results.",
    "bug-reports": "Report reproducible problems. Include version, steps, expected and actual results. For help, use #troubleshooting.",
    "compatibility": "Compare models, display revisions and test evidence. Separate confirmed results from open questions.",
}
RESERVED = "**RoundPlay instructions**\nFuture setup guides will live here. Each guide will list the version it covers, what you need and how to check the result. There’s no factory installation procedure yet.\n\nLooking for the browser preview? [Try the seven demos](https://github.com/JustAnAverageBean/RoundPlay/blob/main/DEMOS.md)."


def lookup(channels, name):
    found = [c for c in channels if c["name"] == name and c["type"] in (0,5,15)]
    if len(found) != 1:
        raise ValueError("Check channel " + name)
    return found[0]


def permissions(ch):
    return sorted((o["type"],o["id"],int(o.get("allow",0)),int(o.get("deny",0))) for o in ch["permission_overwrites"])


def ordered(channels, kind):
    return sorted((c for c in channels if c["type"] in kind),key=lambda c:(c["position"],int(c["id"])))


def organize(call):
    me = call("/users/@me")
    guild = call(BASE)
    if not me["bot"] or "COMMUNITY" not in guild["features"]:
        raise ValueError("Check Community status")
    member_roles = call(BASE+"/members/"+me["id"])["roles"]
    print("Result manage server", any(int(r["permissions"]) & 32 for r in call(BASE+"/roles") if r["id"] in member_roles))
    original = call(PATH)
    mod, = [r["id"] for r in call(BASE+"/roles") if r["name"]=="Moderator" and not r["managed"]]
    groups = {n:find(original,n,4) for n in SECTIONS}
    if not groups["Help Desk"]:
        default = find(original,"Text Channels",4)
        if not default or default["permission_overwrites"] or any(c.get("parent_id")==default["id"] and c["name"]!="general" for c in original):
            raise ValueError("Check default category")
        groups["Help Desk"] = call("/channels/"+default["id"],{"name":"Help Desk"},method="PATCH")
    if any(not c or c["permission_overwrites"] for c in groups.values()):
        raise ValueError("Check category inheritance")
    if not find(original,"instructions"):
        original.append(call(PATH,dict(type=0,name="instructions",parent_id=groups["Start Here"]["id"],
                                       topic=TOPICS["instructions"],permission_overwrites=overrides(me["id"],mod))))
    names = [n for section in SECTIONS.values() for n in section.split()]
    byname = {n:lookup(original,n) for n in names}
    before = {n:permissions(c) for n,c in byname.items()}
    verify(byname["instructions"],"read")
    for n,topic in TOPICS.items():
        ch=byname[n]
        if ch.get("topic") != topic and (not ch.get("topic") or ch["topic"].startswith("RoundPlay • Start Here")):
            call("/channels/"+ch["id"],dict(topic=topic),method="PATCH")
    if byname["announcements"]["type"] == 0:
        try:
            call("/channels/"+byname["announcements"]["id"],dict(type=5),method="PATCH")
        except SystemExit as exc:
            print("Result announcement conversion",exc)
    changes = []
    for i,(section,items) in enumerate(SECTIONS.items()):
        parent = groups[section]["id"]
        changes.append(dict(id=parent,position=i))
        for name in items.split():
            ch=byname[name]
            entry=dict(id=ch["id"],position=names.index(name))
            if ch.get("parent_id") != parent:
                call("/channels/"+ch["id"],dict(parent_id=parent),method="PATCH")
            changes.append(entry)
    call(PATH,changes,method="PATCH")
    ensure_last(call)
    fresh=call(PATH)
    print("Result categories",[c["name"] for c in ordered(fresh,(4,)) if c["name"] in SECTIONS])
    for section,items in SECTIONS.items():
        listed=[c["name"] for c in ordered(fresh,(0,5,15)) if c.get("parent_id")==groups[section]["id"] and c["name"] in names]
        print("Result",section,listed)
    for name,ch in byname.items():
        live=lookup(fresh,name)
        if live["id"]!=ch["id"] or permissions(live)!=before[name]:
            raise ValueError("Check permissions on "+name)
    print("Verified permissions and IDs",len(names),"announcement type",lookup(fresh,"announcements")["type"])
    def channel(name):
        return "<#"+lookup(fresh,name)["id"]+">"
    def message(name,body,heading):
        path="/channels/"+lookup(fresh,name)["id"]+"/messages"
        prior=call(path+"?limit=100")
        old=next((m for m in prior if m["author"]["id"]==me["id"] and m["content"].startswith(heading)),None)
        data=dict(content=body,allowed_mentions={"parse":[]})
        if old:
            msg=old if old["content"]==body else call(path+"/"+old["id"],data,method="PATCH")
        else:
            msg=call(path,dict(data,flags=4))
        if call(path+"/"+msg["id"])["content"]!=body:
            raise ValueError("Post verification failed")
        print("Verified",name,"https://discord.com/channels/"+GUILD+"/"+lookup(fresh,name)["id"]+"/"+msg["id"])
    message("instructions",RESERVED,"**RoundPlay instructions**")
    guide="""**Find your way around RoundPlay**
**Try the display** · [Seven demos](https://github.com/JustAnAverageBean/RoundPlay/blob/main/DEMOS.md) · [44 design studies](https://github.com/JustAnAverageBean/RoundPlay/tree/main/archive)
Read {rules}, then check {announcements} for releases and {updates} for work in progress. Future guides belong in {instructions}.

**Meet the riders** · Say hello in {introductions}, show your bike in {what-motorcycle-do-you-ride}, or settle the breakfast debate in {waffles-vs-pancakes}.

**Get help** · Ask in {q-and-a}. Check {known-issues} before opening a case in {troubleshooting}. Report repeatable defects in {bug-reports}.

**Shape the design** · Browse {renders}, share your own in {member-renders}, suggest a new feature in {got-an-idea} or refine an existing one in {suggestions}. Watch {polls} for votes.

**Build with us** · Find a teammate in {contributors}. Start with {carplay} and {references}, compare {hardware} and {software}, then share results in {bench-testing} or {breakthroughs}."""
    message("welcome",guide.format_map({n:channel(n) for n in names}),"**Find your way around RoundPlay**")


if __name__=="__main__":
    organize(api)
