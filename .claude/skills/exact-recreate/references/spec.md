# build.py spec (JSON)

Paths: absolute, `~/...`, or relative to the kit.

```
{
 "slug": "lockin",                 output folder <TAG>-<slug>
 "title": "lock in",               Drive file name "<TAG> - <title>.mp4"
 "ref": "ref/<code>/reel.mp4",     for compare.jpg (optional)
 "size": [1080,1920], "fps": 30,   defaults
 "cuts": [0, 1.80, 3.47, 5.14, 6.85],     shot boundaries; the last number is the total length
 "shots": [ {"clip": "clips/src/IMG_3478.MOV", "at": 0.2, "flip": false, "zoom": 1.0, "hdr": true|false (auto if left out)} ],
                                   one shot per segment
 "text": [ {"lines": ["line 1", "", "line 3"],     "" = blank row
            "font": "fonts/Poppins-SemiBold.ttf", "size": 55, "color": [250,244,202],
            "y": 949,               cap top of line 1 in 1080x1920 px, or the block's middle with "valign": "center"
            "pitch": 61,            cap top to cap top
            "x": 540, "align": "center" | "left" | "right",
            "tracking": 3.3,        extra px between letters
            "stroke": 0,            faux bold (V1f used 2)
            "box": {"color": [255,255,255], "pad": 14, "radius": 8},   optional box behind each line
            "from": 0, "to": 6.85} ],
 "images": [ {"file": "stickers/stars.png", "x": 0, "y": 0, "from": 0, "to": 9} ],
 "audio": {"file": "ref/<code>/reel.mp4" or "~/her-own-boss-studio/audio/previews/<song>.m4a",
           "start": 0.305, "fade_out": 0.4, "normalize": false}
}
```

Trending-song builds: cuts are cumulative whole beats from the song's first beat (`start` = that first beat time,
beat length from dani-trending-audios beatgrid). V4: beat 0.5108 s, start 0.305.
