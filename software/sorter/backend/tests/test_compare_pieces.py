"""An exported colour sort, through the same routes used by Records."""
import csv
import io
import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import piece_records
import sorting_runs
from scripts import compare_pieces
from server.routers import pieces, sorting_runs as runs

NOW = 1_760_000_000
HEADER = "BLItemNo,BLColorId,Qty\n"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCAL_STATE_DB_PATH", str(tmp_path / "state.sqlite"))
    monkeypatch.setattr(piece_records, "_estValue", lambda *_: None)
    app = FastAPI()
    app.include_router(pieces.router)
    app.include_router(runs.router)
    with TestClient(app) as api:
        yield api


def record(n, part="3001", colour="5", process="one", **changes):
    piece = {
        "uuid": f"p{n}", "created_at": NOW + n, "part_id": part,
        "color_id": colour, "color_name": {"5": "Red", "7": "Blue"}.get(colour),
        "classification_status": "classified", "destination_bin": [0, 0, 0],
    }
    piece_records.recordPiece({**piece, **changes}, run_id=process)


def export(client, **params):
    response = client.get("/api/pieces/export.csv", params=params)
    assert response.status_code == 200
    return response.text


@pytest.fixture
def check(tmp_path, capsys):
    def run(observations, target, total, *flags, error=None):
        source = tmp_path / "observations"
        need = tmp_path / "inventory.csv"
        source.write_bytes(observations.encode())
        need.write_bytes(target.encode())
        args = [str(source), str(need), "--total", str(total), *flags]
        if error:
            with pytest.raises(SystemExit) as exc:
                compare_pieces.main(args)
            output = capsys.readouterr()
            assert exc.value.code == 2 and error in output.err and not output.out
            return
        compare_pieces.main(args)
        return capsys.readouterr().out

    return run


def test_pieces_by_run_and_both_kinds_of_extra(client, check):
    run = sorting_runs.startRun("By colour", started_at=NOW)
    for i in range(1, 5):
        record(i)
    record(5, "3001pb028")
    record(6, "3001pb028")
    record(7, "3020", "7", classification_status="unknown")
    record(8, colour="any_color")
    record(9, dead=True)
    sorting_runs.startRun("Other box", started_at=NOW + 10)
    record(11, "3020", "7")
    source = export(client, sorting_run_id=run["id"], dead="false")
    target = (
        "\ufeffBLItemNo,BLColorId,Qty,PartName,ColorName\n"
        "3001,5,1,Brick,Red\n3001,5,2,Brick,Red\n3020,7,1,Plate,Blue\n"
    )
    out = check(source, target, sorting_runs.getRun(run["id"])["pieces"])
    assert "Needed 4  Counted 6  Matched 3  Unresolved 2" in out
    assert "Missing 1  Extra 3  (over 1, unlisted 2)" in out
    assert "part 3001  need 3  counted 4  OVER 1" in out
    assert "part 3001pb028  need 0  counted 2  UNLISTED 2" in out
    assert "part 3020  need 1  counted 0  MISSING 1" in out
    assert "Provisional" in out
    check(export(client), target, 8, error="10 rows")


def test_one_review_changes_lot_but_never_rewrites_csv(client, check):
    lot = sorting_runs.createLot("Colour")["id"]
    sorting_runs.startRun("First", started_at=NOW, lot_id=lot)
    record(1)
    sorting_runs.startRun("Again", started_at=NOW + 2, lot_id=lot, adds_to_lot=False)
    record(3, "3020", "7")
    source = export(client, lot_id=lot, dead="false")
    target = HEADER + "3001,7,1\n"
    assert "Missing 1  Extra 1" in check(source, target, 1)
    result = client.post("/api/pieces/p1/correction", json={"color_corrected_id": "7", "submit": False})
    assert result.status_code == 200
    assert source == export(client, lot_id=lot, dead="false")
    url = f"/api/lots/{lot}/parts"
    data = client.get(url).json()
    assert "Missing 0  Extra 0" in check(json.dumps(data), target, 1, "--lot-parts")
    data["parts"][0]["in_lot"] += 1
    check(json.dumps(data), target, 1, "--lot-parts", error="disagrees")
    piece_records.setPieceCorrection("p1", set_part=True, part_correct=False)
    assert "Unresolved 1" in check(client.get(url).text, target, 1, "--lot-parts")


def test_restarts_duplicates_and_partial_exports(client, check):
    record(1)
    record(2, process="two")
    source = export(client)
    target = HEADER + "3001,5,2\n"
    check(source, target, 2, error="Multiple backend")
    assert "Matched 2" in check(source, target, 2, "--across-restarts")
    check(source.replace("p1,", "p2,"), target, 2, error="duplicate piece")
    check(source.replace("p1,", ","), target, 2, error="Missing or duplicate")
    check(source.splitlines()[0], target, 1, error="0 rows")
    check(source, target, 0, error="nonempty")


def test_ignore_non_counts_and_do_not_echo_unsafe_fields(client, check):
    record(1, dead=True)
    record(2, None)
    record(3, colour="0")
    record(4, colour="9999")
    record(5, "=cmd")
    record(6, "3001", part_name='=cmd,"x"\n', destination_bin=None)
    out = check(export(client), HEADER + "3001,5,1\n", 6)
    assert "Counted 1  Matched 1  Unresolved 5" in out
    assert "timed out" in out and "without a full bin address" in out and "cmd" not in out


def test_same_numbers_can_mean_different_colours(client, check):
    record(1, colour="4", color_name="Orange")
    source = export(client)
    header = "BLItemNo,BLColorID,LDrawColorID,Qty,ColorName\n"
    check(source, header + "3001,4,4,1,Red\n", 1, error="conflicting")
    check(source, header + "3001,5,4,1,Orange\n", 1, error="several IDs")
    assert "Matched 1" in check(source, header + "3001,4,25,1,Orange\n", 1)


@pytest.mark.parametrize("qty", ["", "0", "-1", "1.5", "1e3", "inf", "NaN", "2,3", "=1+1", "9" * 1000])
def test_bad_quantity_cannot_shrink_the_target(check, qty):
    check("", HEADER + f"3001,5,1\n3020,7,{qty}\n", 1, error="row 3")


@pytest.mark.parametrize("target", [
    "", HEADER, HEADER + "3001,-1,2", HEADER + "3001,9999,1", HEADER + "=cmd,5,1",
    "part_num,color_id,quantity\n3001,4,1", "BLItemNo,BLColorId,Qty,is_spare\n3001,5,1,True",
    "BLItemNo,BLColorId,Qty,Qty\n3001,5,1,2",
])
def test_invalid_or_ambiguous_inventory(check, target):
    check("", target, 1, error="error")


def test_wrong_source_or_damaged_export(client, check):
    record(1)
    target = HEADER + "3001,5,1\n"
    check("bl_part_id,bl_color_id,piece_uuid\n3001,5,p1\n", target, 1, error="Pieces headers")
    rows = list(csv.reader(io.StringIO(export(client))))
    rows[1].pop()
    check("\n".join(",".join(r) for r in rows), target, 1, error="columns")
    check('{"runs":[],"runs":[],"parts":[]}', target, 1, "--lot-parts", error="Repeated")


def test_lot_excludes_sent_back_and_repeat_sightings(client, check):
    lot = sorting_runs.createLot("One set")["id"]
    sorting_runs.startRun("First", started_at=NOW, lot_id=lot)
    record(1)
    record(2, colour="any_color", destination_bin=[1, 0, 0])
    assert sorting_runs.sendBack(lot, [(0, 0, 0)])["sent_back"] == 1
    record(3)
    sorting_runs.startRun("Pass", started_at=NOW + 4, lot_id=lot, adds_to_lot=False)
    record(5)
    target = HEADER + "3001,5,1\n"
    total = sorting_runs.getLot(lot)["pieces"]
    assert total == 2
    for out in (
        check(export(client, lot_id=lot, dead="false"), target, total),
        check(client.get(f"/api/lots/{lot}/parts").text, target, total, "--lot-parts"),
    ):
        assert "Matched 1  Unresolved 1" in out and "Extra 0" in out


def test_printed_number_is_opaque_and_a_rebrickable_alias_never_fills_it(client, check):
    # The printed ID pair discussed on #1281. The colour is a test input.
    record(1, "26603pb380")
    source = export(client)
    for other in ("26603", "26603pr0129"):
        out = check(source, HEADER + f"{other},5,1\n", 1)
        assert "Missing 1  Extra 1" in out
    assert "Matched 1" in check(source, HEADER + "26603pb380,5,1\n", 1)
