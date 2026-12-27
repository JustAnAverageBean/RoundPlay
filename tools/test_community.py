import unittest
import community as c


class Community(unittest.TestCase):
    def test_repeat(self):
        channels = [dict(id="1",name="Community",type=4),dict(id="2",name="Start Here",type=4),
                    dict(id="3",name="welcome",type=0,parent_id="2")]
        posts = {}
        def call(path, data=None, *, method=None):
            if path == "/users/@me":
                return dict(bot=True,id="99")
            if path == c.BASE + "/channels":
                if not data:
                    return channels
                channels.append(dict(data,id=str(len(channels)+1)))
                return channels[-1]
            if "?" in path:
                return [m for k,m in posts.items() if k.startswith(path.split("?")[0]+"/")]
            if not data:
                return posts[path]
            self.assertEqual(data["allowed_mentions"]["parse"],[])
            self.assertLess(len(data["content"]),2000)
            if method == "PATCH":
                posts[path].update(data)
                return posts[path]
            msg = dict(data,id=str(len(posts)+1),author=dict(id="99"))
            posts[path+"/"+msg["id"]] = msg
            return msg
        c.publish(call)
        c.publish(call)
        self.assertEqual(len(channels),8)
        self.assertEqual(len(posts),6)
        guide = posts["/channels/3/messages/6"]
        full = guide["content"]
        self.assertEqual(full.count("First post"),5)
        guide["content"] = "\n\n".join(line for line in full.split("\n\n") if "Find collaborators" not in line)
        c.publish(call)
        self.assertEqual(guide["content"],full)
        self.assertEqual(len(posts),6)
        channels[-1]["topic"] = "Changed by owner"
        with self.assertRaises(ValueError):
            c.publish(call)
