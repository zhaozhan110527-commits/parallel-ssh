#  This file is part of parallel-ssh.
#  Copyright (C) 2014-2025 Panos Kittenis.
#  Copyright (C) 2014-2025 parallel-ssh Contributors.
#
#  This library is free software; you can redistribute it and/or
#  modify it under the terms of the GNU Lesser General Public
#  License as published by the Free Software Foundation, version 2.1.


"""Downloads to a relative local path must create directories
relative to the current directory, not at the filesystem root."""

import os
import tempfile
import unittest

from pssh.clients.native.single import SSHClient
from pssh.exceptions import SFTPError


class FakeSFTP:
    def stat(self, *args):
        pass

    def opendir(self, *args):
        pass


class LocalDownloadPathTest(unittest.TestCase):

    def make_client(self):
        client = object.__new__(SSHClient)
        client.host = 'example.com'
        client.eagain = lambda func, *args: None

        def not_a_directory(*args):
            raise SFTPError('not a directory')
        client._sftp_openfh = not_a_directory
        self.copied = []
        client.sftp_get = lambda sftp, remote, local: self.copied.append(local)
        client._scp_recv = lambda remote, local: self.copied.append(local)
        return client

    def test_copy_remote_file_relative_path(self):
        client = self.make_client()
        with tempfile.TemporaryDirectory() as tmp:
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                client.copy_remote_file('/remote/file.txt',
                                        'downloads/nested/file.txt',
                                        sftp=FakeSFTP())
                self.assertTrue(os.path.isdir(
                    os.path.join(tmp, 'downloads', 'nested')))
            finally:
                os.chdir(cwd)
        self.assertEqual(self.copied, ['downloads/nested/file.txt'])

    def test_scp_recv_relative_path(self):
        client = self.make_client()
        with tempfile.TemporaryDirectory() as tmp:
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                client.scp_recv('/remote/file.txt',
                                'downloads/nested/file.txt')
                self.assertTrue(os.path.isdir(
                    os.path.join(tmp, 'downloads', 'nested')))
            finally:
                os.chdir(cwd)
        self.assertEqual(self.copied, ['downloads/nested/file.txt'])

    def test_copy_remote_file_bare_filename(self):
        client = self.make_client()
        with tempfile.TemporaryDirectory() as tmp:
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                client.copy_remote_file('/remote/file.txt', 'file.txt',
                                        sftp=FakeSFTP())
            finally:
                os.chdir(cwd)
        self.assertEqual(self.copied, ['file.txt'])


if __name__ == '__main__':
    unittest.main()
