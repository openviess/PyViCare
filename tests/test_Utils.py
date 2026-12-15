import os
import stat
import sys
import tempfile
import unittest
from datetime import timedelta

import pytest

from PyViCare.PyViCareUtils import (
    open_private_file,
    parse_time_as_delta,
    restrict_to_owner,
)


class UtilTests(unittest.TestCase):

    def test_parse_timespan(self):
        self.assertEqual(timedelta(hours=2, minutes=4), parse_time_as_delta("02:04"))
        self.assertEqual(timedelta(hours=24, minutes=0), parse_time_as_delta("24:00"))


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX file modes")
class OpenPrivateFileTest(unittest.TestCase):

    def test_new_file_is_owner_only(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "token.save")
            with open_private_file(path, "wb") as f:
                f.write(b"secret")
            self.assertEqual(0o600, stat.S_IMODE(os.stat(path).st_mode))

    def test_existing_world_readable_file_is_tightened(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "token.json")
            with open(path, "w") as f:
                f.write("old")
            os.chmod(path, 0o644)
            with open_private_file(path) as f:
                f.write("new")
            self.assertEqual(0o600, stat.S_IMODE(os.stat(path).st_mode))
            with open(path) as f:
                self.assertEqual("new", f.read())

    def test_restrict_to_owner(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "token.json")
            with open(path, "w") as f:
                f.write("old")
            os.chmod(path, 0o644)
            restrict_to_owner(path)
            self.assertEqual(0o600, stat.S_IMODE(os.stat(path).st_mode))
