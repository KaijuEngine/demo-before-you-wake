"""Run one cold native game in seven Lua calls so each fits Kaiju's time limit."""
from contextlib import suppress
from pathlib import Path
import argparse, json, os, re, secrets, subprocess as sp, threading

ROOT = Path(__file__).resolve().parents[1]
ROUTE = ROOT / "Playtest" / "default.lua"

def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kaiju", type=Path, help="Path to the matching Kaiju editor")
    parser.add_argument("output", type=Path, help="Fresh output directory")
    parser.add_argument("--stop", choices=("bath","weigh","night","theatre","harbour","recovery","answer"), default="answer")
    args = parser.parse_args()
    editor = str(args.kaiju.resolve(strict=True))
    out = args.output.resolve()
    out.mkdir(parents=True)
    sp.run([editor,"build","--project",str(ROOT),"--ai-driver"], check=True, cwd=ROOT)
    executable = ROOT / "build" / ("game-instrumented.exe" if os.name=="nt" else "game-instrumented")
    env = dict(os.environ, AI_DRIVER_PAUSED="1", AI_DRIVER_SCRIPTED_INPUT="1", AI_DRIVER_FIXED_HZ="20",
               AI_DRIVER_PORT="0", KAIJU_MCP_TOKEN=secrets.token_urlsafe(32))
    with (out/"native.log").open("wb") as log:
        proc = sp.Popen([str(executable)], cwd=ROOT, env=env, stdout=sp.PIPE, stderr=log)
        ready = threading.Event()
        port = None
        def drain():
            nonlocal port
            for line in proc.stdout:
                match = re.fullmatch(rb"KAIJU_GAME_MCP_READY=127\.0\.0\.1:(\d+)", line.strip())
                if match:
                    port = match[1].decode()
                    ready.set()
                else:
                    log.write(line)
                    log.flush()
            ready.set()
        reader = threading.Thread(target=drain,daemon=True)
        reader.start()
        def call(*argv):
            reply = sp.run([editor,*argv,"--attach","--port",port], cwd=ROOT, env=env,
                           stdout=sp.PIPE, check=True, timeout=45)
            return json.loads(reply.stdout)
        try:
            if not ready.wait(timeout=45) or not port:
                raise RuntimeError("Game did not start, see native.log")
            session = call("inspect","session")
            if session.get("mode")!="game" or "game.checkpoint" not in session.get("capabilities",[]):
                raise RuntimeError("Unexpected session "+str(session))
            for section in ("bath","weigh","night","theatre","harbour","recovery","answer"):
                print("Playing",section,flush=True)
                report = call("test",str(ROUTE),"--params",json.dumps({"section":section}),
                              "--checkpoints",str(out/section),"--update-checkpoints")
                (out/(section+".json")).write_text(json.dumps(report,indent=2),encoding="utf-8")
                if section==args.stop:
                    break
        finally:
            if port and proc.poll() is None:
                with suppress(Exception):
                    call("eval","kaiju.game.quit()")
            try:
                proc.wait(timeout=3)
            except sp.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=5)
            reader.join(timeout=1)
    with (out/"native.log").open(encoding="utf-8",errors="replace") as logs:
        for line in logs:
            if '"level":"ERROR"' in line or "panic:" in line:
                raise RuntimeError("Engine error in native.log "+line[:240])
    print("Finished",out)

if __name__=="__main__":
    run()

