# raylib

The window, input and drawing code from [raylib 6.2](https://github.com/raysan5/raylib/tree/6.2), without its 3D part and unchanged but for three things. Keep them when raylib is updated. On the Mac `WaitTime` in `native/rcore.c` sleeps in several steps, or a limit of 60 gives 56 frames there. And `keyPressedInFrame`, in that file and in `native/platforms/rcore_desktop_glfw.c`, lets `IsKeyPressed` see a key that went down and up between two frames, or a slow computer misses short presses. `GetGlyphIndex` in `native/rtext.c` first looks for a letter where it stands in our fonts, and not through all of them, for every letter on the screen. `lib.blood` declares the functions the game uses.

It lives here because Blood refuses C packages with inline assembly on Windows unless they are part of the project.

`native/rglfw.m`, `native/other.c`, `native/opacity.c`, `native/lastword.c` and `native/sound.c` are ours. Everything else in `native/` comes from raylib's `src/` folder.
