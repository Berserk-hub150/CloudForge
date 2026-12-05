from common import *
TOOLS={
"remotes":("Configured remotes","List configured rclone remote names, not credentials.",[]),
"browse":("Browse cloud files","Read-only recursive listing (maximum 5,000 returned entries).",[("remote","Remote:path","","text")]),
"size":("Storage usage","Read file count and total bytes.",[("remote","Remote:path","","text")]),
"duplicates":("Duplicate candidates","Group same-size files; matching available hashes confirm candidates.",[("remote","Remote:path","","text")]),
"compare":("Compare cloud folders","Compare paths, sizes and common hashes without changing files.",[("remote","Source remote:path","","text"),("other","Target remote:path","","text")]),
"backup-plan":("Backup dry-run","Preview rclone copy changes; never deletes or writes cloud files.",[("remote","Source remote:path","","text"),("other","Target remote:path","","text")]),
}

def remotes():return [x.strip().rstrip(":") for x in command(["rclone","listremotes"]).splitlines() if x.strip()]
def remote(value):
    name,sep,path=value.partition(":")
    if not sep or name.startswith("-") or name not in remotes() or any(ord(c)<32 for c in value):raise ValueError("Select a configured rclone remote using name:path")
    return value

def listing(value):
    data=json.loads(command(["rclone","lsjson","--recursive","--files-only","--hash","--max-depth","12","--",remote(value)],120))
    if len(data)>5000:raise ValueError("Select a narrower folder (5,000 entry report limit)")
    return [{"path":r["Path"],"size":r["Size"],"hashes":r.get("Hashes") or {}} for r in data]
def compare(a,b):
    a={r["path"]:r for r in a};b={r["path"]:r for r in b};rows=[]
    for k in sorted(a.keys()|b.keys()):
        if k not in a:status="target_only"
        elif k not in b:status="source_only"
        elif a[k]["size"]!=b[k]["size"]:status="size_differs"
        else:
            x,y=a[k]["hashes"],b[k]["hashes"];common={h for h in x.keys()&y.keys() if x[h] and y[h]}
            status="hash_differs" if any(x[h]!=y[h] for h in common) else "hash_match" if common else "same_size_unverified"
        rows.append({"path":k,"status":status})
    return rows

def run(tool,o):
    if tool=="remotes":return {"remotes":remotes()}
    if tool=="size":return json.loads(command(["rclone","size","--json","--",remote(o["remote"])],120))
    if tool=="backup-plan":
        a,b=remote(o["remote"]),remote(o["other"])
        if a==b:raise ValueError("Choose different folders")
        # stderr contains rclone dry-run notices; no changes permitted.
        p=subprocess.run(["rclone","copy","--dry-run","--verbose","--",a,b],capture_output=True,timeout=120,shell=False)
        if p.returncode:raise ValueError("rclone dry-run failed")
        return {"dry_run":True,"log":(p.stdout+p.stderr).decode("utf-8","replace")[-20000:]}
    a=listing(o["remote"])
    if tool=="browse":return {"files":a}
    if tool=="compare":return {"comparison":compare(a,listing(o["other"]))}
    sizes={}
    for r in a:sizes.setdefault(r["size"],[]).append(r)
    groups=[v for v in sizes.values() if len(v)>1]
    return {"same_size_candidates":groups,"note":"Equal size alone is not proof; compare a shared nonempty hash. No files deleted."}
