"""Join the team's own recordings into a consistent MP4 using FFmpeg.

Clips are supplied in presentation order. Speech, slides and pauses are kept;
the program never invents a voice, speeds up a speaker or cuts to meet a limit.
Requires ffmpeg and ffprobe on PATH. Uses only Python's standard library.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def probe(path):
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                             "format=duration:stream=codec_type", "-of", "json", str(path)],
                            check=True, capture_output=True, text=True)
    data = json.loads(result.stdout)
    types = {stream.get("codec_type") for stream in data.get("streams", [])}
    if "video" not in types or "audio" not in types:
        raise ValueError(f"{Path(path).name} needs both video and recorded speech/audio.")
    duration = float(data["format"]["duration"])
    if not 0 < duration < 7200:
        raise ValueError("A clip has a missing or unreasonable duration.")
    return duration


def assembly_command(clips, target):
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y"]
    filters, inputs = [], []
    for i, source in enumerate(clips):
        command.extend(["-i", str(source)])
        filters.append(f"[{i}:v:0]scale=1920:1080:force_original_aspect_ratio=decrease,"
                       f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=25,setpts=PTS-STARTPTS[v{i}]")
        filters.append(f"[{i}:a:0]aresample=48000:async=1:first_pts=0,asetpts=PTS-STARTPTS,"
                       f"loudnorm=I=-16:TP=-1.5:LRA=11,aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
        inputs.extend([f"[v{i}]", f"[a{i}]"])
    filters.append("".join(inputs) + "concat=n=3:v=1:a=1[vout][aout]")
    command.extend(["-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "[aout]",
                    "-r", "25", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                    "-movflags", "+faststart", str(target)])
    return command


def assemble(clips, output, min_seconds=840, max_seconds=900, overwrite=False):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("Install FFmpeg (including ffprobe) before assembling the video.")
    clips = [Path(p).resolve() for p in clips]
    output = Path(output).resolve()
    if len(clips) != 3 or len(set(clips)) != 3:
        raise ValueError("Supply three different recordings in the order they should appear.")
    if any(not p.is_file() for p in clips):
        raise ValueError("One of the three recording files does not exist.")
    if output in clips:
        raise ValueError("Output cannot overwrite an input recording.")
    if output.suffix.lower() != ".mp4":
        raise ValueError("Use an .mp4 output filename.")
    if output.exists() and not overwrite:
        raise FileExistsError("Output already exists; choose another name or explicitly use --overwrite.")
    durations = [probe(path) for path in clips]
    total = sum(durations)
    if not min_seconds <= total <= max_seconds:
        raise ValueError(f"Recordings total {total/60:.2f} minutes; expected {min_seconds/60:.1f}–{max_seconds/60:.1f}. Edit/re-record deliberately; clips were not cut or sped up.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sci_alpi_video_", dir=output.parent) as temp:
        folder = Path(temp)
        for i, source in enumerate(clips, 1):
            print(f"Recording {i}/3: {source.name} ({durations[i-1]/60:.2f} min)", flush=True)
        # One encode keeps a consistent frame clock across joins and avoids
        # repeated lossy compression. Filenames are argv, never shell code.
        target = folder/"assembled.mp4"
        print("Joining and encoding the three recordings; originals are preserved.", flush=True)
        subprocess.run(assembly_command(clips, target), check=True)
        final_duration = probe(target)
        if abs(final_duration-total) > max(2, total*.005):
            raise ValueError("Assembled duration differs unexpectedly; original recordings were preserved.")
        if output.exists() and not overwrite:
            raise FileExistsError("Output appeared during assembly; choose another name.")
        target.replace(output)
    report = {"output": output.name, "minutes": final_duration/60,
              "clips_in_order": [{"filename": p.name, "seconds": d} for p, d in zip(clips, durations)],
              "format": "1920x1080, 25fps, H.264/AAC, stereo 48kHz",
              "manual_review_required": "Play the complete MP4: verify voices, slide readability, transitions and course timing limit."}
    output.with_suffix(".verification.json").write_text(json.dumps(report, indent=2)+"\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", nargs=3, type=Path, help="Three students' recordings in presentation order.")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--min-seconds", type=float, default=840)
    parser.add_argument("--max-seconds", type=float, default=900, help="15-minute team target; use the course's actual limit.")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.min_seconds < 0 or args.max_seconds < args.min_seconds:
        parser.error("Invalid duration range.")
    try:
        print(json.dumps(assemble(args.clips, args.output, args.min_seconds, args.max_seconds, args.overwrite), indent=2))
    except (ValueError, RuntimeError, FileExistsError, subprocess.CalledProcessError) as error:
        parser.exit(2, str(error)+"\n")


if __name__ == "__main__":
    main()
