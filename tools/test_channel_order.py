import unittest
import channel_order as order


class Order(unittest.TestCase):
    def test_extra_channel(self):
        channels = [dict(id="1", type=4, name="Community"),
                    dict(id=order.TARGET, parent_id="1", type=0, position=3),
                    dict(id="1586595433139019952", parent_id="1", type=0, position=3),
                    dict(id="5", parent_id="2", type=0, position=12)]
        changes = []
        def call(path, data=None, method=None):
            if method:
                self.assertEqual(method, "PATCH")
                self.assertEqual(data, [dict(id=order.TARGET, position=4)])
                changes.append(data)
                channels[1].update(data[0])
            return channels
        order.ensure_last(call)
        order.ensure_last(call)
        self.assertEqual(len(changes),1)
