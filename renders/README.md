# Pictures and Blender scene

`scene.blend` holds the finished node, with one scene per picture. Open it in Blender 4 or newer.

| Picture | Shows |
|---|---|
| `figure-node.jpg` | Overview, used in the main README |
| `figure-frame.jpg`, `figure-snaps.jpg`, `figure-mounts.jpg` | Labelled figures for the guides |
| `step-*.jpg` | One labelled picture per step of the [assembly guide](../docs/assembly.md) |
| `board.jpg`, `board-back.jpg` | The board |
| `inside.jpg`, `inside-electronics.jpg` | The pipe cut open |
| `post.jpg`, `mast.jpg`, `panel-holder.jpg` | Mounts |
| `frame.jpg`, `cap-*.jpg`, `buckle-*.jpg` | Frame and snaps, without labels |

## Rebuild

```sh
python3 render.py      # all pictures and scene.blend
python3 figures.py     # joins them into the labelled figures
```

`render.py --only board,post --scale 0.3` gives a quick look. The board comes from [`board/`](../board/) and the plastic from [`enclosure/`](../enclosure/), so the pictures follow the design. It needs KiCad 10, OpenSCAD, and Python with `bpy` and Pillow.
