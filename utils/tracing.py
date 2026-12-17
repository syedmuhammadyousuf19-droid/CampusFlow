import linecache
import sys
from pathlib import Path


def trace(action):
    rows = []
    base = str(Path.cwd())

    def record(frame, event, arg):
        if len(rows) >= 350 or not frame.f_code.co_filename.startswith(
            (
                base + "/algorithms/",
                base + "/data_structures/",
                base + "/modules/state.py",
            )
        ):
            return None
        if event in ("call", "line", "return"):
            f = frame
            stack = []
            while (
                f
                and f.f_code.co_filename.startswith(base)
                and f.f_code.co_name != "execute"
            ):
                stack.append(f.f_code.co_name)
                f = f.f_back
            loc = {
                k: str(v)[:90]
                for k, v in frame.f_locals.items()
                if type(v) in (int, float, str, list, bool, tuple)
            }
            rows.append(
                dict(
                    event=event,
                    stack=" → ".join(stack[::-1]),
                    line=frame.f_lineno,
                    source=linecache.getline(
                        frame.f_code.co_filename, frame.f_lineno
                    ).strip(),
                    variables=str(loc)[:350],
                )
            )
        return record

    previous = sys.gettrace()
    try:
        sys.settrace(record)
        action()
    finally:
        sys.settrace(previous)
    return rows
