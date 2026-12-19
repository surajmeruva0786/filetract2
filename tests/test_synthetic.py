from itertools import combinations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageChops

from ml.synthetic import PATCH_SIZE, generate


def records(root: Path, manifest: str) -> list[dict]:
    return [json.loads(line) for line in (root / manifest).read_text(encoding="utf-8").splitlines()]


class SyntheticDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name) / "first"
        cls.metadata = generate(cls.root, 1729, train_per_layout=1, eval_per_layout=1,
                                patches_per_variant=1)

    def test_same_seed_reproduces_every_file(self):
        second = self.root.parent / "second"
        generate(second, 1729, train_per_layout=1, eval_per_layout=1, patches_per_variant=1)
        files = [path.relative_to(self.root) for path in self.root.rglob("*") if path.is_file()]
        self.assertEqual(set(files), {
            path.relative_to(second) for path in second.rglob("*") if path.is_file()
        })
        for path in files:
            self.assertEqual((self.root / path).read_bytes(), (second / path).read_bytes(), path)

    def test_splits_and_ground_truth(self):
        split_keys = {}
        for split, summary in self.metadata["splits"].items():
            pages = records(self.root, summary["page_manifest"])
            families = {page["layout_family"] for page in pages}
            sources = {page["source_id"] for page in pages}
            expected = 8 if split == "train" else 2
            self.assertEqual(families, set(summary["layout_families"]))
            self.assertEqual(len(families), expected)
            self.assertEqual(len(sources), expected)
            self.assertEqual(len(pages), expected * (2 if split == "train" else 1))
            split_keys[split] = (families, sources)
            for page in pages:
                self.assertEqual(page["split"], split)
                truth = json.loads((self.root / page["ground_truth_path"]).read_text(encoding="utf-8"))
                self.assertEqual(truth["text"], "\n".join(row["text"] for row in truth["lines"]))
                self.assertIn(truth["fields"]["number"], truth["text"])
                with Image.open(self.root / page["clean_path"]) as clean:
                    with Image.open(self.root / page["degraded_path"]) as degraded:
                        self.assertEqual(clean.size, degraded.size)
                        self.assertEqual(clean.mode, degraded.mode)
                        self.assertIsNotNone(ImageChops.difference(clean, degraded).getbbox())
                    for row in truth["lines"]:
                        self.assertEqual(row["text"], " ".join(span["text"] for span in row["spans"]))
                        previous_right = 0
                        for span in row["spans"]:
                            left, top, right, bottom = span["box"]
                            self.assertTrue(previous_right <= left < right <= clean.width, span)
                            self.assertTrue(0 <= top < bottom <= clean.height, span)
                            self.assertLess(clean.crop(span["box"]).getextrema()[0], 128)
                            previous_right = right
        for first, second in combinations(split_keys.values(), 2):
            self.assertTrue(first[0].isdisjoint(second[0]))
            self.assertTrue(first[1].isdisjoint(second[1]))

    def test_patches_match_parent_pixels(self):
        train = self.metadata["splits"]["train"]
        pages = {p["variant_id"]: p for p in records(self.root, train["page_manifest"])}
        patches = records(self.root, train["patch_manifest"])
        self.assertEqual(len(patches), 16)
        for patch in patches:
            parent = pages[patch["variant_id"]]
            for field in ("split", "source_id", "layout_family"):
                self.assertEqual(patch[field], parent[field])
            for key in ("clean_path", "degraded_path"):
                with Image.open(self.root / parent[key]) as page_image:
                    with Image.open(self.root / patch[key]) as patch_image:
                        self.assertEqual(patch_image.size, (PATCH_SIZE, PATCH_SIZE))
                        self.assertIsNone(
                            ImageChops.difference(page_image.crop(patch["box"]), patch_image).getbbox()
                        )


if __name__ == "__main__":
    unittest.main()
