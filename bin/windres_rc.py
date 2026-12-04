# -*- coding: utf-8 -*-
# SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
# SPDX-License-Identifier: BSD-2-Clause
"""Minimal GNU windres-compatible wrapper backed by MSVC rc.exe and cvtres.exe for Windows ARM64."""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

_MSYS_DRIVE_RE = re.compile(r"^/([a-zA-Z])(/.*)?$")


def to_windows_path(value: str) -> str:
    match = _MSYS_DRIVE_RE.match(value)
    if match:
        drive = match.group(1).upper()
        rest = (match.group(2) or "").replace("/", "\\")
        return f"{drive}:{rest or '\\'}"
    return value


def normalize_define(value: str) -> str:
    return value.replace('\\"', '"')


def parse_windres_args(argv: list[str]) -> tuple[list[str], str | None, str | None, str]:
    rc_args: list[str] = []
    input_file: str | None = None
    output_file: str | None = None
    output_format = "coff"

    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-i", "--input") and i + 1 < len(argv):
            input_file = argv[i + 1]
            i += 2
        elif arg.startswith("--input="):
            input_file = arg.split("=", 1)[1]
            i += 1
        elif arg in ("-o", "--output") and i + 1 < len(argv):
            output_file = argv[i + 1]
            i += 2
        elif arg.startswith("--output="):
            output_file = arg.split("=", 1)[1]
            i += 1
        elif arg in ("-O", "--output-format") and i + 1 < len(argv):
            output_format = argv[i + 1].lower()
            i += 2
        elif arg.startswith("--output-format="):
            output_format = arg.split("=", 1)[1].lower()
            i += 1
        elif arg in ("-I", "--include-dir") and i + 1 < len(argv):
            rc_args.extend(["/I", to_windows_path(argv[i + 1])])
            i += 2
        elif arg.startswith("-I") and len(arg) > 2:
            rc_args.extend(["/I", to_windows_path(arg[2:])])
            i += 1
        elif arg.startswith("--include-dir="):
            rc_args.extend(["/I", to_windows_path(arg.split("=", 1)[1])])
            i += 1
        elif arg in ("-D", "--define") and i + 1 < len(argv):
            rc_args.extend(["/D", normalize_define(argv[i + 1])])
            i += 2
        elif arg.startswith("-D") and len(arg) > 2:
            rc_args.extend(["/D", normalize_define(arg[2:])])
            i += 1
        elif arg.startswith("--define="):
            rc_args.extend(["/D", normalize_define(arg.split("=", 1)[1])])
            i += 1
        elif arg in ("-U", "--undefine") and i + 1 < len(argv):
            rc_args.extend(["/U", argv[i + 1]])
            i += 2
        elif arg.startswith("-U") and len(arg) > 2:
            rc_args.extend(["/U", arg[2:]])
            i += 1
        elif arg in ("-J", "--input-format", "-F", "--target", "--preprocessor", "--preprocessor-arg", "-c", "--codepage", "-l", "--language") and i + 1 < len(argv):
            i += 2
        elif arg.startswith(("--input-format=", "--target=", "--preprocessor=", "--preprocessor-arg=", "--codepage=", "--language=")):
            i += 1
        elif arg in ("--use-temp-file", "-v", "--verbose"):
            i += 1
        elif arg.startswith("-"):
            i += 1
        else:
            if input_file is None:
                input_file = arg
            elif output_file is None:
                output_file = arg
            i += 1

    return rc_args, input_file, output_file, output_format


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    if any(a in ("-V", "--version") for a in argv):
        print("windres_rc (MSVC ARM64 wrapper) 1.0")
        return 0

    rc_args, input_file, output_file, output_format = parse_windres_args(argv)
    if not input_file or not output_file:
        sys.stderr.write("windres_rc: both input and output files are required\n")
        return 1

    win_input = to_windows_path(input_file)
    win_output = to_windows_path(output_file)

    if output_format == "res" or Path(win_output).suffix.lower() == ".res":
        rc_cmd = ["rc.exe", "/nologo", *rc_args, "/fo", win_output, win_input]
        return subprocess.run(rc_cmd, check=False).returncode

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_res = os.path.join(tmpdir, "resource.res")
        rc_cmd = ["rc.exe", "/nologo", *rc_args, "/fo", tmp_res, win_input]
        res = subprocess.run(rc_cmd, check=False)
        if res.returncode != 0:
            return res.returncode
        cvt_cmd = ["cvtres.exe", "/nologo", "/MACHINE:ARM64", f"/OUT:{win_output}", tmp_res]
        return subprocess.run(cvt_cmd, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
