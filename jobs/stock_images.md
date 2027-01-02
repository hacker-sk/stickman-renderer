# Generated pictures in a Stock Video package

Add `"gen"` to any scene, cut or picture layer, and that spot shows a generated picture instead of searched footage.

```json
{
  "image_mode": "flow_cloud",
  "image_style": "Realistic historical painting, warm light, no text",
  "scenes": [
    {
      "narration": "...",
      "cuts": [
        {"gen": "A Mughal market at dawn", "seconds": 2.5},
        {"gen": {"prompt": "An emperor reading a map", "maker": "gemini_paid"}, "on": "emperor"}
      ],
      "layers": [{"gen": "An old brass compass on a plain background", "on": "map", "dur": 1.5}]
    }
  ]
}
```

- Timing, size, zoom, effect, frame and transition use the same fields as any other cut or layer.
- `image_mode`: `flow_cloud` (default), `cloudflare` or `gemini_paid`. `gen.maker` overrides it for one picture.
- Cloudflare makes every picture that Flow Cloud or Gemini did not. If it also fails, footage is searched and the report says so.
- `image_style` is added to every prompt; `"style": false` inside `gen` leaves it off.
- Picture shape follows `format` (16:9, or 9:16 for vertical).
- `flow_cloud` settings work as in Shorts: `model`, `batch`, `delay_min`, `delay_max`, `pause_min`, `pause_max`, `type_mode`, `browser`, `network`, `aspect`.
- Paid Gemini needs `GEMINI_PAID_API_KEY` and runs immediately (no batch). `gemini_grid`, `gemini_size`, `gemini_upscale` and `gemini_model` work as in Shorts.
