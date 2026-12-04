#!/usr/bin/env python3
"""
Patch buildozer to use existing zlib header location in Termux
"""

import os
import sys

# Find buildozer path
buildozer_py = "/data/data/com.termux/files/usr/lib/python3.14/site-packages/buildozer/targets/android.py"
patch_file = "/data/data/com.termux/files/home/avitohdd/buildozer_zlib_patch.py"

# Read original file
with open(buildozer_py, 'r') as f:
    content = f.read()

# Find the exact line to patch
# Look for the exact error message
lines = content.split('\n')
for i, line in enumerate(lines):
    if 'zlib headers must be installed' in line:
        target_line = i
        break

# Insert patch logic
new_lines = []
inserted = False
for i, line in enumerate(lines):
    new_lines.append(line)
    if i == target_line + 2:  # After the error message
        # Add check for existing header
        new_lines.append("            if is_debian_like and not buildops.file_exists('/data/data/com.termux/files/usr/include/zlib.h'):")
        new_lines.append("                raise BuildozerException(")
        new_lines.append("                    'zlib headers already installed at /data/data/com.termux/files/usr/include/zlib.h',")
        new_lines.append("                    'no need to install zlib1g-dev')")
        inserted = True

# Write patch file
with open(f"/data/data/com.termux/files/home/avitohdd/buildozer_zlib_patch.py", "w") as f:
    f.write("# Auto-generated patch for buildozer zlib check\n")
    f.write("import os\n")
    f.write("def check_zlib_header():\n")
    f.write("    if os.path.exists('/data/data/com.termux/files/usr/include/zlib.h'):\n")
    f.write("        return True\n")
    f.write("    raise Exception('zlib headers missing')\n")

# Apply patch
with open(buildozer_py, 'w') as f:
    for i, line in enumerate(lines):
        f.write(line + "\n")
        if i == target_line + 2 and not inserted:
            f.write("            if is_debian_like and not buildops.file_exists('/data/data/com.termux/files/usr/include/zlib.h'):\n")
            f.write("                raise BuildozerException(\n")
            f.write("                    'zlib headers already installed at /data/data/com.termux/files/usr/include/zlib.h',\n")
            f.write("                    'no need to install zlib1g-dev')\n")
            inserted = True

print("Patch applied to buildozer.py")