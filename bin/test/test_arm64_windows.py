# -*- coding: utf-8 -*-
# SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
# SPDX-License-Identifier: BSD-2-Clause

import unittest

import windres_rc
from CraftCompiler import CraftCompiler, CraftCompilerSignature
from CraftSetupHelper import SetupHelper


class TestArm64WindowsSupport(unittest.TestCase):
    def test_parse_arm64_msvc_abis(self):
        self.assertEqual(
            CraftCompilerSignature.parseAbi("windows-msvc2026_arm64-cl").signature,
            ("windows", "cl", "msvc2026", "arm64"),
        )
        self.assertEqual(
            CraftCompilerSignature.parseAbi("windows-cl-msvc2026-arm64").signature,
            ("windows", "cl", "msvc2026", "arm64"),
        )
        self.assertEqual(
            CraftCompilerSignature.parseAbi("windows-msvc2022_arm64-cl").signature,
            ("windows", "cl", "msvc2022", "arm64"),
        )

    def test_msvc_component_arch_suffix(self):
        self.assertEqual(SetupHelper._msvcComponentArchSuffix(CraftCompiler.Architecture.arm64), "ARM64")
        self.assertEqual(SetupHelper._msvcComponentArchSuffix(CraftCompiler.Architecture.x86_64), "x86.x64")
        self.assertEqual(SetupHelper._msvcComponentArchSuffix(CraftCompiler.Architecture.x86_32), "x86.x64")

    def test_msvc_vcvars_arch(self):
        self.assertEqual(
            SetupHelper._msvcVcvarsArch(
                CraftCompiler.Architecture.arm64,
                native=True,
                hostArchitecture=CraftCompiler.Architecture.arm64,
            ),
            "arm64",
        )
        self.assertEqual(
            SetupHelper._msvcVcvarsArch(
                CraftCompiler.Architecture.arm64,
                native=True,
                hostArchitecture=CraftCompiler.Architecture.x86_64,
            ),
            "amd64_arm64",
        )
        self.assertEqual(
            SetupHelper._msvcVcvarsArch(
                CraftCompiler.Architecture.arm64,
                native=False,
                hostArchitecture=CraftCompiler.Architecture.x86_32,
            ),
            "x86_arm64",
        )
        self.assertEqual(
            SetupHelper._msvcVcvarsArch(
                CraftCompiler.Architecture.x86_64,
                native=True,
                hostArchitecture=CraftCompiler.Architecture.x86_64,
            ),
            "amd64",
        )

    def test_windres_path_conversion(self):
        self.assertEqual(windres_rc.to_windows_path("/c/CraftRoot/include"), "C:\\CraftRoot\\include")
        self.assertEqual(windres_rc.to_windows_path("/q"), "Q:\\")
        self.assertEqual(windres_rc.to_windows_path("src/foo.rc"), "src/foo.rc")

    def test_windres_arg_parsing(self):
        rc_args, infile, outfile, fmt = windres_rc.parse_windres_args(
            [
                "--target=pe-x86-64",
                "-I",
                "/c/src/include",
                "-I/d/extra",
                "-DVERSION=1",
                "-D",
                "UNICODE",
                "-O",
                "coff",
                "-i",
                "/c/src/app.rc",
                "-o",
                "/c/build/app.o",
            ]
        )
        self.assertEqual(rc_args, ["/I", "C:\\src\\include", "/I", "D:\\extra", "/D", "VERSION=1", "/D", "UNICODE"])
        self.assertEqual(infile, "/c/src/app.rc")
        self.assertEqual(outfile, "/c/build/app.o")
        self.assertEqual(fmt, "coff")

    def test_windres_escaped_string_define(self):
        rc_args, infile, outfile, fmt = windres_rc.parse_windres_args(
            [
                r'-DPACKAGE_VERSION_STRING=\"1.4.1\"',
                "-DPACKAGE_VERSION_MAJOR=1",
                "-i",
                "/c/_/7039cdd4/libunistring-1.4.1/lib/libunistring.rc",
                "--output-format=coff",
                "-o",
                ".libs/libunistring.res.obj",
            ]
        )
        self.assertEqual(rc_args, ["/D", 'PACKAGE_VERSION_STRING="1.4.1"', "/D", "PACKAGE_VERSION_MAJOR=1"])
        self.assertEqual(infile, "/c/_/7039cdd4/libunistring-1.4.1/lib/libunistring.rc")
        self.assertEqual(outfile, ".libs/libunistring.res.obj")
        self.assertEqual(fmt, "coff")

    def test_windres_positional_args(self):
        rc_args, infile, outfile, fmt = windres_rc.parse_windres_args(["--use-temp-file", "in.rc", "out.res", "-O", "res"])
        self.assertEqual(rc_args, [])
        self.assertEqual(infile, "in.rc")
        self.assertEqual(outfile, "out.res")
        self.assertEqual(fmt, "res")


if __name__ == "__main__":
    unittest.main()
