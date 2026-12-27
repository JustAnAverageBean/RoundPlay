import unittest
import discord_setup as d


class Server(unittest.TestCase):
    def setUp(self):
        self.db = {d.BASE + "/channels": [{"name": "general", "id": "100", "type": 0}],
                   d.BASE + "/roles": []}
        self.writes = 0

    def api(self, path, data=None):
        if path == "/users/@me":
            return {"bot": True, "id": "123"}
        if data is None:
            return self.db.get(path.split("?")[0], [])
        self.writes += 1
        item = dict(data, id=str(self.writes), managed=False)
        self.db.setdefault(path, []).append(item)
        return item

    def test_preview(self):
        d.setup(self.api)
        self.assertEqual(self.writes, 0)

    def test_repeat(self):
        d.setup(self.api, True)
        self.assertEqual(self.writes, 28)
        d.setup(self.api, True)
        self.assertEqual(self.writes, 28)
        self.assertTrue(all(r["permissions"] == "0" for r in self.db[d.BASE+"/roles"]))
        self.assertEqual(len([p for p in self.db if p.endswith("/messages")]), 3)

    def test_existing_rules(self):
        self.db[d.BASE+"/channels"].append(dict(name="rules",type=0,id="99"))
        d.setup(self.api, True)
        self.assertNotIn("/channels/99/messages", self.db)
