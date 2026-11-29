class EventBus:
    def __init__(self):
        self._subscribers = {}

    def subscribe(self, event_name, callback):
        self._subscribers.setdefault(event_name, []).append(callback)
        return callback

    def unsubscribe(self, event_name, callback):
        listeners = self._subscribers.get(event_name, [])
        if callback in listeners:
            listeners.remove(callback)

    def publish(self, event_name, **payload):
        for callback in list(self._subscribers.get(event_name, [])):
            callback(**payload)
