import unittest
import community_access as a


class Access(unittest.TestCase):
    def test_visibility(self):
        ch = dict(permission_overwrites=[dict(id=a.GUILD,deny=str(a.VIEW))])
        a.verify(ch,"private")
        ch["permission_overwrites"].append(dict(id="anything",allow=str(a.VIEW)))
        with self.assertRaises(ValueError):
            a.verify(ch,"private")

    def test_threads(self):
        ch = dict(permission_overwrites=a.overrides("bot","mod"))
        a.verify(ch,"read")
        ch["permission_overwrites"][0]["deny"]=str(a.SEND)
        with self.assertRaises(ValueError):
            a.verify(ch,"read")
