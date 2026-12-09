"""Retime an SRT from measured dialogue anchors. Requires Python 3, no packages."""

import argparse
import codecs
import math
import re
from pathlib import Path


STAMP = r"(\d{2,}):([0-5]\d):([0-5]\d)[,.](\d{3})"
TIMING = re.compile(rf"[ \t]*{STAMP}[ \t]*-->[ \t]*{STAMP}([ \t].*)?")


def seconds(value):
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise argparse.ArgumentTypeError("expected finite, nonnegative seconds")
    return result


def timestamp_ms(fields):
    hours, minutes, seconds_, millis = map(int, fields)
    return ((hours * 60 + minutes) * 60 + seconds_) * 1000 + millis


def format_ms(value):
    seconds_, millis = divmod(value, 1000)
    minutes, seconds_ = divmod(seconds_, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds_:02d},{millis:03d}"


def retime(source, anchors, duration):
    if len(anchors) not in (1, 2):
        raise ValueError("use one anchor for an offset or two ordered anchors for uniform drift")
    if duration is not None and (duration <= 0 or any(video > duration for _, video in anchors)):
        raise ValueError("video duration must be positive and include the video anchors")
    first_sub, first_video = anchors[0]
    scale = 1.0
    if len(anchors) == 2:
        last_sub, last_video = anchors[1]
        if last_sub <= first_sub or last_video <= first_video:
            raise ValueError("the second subtitle and video times must both follow the first pair")
        scale = (last_video - first_video) / (last_sub - first_sub)

    def transform(value):
        return round(first_video * 1000 + (value - first_sub * 1000) * scale)

    data = source.read_bytes()
    encoding = "utf-16" if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)) else "utf-8-sig"
    contents = data.decode(encoding).replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n(?:[ \t]*\n)+", contents.strip("\n"))
    duration_ms = round(duration * 1000) if duration is not None else None
    result = []
    for position, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or not lines[0].strip().isdecimal() or not any(s.strip() for s in lines[2:]):
            raise ValueError(f"cue {position} needs a number, timing line and subtitle text")
        timing = TIMING.fullmatch(lines[1])
        if timing is None:
            raise ValueError(f"cue {position} has an invalid SRT timing line")
        fields = timing.groups()
        start, end = timestamp_ms(fields[:4]), timestamp_ms(fields[4:8])
        if end <= start:
            raise ValueError(f"cue {position} ends before or at its start")
        start = max(0, transform(start))
        end = transform(end)
        if duration_ms is not None:
            end = min(end, duration_ms)
        if end <= start:
            continue
        new_timing = f"{format_ms(start)} --> {format_ms(end)}{fields[8] or ''}"
        result.append("\n".join([str(len(result) + 1), new_timing, *lines[2:]]))
    if not result:
        raise ValueError("no subtitle cues remain within the requested video time range")
    return "\n\n".join(result) + "\n", len(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="original UTF-8 or BOM-marked UTF-16 SRT")
    parser.add_argument("output", type=Path, help="new UTF-8 SRT path (must not exist)")
    parser.add_argument("--anchor", type=seconds, action="append", nargs=2, required=True,
                        metavar=("SUB_SECONDS", "VIDEO_SECONDS"), help="matched start of the same spoken line")
    parser.add_argument("--duration", type=seconds, help="clip cues to this video duration, in seconds")
    args = parser.parse_args()
    try:
        contents, count = retime(args.input, args.anchor, args.duration)
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            try:
                stream.write(contents)
                stream.flush()
            except BaseException:
                stream.close()
                args.output.unlink()
                raise
    except (OSError, ValueError, OverflowError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"Wrote {count} retimed cues to {args.output}")


if __name__ == "__main__":
    main()
