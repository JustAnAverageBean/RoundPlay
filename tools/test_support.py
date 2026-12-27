import unittest
import support_channels as s
from channel_order import TARGET


class Support(unittest.TestCase):
    def test_both_modes(self):
        for forum in (True,False):
            channels = [dict(id="1",type=4,name="Community"),dict(id=TARGET,type=0,name="waffles-vs-pancakes",position=1,parent_id="1"),
                        dict(id="2",type=4,name="Testing",permission_overwrites=[]),
                        dict(id="3",type=0,name="q-and-a"),dict(id="4",type=0,name="bug-reports")]
            posts = {}
            def call(path,data=None,method=None):
                if method=="PATCH":
                    if path=="/channels/"+s.OLD:
                        old.update(data)
                        return old
                    posts[path].update(data)
                    return posts[path]
                if path == "/users/@me":
                    return dict(id="99",bot=True)
                if path == s.BASE:
                    return {"features":["COMMUNITY"] if forum else []}
                if path == s.BASE+"/roles":
                    return [dict(id=s.GUILD,name="@everyone",permissions=str(s.VIEW|s.WRITE)),dict(id="11",name="Moderator",managed=False)]
                if path == s.PATH:
                    if not data:
                        return list(channels)
                    channels.append({"id":str(len(channels)+1),"permission_overwrites":[],**data})
                    return channels[-1]
                if "?" in path:
                    return [m for k,m in posts.items() if k.startswith(path.split("?")[0]+"/")]
                if data is None:
                    return posts[path]
                self.assertLess(len(data["content"]),2000)
                msg = dict(data,id=str(len(posts)+1),author=dict(id="99"))
                posts[path+"/"+msg["id"]]=msg
                return msg
            s.configure(call)
            s.configure(call)
            self.assertEqual(len(channels),7)
            self.assertEqual(len(posts),2 if forum else 3)
            self.assertEqual(channels[-1]["type"],15 if forum else 0)
            if not forum:
                old=channels[-1]
                original=old["id"]
                old["id"]=s.OLD
                for key,new_id in zip(list(posts),["1586600070680281200","1586600073498988676","1586600077231784039"]):
                    msg=posts.pop(key)
                    msg["id"]=new_id
                    posts[key.rsplit("/",1)[0].replace("/channels/"+original+"/","/channels/"+s.OLD+"/")+"/"+new_id]=msg
                forum=True
                s.configure(call)
                s.configure(call)
                self.assertEqual(old["name"],s.ARCHIVE)
                self.assertEqual(len(posts),3)
                self.assertEqual(len(channels),8)
