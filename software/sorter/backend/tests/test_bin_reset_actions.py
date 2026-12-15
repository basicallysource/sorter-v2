import copy
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from irl.bin_layout import BinLayoutConfig, LayerConfig, mkLayoutFromConfig
from server.routers import bins


class BinResetActionTests(unittest.TestCase):
    def test_empty_bin_contents_keeps_category_assignments(self) -> None:
        categories = [[[["set-1"], []]]]
        runtime_stats = SimpleNamespace(clearBinContents=unittest.mock.Mock())
        gc_ref = SimpleNamespace(runtime_stats=runtime_stats)

        with (
            patch("server.routers.bins._current_bin_categories", return_value=copy.deepcopy(categories)),
            patch("server.routers.bins._apply_and_persist_bin_categories") as persist_mock,
            patch(
                "server.routers.bins.clear_current_session_bins",
                return_value={"ok": True, "cleared_bins": 1},
            ) as clear_mock,
            patch.object(bins.shared_state, "gc_ref", gc_ref),
            patch("server.routers.bins._book_bin_inventory", return_value=(None, False)),
        ):
            result = bins.clear_bin_contents(
                scope="bin",
                layer_index=0,
                section_index=0,
                bin_index=0,
            )

        persist_mock.assert_not_called()
        clear_mock.assert_called_once_with(
            scope="bin",
            layer_index=0,
            section_index=0,
            bin_index=0,
            bin_categories=categories,
        )
        runtime_stats.clearBinContents.assert_called_once_with(
            scope="bin",
            layer_index=0,
            section_index=0,
            bin_index=0,
        )
        self.assertEqual("Emptied bin 1 on layer 1 without changing its assignment.", result["message"])
        self.assertEqual(1, result["cleared_bins"])

    def test_reset_layer_clears_assignments_and_contents(self) -> None:
        categories = [[[["set-1"], ["set-2"]]], [[["set-3"]]]]
        runtime_stats = SimpleNamespace(clearBinContents=unittest.mock.Mock())
        gc_ref = SimpleNamespace(runtime_stats=runtime_stats)

        with (
            patch("server.routers.bins._current_bin_categories", return_value=copy.deepcopy(categories)),
            patch("server.routers.bins._apply_and_persist_bin_categories") as persist_mock,
            patch(
                "server.routers.bins.clear_current_session_bins",
                return_value={"ok": True, "cleared_bins": 2},
            ) as clear_mock,
            patch.object(bins.shared_state, "gc_ref", gc_ref),
            patch("server.routers.bins._book_bin_inventory", return_value=(None, False)),
        ):
            result = bins.clear_bin_category_assignments(scope="layer", layer_index=0)

        persist_mock.assert_called_once()
        persisted_categories = persist_mock.call_args.args[0]
        self.assertEqual([[[], []]], persisted_categories[0])
        self.assertEqual([[["set-3"]]], persisted_categories[1])
        runtime_stats.clearBinContents.assert_called_once_with(
            scope="layer",
            layer_index=0,
            section_index=None,
            bin_index=None,
        )
        clear_mock.assert_called_once_with(scope="layer", layer_index=0, bin_categories=categories)
        self.assertEqual(
            "Reset all bins on layer 1 and cleared their assignments.",
            result["message"],
        )
        self.assertEqual(2, result["cleared_bins"])

    def test_empty_bin_contents_uses_layout_fallback_without_name_error(self) -> None:
        runtime_stats = SimpleNamespace(clearBinContents=unittest.mock.Mock())
        gc_ref = SimpleNamespace(runtime_stats=runtime_stats)
        layout = BinLayoutConfig(layers=[LayerConfig(sections=[["medium", "medium"]])])

        with (
            patch("server.routers.bins._runtime_distribution_layout", return_value=None),
            patch("server.routers.bins.get_bin_categories", return_value=None),
            patch("server.routers.bins.getBinLayout", return_value=layout),
            patch(
                "server.routers.bins.clear_current_session_bins",
                return_value={"ok": True, "cleared_bins": 0},
            ) as clear_mock,
            patch.object(bins.shared_state, "gc_ref", gc_ref),
            patch("server.routers.bins._book_bin_inventory", return_value=(None, False)),
        ):
            result = bins.clear_bin_contents(
                scope="bin",
                layer_index=0,
                section_index=0,
                bin_index=1,
            )

        clear_mock.assert_called_once_with(
            scope="bin",
            layer_index=0,
            section_index=0,
            bin_index=1,
            bin_categories=[[[[], []]]],
        )
        runtime_stats.clearBinContents.assert_called_once_with(
            scope="bin",
            layer_index=0,
            section_index=0,
            bin_index=1,
        )
        self.assertEqual(0, result["cleared_bins"])
        self.assertEqual(
            "Emptied bin 2 on layer 1 without changing its assignment.",
            result["message"],
        )

    def test_reset_all_uses_runtime_layout_categories_without_name_error(self) -> None:
        runtime_stats = SimpleNamespace(clearBinContents=unittest.mock.Mock())
        gc_ref = SimpleNamespace(runtime_stats=runtime_stats)
        layout = mkLayoutFromConfig(BinLayoutConfig(layers=[LayerConfig(sections=[["medium", "medium"]])]))
        layout.layers[0].sections[0].bins[0].category_ids[:] = ["rule-1"]
        layout.layers[0].sections[0].bins[1].category_ids[:] = ["rule-2"]

        with (
            patch("server.routers.bins._runtime_distribution_layout", return_value=layout),
            patch("server.routers.bins.set_bin_categories") as set_categories_mock,
            patch(
                "server.routers.bins.clear_current_session_bins",
                return_value={"ok": True, "cleared_bins": 2},
            ) as clear_mock,
            patch.object(bins.shared_state, "gc_ref", gc_ref),
            patch("server.routers.bins._book_bin_inventory", return_value=(None, False)),
        ):
            result = bins.clear_bin_category_assignments(scope="all")

        self.assertEqual([], layout.layers[0].sections[0].bins[0].category_ids)
        self.assertEqual([], layout.layers[0].sections[0].bins[1].category_ids)
        set_categories_mock.assert_called_once_with([[[[], []]]])
        clear_mock.assert_called_once_with(scope="all", bin_categories=[[[["rule-1"], ["rule-2"]]]])
        runtime_stats.clearBinContents.assert_called_once_with(
            scope="all",
            layer_index=None,
            section_index=None,
            bin_index=None,
        )
        self.assertEqual("Reset all bins and cleared their assignments.", result["message"])
        self.assertEqual(2, result["cleared_bins"])


if __name__ == "__main__":
    unittest.main()


def test_receipt_prints_only_whole_categories(monkeypatch):
    import types
    from server import shared_state
    from server.routers import bins

    metas = {
        "one": {"name": "Brick 2 x 4", "conditions": {"items": [{"field": "bricklink_id"}, {"field": "part_num"}]}},
        "wide": {"name": "Minifiguren", "conditions": {"items": [{"field": "bl_category_id"}]}},
    }
    monkeypatch.setattr(shared_state, "gc_ref", types.SimpleNamespace(sorting_profile_path="x"), raising=False)
    import sorting_profile

    monkeypatch.setattr(sorting_profile, "profileSummary", lambda path: {"categories": metas})
    monkeypatch.setattr(bins, "_current_bin_categories", lambda: [[[["one"]]]])
    assert bins._receipt_category_names(0, 0, 0) is None
    monkeypatch.setattr(bins, "_current_bin_categories", lambda: [[[["wide"]]]])
    assert bins._receipt_category_names(0, 0, 0) == ["Minifiguren"]
