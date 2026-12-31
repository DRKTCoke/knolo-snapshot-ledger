"""Build, export, mount and check independent retrieval receipts locally."""
import json, os, shutil, subprocess, tempfile
from pathlib import Path
from hashlib import sha256

ROOT = Path(__file__).resolve().parent
NODE = shutil.which("node")
DEPS = ROOT / "node_modules" / "@knolo"
BOX = DEPS / "box/bin/knolo-box.mjs"
CLI = DEPS / "cli/bin/knolo.mjs"
MCP = DEPS / "mcp/bin/knolo-mcp.mjs"
CASES = [
    ("snapshot-fence", "snapshot fence mixed generation"),
    ("cursor-cycle", "cursor cycle continuation opaque"),
    ("duplicate-conflict", "duplicate conflict opaque identifier"),
    ("partial-completion", "partial completion terminal timeout"),
]
def jread(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main(out):
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="pagination-proof-") as raw:
        home = Path(raw)
        env = {k: v for k, v in os.environ.items() if k in
               ("PATH", "SYSTEMROOT", "SystemRoot", "WINDIR", "TEMP", "TMP", "LANG", "LC_ALL")}
        env.update(HOME=str(home), USERPROFILE=str(home), XDG_CONFIG_HOME=str(home/"config"),
                   XDG_CACHE_HOME=str(home/"cache"))
        def run(bin, *args, success=True):
            result=subprocess.run([NODE,str(bin),*map(str,args)],env=env,cwd=home,
                                  text=True,capture_output=True,timeout=60)
            if (result.returncode==0)!=success:
                raise RuntimeError(f"{bin.name} {args[0]} exit {result.returncode}: {result.stdout}\n{result.stderr}")
            return result.stdout
        config=home/"box.config.json"
        managed=home/"managed"
        managed.mkdir()
        run(BOX,"init","--config",config,"--skills",ROOT/"skills","--managed-skills",managed,"--agent","publisher")
        run(BOX,"build","--config",config)
        print(run(BOX,"export","--config",config,"--out",out,"--license","Apache-2.0"))
        pack=out/"skills.v5"
        policy=out/"policy.json"
        pins=jread(home/".knolo/box/pins.json")
        shutil.copyfile(home/".knolo/box/policy.json",policy)
        pin=pins["scopes"]["skills"]["sha256"]
        assert sha256(pack.read_bytes()).hexdigest()==pin
        run(CLI,"verify",pack)
        recv=home/"receiver.json"
        audit_dir=home/"audit"
        audit_dir.mkdir()
        print(run(CLI,"mount","add","sha256:"+pin,"--path",pack,"--policy",policy,"--config",recv,
                  "--id","skills","--agent","receiver","--audit-dir",audit_dir))
        records=[]
        process=subprocess.Popen([NODE,str(MCP),"--config",str(recv)],env=env,cwd=home,
                                 stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1)
        counter=0
        def send(obj):
            process.stdin.write(json.dumps(obj)+"\n")
            process.stdin.flush()
        def req(method, params):
            nonlocal counter
            counter+=1
            send({"jsonrpc":"2.0","id":counter,"method":method,"params":params})
            while line:=process.stdout.readline():
                msg=json.loads(line)
                if msg.get("id")==counter:
                    if "error" in msg: raise RuntimeError(msg)
                    r=msg["result"]
                    if r.get("isError"): raise RuntimeError(r)
                    return r.get("structuredContent",r)
            raise RuntimeError("MCP closed")
        try:
            req("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"pagination-proof","version":"1"}})
            send({"jsonrpc":"2.0","method":"notifications/initialized"})
            for slug, query in CASES:
                search=req("tools/call",{"name":"knolo_search","arguments":{"query":query,"imageIds":["skills"],"limit":1}})
                hit=search["hits"][0]
                print(slug,hit.get("source"),hit.get("path"),hit.get("excerpt"))
                get=req("tools/call",{"name":"knolo_get","arguments":{"imageId":hit["imageId"],"objectId":hit["objectId"],"stateRoot":hit["stateRoot"]}})
                expected=(ROOT/"skills"/slug/"SKILL.md").read_text(encoding="utf-8")
                heading=next(l for l in expected.splitlines() if l.startswith("# "))
                assert heading in get["content"], (slug,get)
                receipt=search["receipts"][0]["receiptId"]
                bundle=out/(slug+".receipt.json")
                run(CLI,"receipt","export",receipt,"--config",recv,"--out",bundle,"--redact")
                verified=json.loads(run(CLI,"receipt","verify",bundle,"--pack",pack))
                cited=json.loads(run(CLI,"receipt","cite",bundle,"--pack",pack))
                assert verified["ok"] and verified["decision"]=="allow" and verified["integrity"]=="record-and-replay"
                assert cited["version"]=="knolo-verified-answer-v1"
                records.append({"note":slug,"search":query,"verify":verified,"cite":cited})
        finally:
            process.terminate()
            process.communicate(timeout=10)
        # Tamper fails before replay.
        bad=home/"tampered.v5"
        data=bytearray(pack.read_bytes())
        data[-1]^=1
        bad.write_bytes(data)
        run(CLI,"receipt","verify",out/(CASES[0][0]+".receipt.json"),"--pack",bad,success=False)
        run(CLI,"receipt","cite",out/(CASES[0][0]+".receipt.json"),"--pack",bad,success=False)
        (out/"verification.json").write_text(json.dumps({"pack_sha256":pin,
          "state_root":pins["scopes"]["skills"]["stateRoot"],"checks":records,"tamper_rejected":True},indent=2)+"\n",encoding="utf-8")
        print("Four MCP searches, receipts verified/cited; altered image rejected.")
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    main(parser.parse_args().out.resolve())
