# merge_images

A CLI tool to stitch multiple images into a single output image.

## Requirements

```bash
pip install Pillow numpy
```

## Usage

```bash
python merge_images.py <file1> <file2> ... [options]
```

### Options

| Flag               | Description                              |
|--------------------|------------------------------------------|
| `-o, --output FILE`| Output file path (default: `merged.jpg`) |
| `-m, --mode MODE`  | Merge mode (default: `vertical`)         |

### Modes

| Mode         | Alias | Description                                          |
|--------------|-------|------------------------------------------------------|
| `vertical`   | `v`   | Stack images top-to-bottom (default)                 |
| `horizontal` | `h`   | Stack images left-to-right                           |
| `grid [NxM]` | `g`   | Arrange images in N×M grid (auto-square if omitted)  |
| `blend`      | `b`   | Alpha composite — layers images on top of each other |
| `add`        | `a`   | Additive blend — sums pixel values, clipped to max   |

> `blend` and `add` resize all images to the same canvas size before compositing.

## Examples

```bash
# Vertical stack (default)
python merge_images.py a.jpg b.jpg c.jpg -o out.jpg

# Horizontal stack
python merge_images.py a.jpg b.jpg -m h -o out.jpg

# Grid layout (auto-square)
python merge_images.py a.jpg b.jpg c.jpg d.jpg -m grid -o grid.jpg

# Grid layout (2 columns x 3 rows)
python merge_images.py a.jpg b.jpg c.jpg d.jpg e.jpg f.jpg -m grid 2x3 -o grid.jpg

# Alpha composite blend
python merge_images.py a.jpg b.jpg c.jpg -m blend -o blended.png

# Additive blend
python merge_images.py a.jpg b.jpg -m add -o added.png

# Mix image formats
python merge_images.py photo.jpg logo.png banner.webp -o result.jpg
```

## Supported Formats

Any format supported by [Pillow](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html), including JPEG, PNG, WebP, BMP, TIFF, GIF, and more.
