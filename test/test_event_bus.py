from events import EventBus


def test_event_bus_delivers_payload_to_subscribers():
    bus = EventBus()
    received = []

    def on_song_requested(song_id):
        received.append(song_id)

    bus.subscribe("song-request-add-to-playlist", on_song_requested)
    bus.publish("song-request-add-to-playlist", song_id=42)

    assert received == [42]
