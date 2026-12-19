# Pictures of parts

Hive keeps pictures of parts beside the parts catalog and serves them by part,
by category, and by variant. Every read answers with empty lists when there are
no pictures.

Code: `app/models/part_image.py`, `app/services/part_images.py`,
`app/routers/part_images.py`; tests `tests/test_part_images.py`.

## The table

`part_images`, one row per picture:

| Column | What |
|---|---|
| `part_num` | the catalog's part number (parts.db `parts`); linked by value, since the catalog is not in Postgres |
| `bricklink_item_no` | the BrickLink number the picture was sent with, when it differs |
| `color_id` | a BrickLink color id (`/api/public/colors`) |
| `color_label` | the name of a color the catalog has no id for, with `color_id` null; both null for a color-neutral picture |
| `variant` | a free label shared by a set of pictures made the same way; Hive never interprets it |
| `view`, `azimuth_deg`, `elevation_deg` | the viewpoint's name, and its angles when known |
| `theme` | `light`, `dark`, or null: the background the picture is made for |
| `url`, `width`, `height` | where the picture is published, and its size in pixels |

The natural key is (`part_num`, `color_id`, `color_label`, `variant`, `view`,
`theme`), unique with nulls equal, so writing the same picture again updates it in place.

## Writing

`POST /api/admin/part-images` (an admin; a key needs `images:write`) with
`{"images": [...]}`, up to 5,000 a request. Each picture is created, updated or
left as it is, and the answer counts them; nothing is ever deleted.
`?dry_run=true` checks everything and keeps nothing. A part number may be the
catalog's or a BrickLink number and is stored as the catalog's; one the catalog
does not know is kept as given and listed in `unknown_parts`.

## Reading

An admin-owned, unconstrained `hv_*` key with `images:read` (auth.md):

| Route | Answers |
|---|---|
| `GET /api/public/part-images?part_num=&category_id=&variant=&theme=&color_id=&color_label=&limit=&offset=` | pictures by any of those, a page at a time, with the total |
| `GET /api/public/part-images/variants` | every variant, with how many pictures and parts it has |
| `GET /api/public/part-images/gaps?variant=&category_id=&theme=` | the parts with no picture in a variant, in a category or the whole catalog |
| `GET /api/public/parts/{part_num}/images?variant=&theme=&color_id=` | one part's pictures; 404 only for a part neither the catalog nor the table knows |
| `GET /api/public/categories/{id}/images?variant=&theme=&color_id=&limit=&offset=` | the category's parts that have pictures, each with them, and how many of its parts have any |

`GET /api/public/parts/{part_num}` also carries `images` for a key that holds
`images:read` as well as `parts:read`.

Pages: pictures and gaps 100 by default and 500 at most; a category's parts 25
by default and 100 at most (each part comes with all its pictures). A part's
own pictures are not paged.

Category and gap answers take the category's parts from the catalog in memory
and the part numbers with pictures from `ix_part_images_variant_part_num`, then
page in Python: both are bounded by the catalog's size.
