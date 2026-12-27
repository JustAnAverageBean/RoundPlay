import unittest
import discord_archive as a


class Archive(unittest.TestCase):
    def test_publish_twice(self):
        channels = [dict(name="Start Here",type=4,id="1"),dict(name="Design",type=4,id="2"),
                    dict(name="renders",type=0,parent_id="2",id="3")]
        messages = {}
        def call(path, data=None):
            if path == "/users/@me":
                return dict(id="10",bot=True)
            if path == a.BASE + "/channels":
                if data is None:
                    return channels
                channels.append(dict(data,id="4"))
                return channels[-1]
            if "?" in path:
                return [v for k,v in messages.items() if k.startswith(path.split("?")[0]+"/")]
            if data is None:
                return messages[path]
            self.assertLess(len(data["content"]),2000)
            self.assertEqual(data["allowed_mentions"]["parse"],[])
            item = dict(data,id=str(len(messages)),author=dict(id="10"))
            messages[path + "/" + item["id"]] = item
            return item
        a.publish(call)
        a.publish(call)
        self.assertEqual(len(messages),3)
        self.assertEqual(len(channels),4)
