import json
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.support import LocalGallery, gallery_input, open_gallery, panel_operation


def observe(entries):
    return [
        [entry["group_id"], entry["tick"], entry["clip"]["audio_id"],
         [[source["board_id"], source["tick"], source["request_id"]] for source in entry["sources"]]]
        for entry in entries if entry["status"] == "started"
    ]


def ordinary_session(gallery):
    client = gallery.client
    session = open_gallery(client, gallery_input())["session_id"]
    for tick in (1, 2):
        client.post("tick", session_id=session, tick=tick)

    def panel(action, board, tick, request):
        return panel_operation(client, action, session, board, tick, request)

    right = panel("touch", "R", 2, "ordinary-r2")
    staff = gallery.lose_reply("touch", session_id=session, board_id="R", tick=2, request_id="staff-r2")
    later = panel("touch", "L", 2, "main-l2")
    earlier = panel("touch", "L", 1, "main-l1")
    right_empty = panel("seal", "R", 1, "seal-r1")
    right_end = panel("seal", "R", 2, "seal-r2")
    ore = panel("touch", "M", 1, "ore-m1")
    ore_empty = panel("seal", "M", 2, "seal-m2")
    for receipt in (right, staff, later, right_empty, right_end, ore, ore_empty):
        client.deliver(receipt)

    assert client.get("inspect", session_id=session, group_id="atlas", tick=1)["status"] == "pending"
    assert client.get("receipt", session_id=session, request_id="staff-r2") == staff
    client.deliver(earlier)
    starts = observe(client.get("plays", session_id=session)["starts"])
    assert starts == [
        ["atlas", 2, "relief", [["L", 2, "main-l2"], ["R", 2, "ordinary-r2"]]],
        ["minerals", 1, "ore", [["M", 1, "ore-m1"]]],
        ["atlas", 1, "ridge", [["L", 1, "main-l1"]]],
    ], starts
    client.post("close", session_id=session)
    report = client.post("report", session_id=session)
    assert report["status"] == "published", report
    assert observe(report["entries"]) == sorted(starts, key=lambda row: (row[1], row[0]))
    gallery.restart()
    assert gallery.client.post("report", report_id=report["report_id"]) == report
    assert gallery.client.get("receipt", session_id=session, request_id="staff-r2") == staff
    return {"starts": starts, "report": report}


def main():
    with TemporaryDirectory() as directory, LocalGallery(Path(directory) / "gallery.sqlite3") as gallery:
        print(json.dumps(ordinary_session(gallery), ensure_ascii=False))


if __name__ == "__main__":
    main()
