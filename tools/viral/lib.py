import subprocess, os, json
F = "/mnt/skills/examples/canvas-design/canvas-fonts/"
SFX = "/tmp/sfx/out/"
W, H = 1080, 1920
class Cut:
    def __init__(self, work):
        self.work = work; os.makedirs(work, exist_ok=True)
        self.parts = []; self.t = 0.0; self.sfx = []; self.n = 0
    def txt(self, value, size, color, x, y, font="BigShoulders-Bold.ttf", enable="", border=7, bc="black", box=""):
        self.n += 1
        p = os.path.join(self.work, f"t{self.n}.txt"); open(p, "w").write(value)
        f = font if font.startswith("/") else F + font
        s = f"drawtext=fontfile={f}:textfile={p}:fontsize={size}:fontcolor={color}:x={x}:y={y}:borderw={border}:bordercolor={bc}"
        if box: s += ":" + box
        if enable: s += f":enable='{enable}'"
        return s
    def seg(self, src, start, dur, speed=1.0, crop=None, post=(), pre="", extra_inputs=(), graph=None):
        """crop=(w,h,x,y) region of the source, scaled to fill 1080x1920. post: filters on the output."""
        out = os.path.join(self.work, f"p{len(self.parts)}.mp4")
        cut = f"trim=start={start:.3f}:duration={dur*speed:.3f},setpts=(PTS-STARTPTS)/{speed}"
        if graph is None:
            c = f"crop={crop[0]}:{crop[1]}:{crop[2]}:{crop[3]}," if crop else ""
            graph = f"[0:v]{cut},{c}scale={W}:{H}:flags=lanczos,setsar=1" + (","+pre if pre else "") + "[base]"
        else:
            graph = graph.replace("{cut}", cut)
        chain = ",".join(list(post)) or "null"
        fg = graph + f";[base]{chain},fps=30,format=yuv420p[v]"
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
        for e in extra_inputs: cmd += ["-i", e]
        cmd += ["-filter_complex", fg, "-map", "[v]", "-an", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-r", "30", out]
        subprocess.run(cmd, check=True)
        self.parts.append(out); t0 = self.t; self.t += dur; return t0
    def fx(self, name, at, vol=1.0):
        self.sfx.append((name, at, vol))
    def render(self, out, music=None, music_start=0.0, music_vol=0.8, game_audio=None):
        lst = os.path.join(self.work, "l.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in self.parts))
        total = self.t
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst]
        mix = []; k = 1
        if music:
            cmd += ["-ss", str(music_start), "-i", music]
            mix.append(f"[{k}:a]atrim=duration={total:.2f},volume={music_vol},afade=t=in:d=0.15,afade=t=out:st={total-1.0:.2f}:d=1.0[a{k}]"); k += 1
        if game_audio:  # list of (src, src_start, dur, speed, at, vol)
            for src, ss, d, sp, at, vol in game_audio:
                cmd += ["-ss", f"{ss:.3f}", "-t", f"{d*sp:.3f}", "-i", src]
                ms = int(at*1000)
                tempo = f"atempo={sp}," if sp != 1.0 else ""
                mix.append(f"[{k}:a]{tempo}volume={vol},adelay={ms}|{ms}[a{k}]"); k += 1
        for name, at, vol in self.sfx:
            cmd += ["-i", SFX + name + ".wav"]
            ms = int(at*1000)
            mix.append(f"[{k}:a]volume={vol},adelay={ms}|{ms}[a{k}]"); k += 1
        labels = "".join(f"[a{i}]" for i in range(1, k))
        fg = ";".join(mix) + f";{labels}amix=inputs={k-1}:duration=longest:normalize=0,atrim=duration={total:.2f},loudnorm=I=-14:TP=-1.5[a]"
        cmd += ["-filter_complex", fg, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", f"{total:.2f}", "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
        return total
