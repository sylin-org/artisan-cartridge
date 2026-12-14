"""Run python movie.py RUN_DIRECTORY to render .work/Service.mp4."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"workbench"))
from viewer import _mesh


def movie(folder):
    scene = json.loads((folder/"scene.json").read_text(encoding="utf8"))
    for part in scene["parts"]:
        part.update(_mesh(folder/part["file"]))
    poses = scene["poses"]
    fps = scene["fps"]
    duration = (poses[-1]["frame"] - poses[0]["frame"] + 1)/fps
    times = {p["label"]:(p["frame"]-poses[0]["frame"])/fps for p in poses}
    sound = ROOT/"docs/design/sound/Fascia.wav"
    filters = []
    for channel,at,pose in [("a",.535,"Secure A"),("b",1.012,"Secure B")]:
        # Preserve the quiet 160 ms lead-in to each synthetic strike.
        delay = round((times[pose]-.16)*48000)
        filters.append(f"[1:a]atrim={at-.16:.3f}:{at+.22:.3f},asetpts=PTS-STARTPTS,"
                       f"adelay={delay}S:all=1[{channel}]")
    filters.append(f"[a][b]amix=inputs=2:normalize=0,apad=whole_len={round(48000*duration)},"
                   "asetpts=N/SR/TB[clicks]")
    output = ROOT/".work/Service.mp4"
    cmd = ["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgba",
           "-s","1280x800","-framerate",str(fps),"-i","pipe:0","-i",str(sound),
           "-filter_complex",";".join(filters),"-map","0:v","-map","[clicks]",
           "-vf","scale=1024:640:flags=lanczos,format=yuv420p",
           "-c:v","libx264","-crf","15","-preset","medium","-threads","6",
           "-maxrate","970k","-bufsize","880k","-c:a","aac","-b:a","128k",
           "-movflags","+faststart",str(output)]
    with subprocess.Popen(["node",str(HERE/"frames.cjs")],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as frames:
        frames.stdin.write(json.dumps(scene,separators=(",",":"),allow_nan=False).encode())
        frames.stdin.close()
        subprocess.run(cmd,stdin=frames.stdout,check=True)
        if frames.wait():
            raise RuntimeError("The service renderer stopped early")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(output),"-f","null","-"],check=True)
    probe = subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(output)])
    video,audio = json.loads(probe)["streams"]
    if (int(video["nb_frames"]) != round(duration*fps) or audio["codec_name"]!="aac"
            or any(abs(float(s["duration"])-duration)>.002 or abs(float(s["start_time"]))>.002
                   for s in (video,audio))):
        raise RuntimeError("Unexpected clip length or audio")
    print(f"PASS   {output.name}, {video['nb_frames']} frames, {duration:.3f}s, "
          f"{output.stat().st_size:,} bytes")


if __name__=="__main__":
    movie(Path(sys.argv[1]))
