"""Validate the outreach page before (or after) publishing. Exits 1 on any problem.
Checks: exactly one `const LEADS = ` line, it parses as JSON on a single line, nothing follows it
but `;` and the STATES line, ids are unique, and lead count is as expected.
Usage: check_page.py page.html [expected_lead_count]"""
import json, sys

h = open(sys.argv[1], encoding="utf-8").read()
errs = []
lines = h.split("\n")
idx = [i for i, l in enumerate(lines) if l.startswith("const LEADS = ")]
if len(idx) != 1:
    errs.append(f"expected one LEADS line, found {len(idx)}")
else:
    line = lines[idx[0]]
    body = line[len("const LEADS = "):]
    if not body.endswith(";"):
        errs.append("LEADS line does not end with ';' (it was split across lines or has trailing junk)")
    else:
        try:
            leads = json.loads(body[:-1])
            ids = [l["id"] for l in leads]
            if len(ids) != len(set(ids)):
                errs.append("duplicate lead ids")
            if len(sys.argv) > 2 and len(leads) != int(sys.argv[2]):
                errs.append(f"expected {sys.argv[2]} leads, found {len(leads)}")
            print(f"LEADS ok: {len(leads)} leads")
        except Exception as e:
            errs.append(f"LEADS JSON invalid: {e}")
    nxt = lines[idx[0] + 1] if idx[0] + 1 < len(lines) else ""
    if not nxt.startswith("const STATES"):
        errs.append(f"line after LEADS should start with 'const STATES', got: {nxt[:60]!r}")
if "</script>" not in h or h.count("const LEADS") != 1:
    errs.append("page structure looks wrong (missing </script> or repeated LEADS)")
if errs:
    print("PAGE CHECK FAILED:\n- " + "\n- ".join(errs))
    sys.exit(1)
print("page check passed")
