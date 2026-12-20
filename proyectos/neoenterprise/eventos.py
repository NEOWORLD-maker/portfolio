"""Produce eventos en segundo plano y conserva el estado aunque se cierre la pestaña."""


def producir(source, events, guardar):
    terminal = None
    try:
        for event in source():
            if event["type"] in ("done", "terminated", "error"):
                terminal = event
            else:
                events.put(event)
    except Exception as exc:
        terminal = exc
    finally:
        try:
            guardar()
        except Exception as exc:
            terminal = exc
        if terminal is not None:
            events.put(terminal)
        events.put(None)
