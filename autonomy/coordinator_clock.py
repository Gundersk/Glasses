"""Conservative cumulative coordinator time, including legacy checkpoints."""
import math


def used(st):
    value = st.get('request_coordinator_seconds')
    if value is None:
        end, start = st.get('updated'), st.get('night_started_ts')
        if start is None and st.get('phase') in ('IDLE', 'PLAN') and not st.get('tasks'):
            return 0.0
        if end is None and start is None:
            return 0.0
        if any(type(v) not in (int, float) or not math.isfinite(v) for v in (end, start)):
            raise ValueError('invalid legacy coordinator clock')
        value = end - start  # Conservative: old quota waits may be counted.
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError('invalid cumulative coordinator clock')
    return float(value)
