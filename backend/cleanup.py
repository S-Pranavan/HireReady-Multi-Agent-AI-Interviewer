# Cleanup script for helper files

import os
import glob

print("=" * 70)
print("PHASE 6: CLEANUP - Removing Helper Scripts")
print("=" * 70)

# List of helper scripts to remove
helper_scripts = [
    'fix_langgraph.py',
    'replace_interviewer_node.py',
    'update_interviewer.py',
    'rebuild_interviewer.py',
    'fix_indent.py',
    'fix_indent2.py',
    'update_config.py',
    'update_grade_answer.py',
    'add_parse_method.py',
    'add_get_resources.py',
    'fix_max_score.py',
    'update_report.py',
    'add_pdf_endpoint.py',
    'check_knowledge.py',
    'verify_phases.py',
    'test_system.py'
]

removed_count = 0
kept_count = 0

for script in helper_scripts:
    if os.path.exists(script):
        os.remove(script)
        print(f"✅ Removed: {script}")
        removed_count += 1
    else:
        print(f"⚠️  Not found: {script}")
        kept_count += 1

# Keep only these important files
important_files = ['main.py', 'state.py', 'config.py', 'schemas.py']
print(f"\n📁 Keeping core files: {', '.join(important_files)}")

print("\n" + "=" * 70)
print(f"Cleanup Complete: {removed_count} files removed, {kept_count} already clean")
print("=" * 70)
