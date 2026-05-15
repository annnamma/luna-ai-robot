"""
event_bus.py

Simple publish/subscribe event system.
All modules communicate ONLY through this.
"""

from collections import defaultdict

class EventBus:
    def __init__(self):
        self.subscribers = defaultdict(list)

    def subscribe(self, event_type, callback):
        self.subscribers[event_type].append(callback)

    def publish(self, event_type, data=None):
        for callback in self.subscribers[event_type]:
            try:
                callback(data)
            except Exception as e:
                print(f"[EventBus Error] {e}")

# Global instance
event_bus = EventBus()