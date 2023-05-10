import unittest

from conf_parser.conf_parser import ConfParser
from utils.args import get_args


class MyTestCase(unittest.TestCase):
    def test_something(self):
        args = get_args()
        conf_parser = ConfParser(args)


if __name__ == '__main__':
    unittest.main()
