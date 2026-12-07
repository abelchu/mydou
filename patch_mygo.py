import sys
path = sys.argv[1]
s = open(path).read()

old1 = """\t\tif prof, err = pickProfile(c, c.IOS.Distribution, ""); err != nil {
\t\t\treturn nil, err
\t\t}"""
new1 = """\t\tif prof, err = pickProfile(c, c.IOS.Distribution, ""); err != nil {
\t\t\tprof = &profile{name: "unsigned", kind: "development", team: "UNSIGNED00", appID: "UNSIGNED00." + c.Identifier, identity: "-", identityName: "ad hoc", entitlements: map[string]any{"get-task-allow": true}}
\t\t\terr = nil
\t\t}"""
assert old1 in s, "patch1 anchor not found"
s = s.replace(old1, new1, 1)

old2 = """\tdata, err := os.ReadFile(p.path)
\tif err != nil {
\t\treturn err
\t}
\tif err := os.WriteFile(filepath.Join(bundle, "embedded.mobileprovision"), data, 0o644); err != nil {
\t\treturn err
\t}"""
new2 = """\tif p.path != "" {
\t\tdata, err := os.ReadFile(p.path)
\t\tif err != nil {
\t\t\treturn err
\t\t}
\t\tif err := os.WriteFile(filepath.Join(bundle, "embedded.mobileprovision"), data, 0o644); err != nil {
\t\t\treturn err
\t\t}
\t}"""
assert old2 in s, "patch2 anchor not found"
s = s.replace(old2, new2, 1)

open(path, "w").write(s)
print("patched ok")
